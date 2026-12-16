"""Bounded, process-local cache for read-only polling checks."""
from collections import OrderedDict
import time
import heapq
import asyncio

class PollCache:
    def __init__(self, ttl=10, capacity=2048, clock=time.monotonic):
        self.ttl, self.capacity, self.clock = ttl, capacity, clock
        self.items = OrderedDict()
        self.pending = {}

    async def get(self, key, loader):
        now = self.clock()
        if key in self.items:
            expiry, value = self.items.pop(key)
            if now < expiry:
                self.items[key] = (expiry, value)
                return value
        task = self.pending.get(key)
        if task is None:
            # Bound in-flight bookkeeping as well as completed cache entries.
            if len(self.pending) >= self.capacity:
                return await loader()
            task = asyncio.create_task(self._load(key, loader))
            self.pending[key] = task
            task.add_done_callback(self._observe)
        return await asyncio.shield(task)

    @staticmethod
    def _observe(task):
        if not task.cancelled():
            task.exception()

    async def _load(self, key, loader):
        try:
            value = await loader()
            self._store(key, value)
            return value
        finally:
            self.pending.pop(key, None)

    def _store(self, key, value):
        self.items[key] = (self.clock() + self.ttl, value)
        while len(self.items) > self.capacity:
            self.items.popitem(last=False)

def top_users(trophies, scores, limit=10):
    return heapq.nlargest(limit, set(trophies) | set(scores),
                         key=lambda u: (trophies.get(u, 0), scores.get(u, 0)))
