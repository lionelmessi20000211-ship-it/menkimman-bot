import unittest
from datetime import datetime, timezone
from tempfile import TemporaryDirectory
from pathlib import Path
from diagnostics import snapshot, due_periods

class DiagnosticsTests(unittest.TestCase):
    def test_corrupt_and_negative(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'stats.json';p.write_text('broken')
            s=snapshot({'diamonds':{'1':-1}}, {}, {}, p, d)
            self.assertEqual(len(s['issues']),3)
    def test_schedule(self):
        now=datetime(2026,12,16,4,tzinfo=timezone.utc)
        periods=dict(due_periods({},now))
        self.assertEqual(periods['daily'],'2026-12-16')
        self.assertEqual(due_periods(periods,now),[])
    def test_no_private_data(self):
        s=snapshot({'users':[123456]}, {'a':{'status':'playing','secret':'role'}}, {}, 'missing')
        self.assertEqual(s['rooms'],1)
        self.assertNotIn('123456',str(s));self.assertNotIn('secret',str(s))
