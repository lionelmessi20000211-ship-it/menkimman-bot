import unittest
from cosmetics import equip, visible_cosmetics
class CosmeticsTest(unittest.TestCase):
    def test_legacy(self):
        self.assertEqual(visible_cosmetics({'owned':['ice'],'equipped':'ice'})['frame'],'ice')
    def test_slots(self):
        e={'owned':['ice','midnight']}
        self.assertTrue(equip(e,'ice'));self.assertTrue(equip(e,'midnight'))
        self.assertEqual(visible_cosmetics(e),{'frame':'ice','banner':'midnight'})
        self.assertTrue(equip(e,'','frame'));self.assertEqual(visible_cosmetics(e)['frame'],'')
    def test_unowned(self):
        self.assertFalse(equip({},'ice'));self.assertEqual(visible_cosmetics({'equipped':'ice'})['frame'],'')
