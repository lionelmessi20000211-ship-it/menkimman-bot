import unittest
import center
class CenterTests(unittest.TestCase):
    def setUp(self): self.d={'profiles':{'1':{},'2':{}},'feedback':[{'uid':2,'text':'bug'}]}
    def test_owner_guard(self):
        with self.assertRaises(PermissionError): center.owner_action(self.d,2,1,{'action':'announce','text':'x'})
        self.assertFalse(center.view(self.d,2)['notifications'])
    def test_reply(self):
        center.owner_action(self.d,1,1,{'action':'reply','index':0,'text':'fixed'})
        n=center.view(self.d,2)['notifications'][0]
        self.assertEqual(n['text'],'fixed')
        center.settings(self.d,2,{'action':'read','id':n['id']})
        self.assertTrue(n['read'])
    def test_optout(self):
        center.settings(self.d,2,{'action':'notification','kind':'announcement','value':False})
        center.owner_action(self.d,1,1,{'action':'announce','text':'hello'})
        self.assertFalse(center.view(self.d,2)['notifications'])
        self.assertEqual(len(center.view(self.d,1)['notifications']),1)
    def test_privacy(self):
        center.settings(self.d,2,{'action':'privacy','value':True})
        self.assertIsNone(center.public_profile(self.d,1,2))
        self.assertIsNotNone(center.public_profile(self.d,2,2))

    def test_block_profile_both_directions(self):
        center.settings(self.d,1,{'action':'block','target':'2'})
        self.assertIsNone(center.public_profile(self.d,1,2))
        self.assertIsNone(center.public_profile(self.d,2,1))
        self.assertIsNotNone(center.public_profile(self.d,1,1))
        center.settings(self.d,1,{'action':'unblock','target':'2'})
        self.assertIsNotNone(center.public_profile(self.d,2,1))
    def test_block_invalid(self):
        for target in ('1','99',None):
            with self.assertRaises(ValueError): center.settings(self.d,1,{'action':'block','target':target})

    def test_block_referral_both_directions(self):
        import upgrade
        center.settings(self.d,1,{'action':'block','target':'2'})
        self.assertFalse(upgrade.referral_register(self.d,1,2))
        self.assertFalse(upgrade.referral_register(self.d,2,1))
        center.settings(self.d,1,{'action':'unblock','target':'2'})
        self.assertTrue(upgrade.referral_register(self.d,2,1))
