import hashlib, tempfile, unittest
from pathlib import Path
import recovery
class PerformanceTest(unittest.TestCase):
    def test_stream_digest(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'stats'; data=b'abc'*100000; p.write_bytes(data)
            self.assertEqual(recovery.stats_digest(p),hashlib.sha256(data).hexdigest())
    def test_missing_digest(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(recovery.stats_digest(Path(d)/'missing'),'missing')

from performance import PollCache, top_users
class PollTests(unittest.IsolatedAsyncioTestCase):
    async def test_expiry_and_capacity(self):
        now = [0]; calls = []
        cache = PollCache(ttl=10, capacity=2, clock=lambda: now[0])
        async def load():
            calls.append(1); return len(calls)
        self.assertEqual(await cache.get('a', load), 1)
        self.assertEqual(await cache.get('a', load), 1)
        now[0] = 10
        self.assertEqual(await cache.get('a', load), 2)
        await cache.get('b', load); await cache.get('c', load)
        self.assertEqual(len(cache.items), 2)
        self.assertNotIn('a', cache.items)
    async def test_failed_loader_not_cached(self):
        cache = PollCache()
        async def fail(): raise RuntimeError('network')
        with self.assertRaises(RuntimeError): await cache.get('a', fail)
        self.assertNotIn('a', cache.items)
    def test_top_users(self):
        t = {str(i): i//2 for i in range(100)}
        s = {str(i): i for i in range(101)}
        expected = sorted(set(t)|set(s), key=lambda u:(t.get(u,0),s.get(u,0)), reverse=True)[:10]
        self.assertEqual(top_users(t,s), expected)

class ConcurrentPollTests(unittest.IsolatedAsyncioTestCase):
    async def test_shared_request_and_cancelled_waiter(self):
        import asyncio
        cache = PollCache()
        gate = asyncio.Event()
        calls = []
        async def load():
            calls.append(1)
            await gate.wait()
            return 42
        first = asyncio.create_task(cache.get('a', load))
        second = asyncio.create_task(cache.get('a', load))
        await asyncio.sleep(0)
        first.cancel()
        with self.assertRaises(asyncio.CancelledError): await first
        gate.set()
        self.assertEqual(await second, 42)
        self.assertEqual(await cache.get('a', load), 42)
        self.assertEqual(calls, [1])
        self.assertFalse(cache.pending)

    async def test_retry_after_failure(self):
        cache = PollCache()
        async def fail(): raise ValueError('failed')
        with self.assertRaises(ValueError): await cache.get('a', fail)
        async def ok(): return True
        self.assertTrue(await cache.get('a', ok))
        self.assertFalse(cache.pending)
