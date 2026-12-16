import unittest, tempfile, os
from pathlib import Path
import recovery
class RecoveryTest(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'state.json'; recovery.save(p,{'ABC':{'players':{42:{'role':'secret'}},'votes':{42:'yes'},'timer_task':object()}},{-100:{'players':{42:{'settled':True}}}})
            r,g=recovery.load(p); self.assertEqual(r['ABC']['players'][42]['role'],'secret'); self.assertTrue(g[-100]['players'][42]['settled']); self.assertIsNone(r['ABC']['timer_task']); self.assertEqual(os.stat(p).st_mode & 0o777,0o600)
    def test_missing(self):
        with tempfile.TemporaryDirectory() as d: self.assertEqual(recovery.load(Path(d)/'missing'),({},{}))
    def test_expired(self): self.assertEqual(recovery.remaining(1,40),0)
    def test_checkpoint_matches(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'checkpoint'; stats=Path(d)/'stats'; stats.write_text('{}')
            recovery.checkpoint(p,stats,{'ABC':{'players':{42:{'role':'secret'}}}}, {})
            self.assertEqual(recovery.load_checkpoint(p,stats)[0]['ABC']['players'][42]['role'],'secret')
            stats.write_text('{"changed":true}')
            with self.assertRaises(ValueError): recovery.load_checkpoint(p,stats)

    def test_latest_checkpoint(self):
        with tempfile.TemporaryDirectory() as d:
            a,b,stats = (Path(d)/x for x in ('graceful','crash','stats'))
            stats.write_text('{}')
            recovery.checkpoint(a,stats,{'old':{}},{})
            recovery.checkpoint(b,stats,{'new':{}},{})
            self.assertIn('new',recovery.recover_latest(a,b,stats)[0])
            self.assertTrue(a.exists() and b.exists())
            stats.write_text('{"changed":true}')
            with self.assertRaises(ValueError): recovery.recover_latest(a,b,stats)
    def test_legacy_graceful_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            a,b,stats = (Path(d)/x for x in ('graceful','crash','stats'))
            recovery.save(a,{}, {})
            with self.assertRaises(ValueError): recovery.recover_latest(a,b,stats)

    def test_corrupt_snapshot_blocks_older_replay(self):
        with tempfile.TemporaryDirectory() as d:
            a,b,stats = (Path(d)/x for x in ('graceful','crash','stats'))
            recovery.checkpoint(a,stats,{'old':{}},{})
            b.write_text('{broken')
            with self.assertRaises(ValueError): recovery.recover_latest(a,b,stats)
            self.assertEqual(b.read_text(),'{broken')
            self.assertTrue(a.exists())

    def test_nonfinite_timestamp_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            a,b,stats = (Path(d)/x for x in ('graceful','crash','stats'))
            a.write_text('{"saved_at": NaN}')
            with self.assertRaises(ValueError): recovery.recover_latest(a,b,stats)
