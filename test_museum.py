import unittest
from museum import report
class MuseumTests(unittest.TestCase):
    def test_missing(self):
        r=report({},1,2026)
        self.assertIsNone(r['months'][0]['games']); self.assertIsNone(r['win_rate'])
    def test_private(self):
        d={'wins':{'1':10,'2':99},'games_played':{'1':20},'progress_events':{'1':{'2026-01':{'games':4,'wins':3}}}}
        r=report(d,1,2026); self.assertEqual(r['wins'],10); self.assertEqual(r['recorded_win_rate'],75); self.assertTrue(r['trophies'][1]['unlocked'])
    def test_year(self):
        with self.assertRaises(ValueError): report({},1,1999)
