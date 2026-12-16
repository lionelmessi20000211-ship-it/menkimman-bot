import unittest, tempfile, json
from pathlib import Path
import backups
class BackupTests(unittest.TestCase):
    def test_rotation_and_validation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'stats.json'; dest=Path(d)/'private'
            p.write_text(json.dumps(dict(users=[],diamonds={},wins={},trophies={},inventory={})))
            backups.create(p,dest,now=10000,keep=2)
            self.assertIsNone(backups.create(p,dest,now=10001))
            backups.create(p,dest,now=14000,keep=2)
            backups.create(p,dest,now=18000,keep=2)
            self.assertEqual(len(backups.inventory(dest)),2)
            self.assertTrue(all(x['valid'] for x in backups.inventory(dest)))
            p.write_text('{broken')
            with self.assertRaises(ValueError): backups.create(p,dest,now=22000)
            self.assertEqual(len(backups.inventory(dest)),2)
