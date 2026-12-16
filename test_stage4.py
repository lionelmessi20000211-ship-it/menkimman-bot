import unittest,time,upgrade
class Stage4(unittest.TestCase):
 def test_referral(self):
  d={'profiles':{'1':{}},'games_played':{}}
  self.assertFalse(upgrade.referral_register(d,1,1))
  for i in range(2,7):
   self.assertTrue(upgrade.referral_register(d,i,1)); self.assertFalse(upgrade.referral_register(d,i,1))
   upgrade.referral_verify(d,i);d['games_played'][str(i)]=3
   upgrade.referral_verify(d,i);upgrade.referral_verify(d,i)
  self.assertEqual(upgrade.player(d,1)['referral_count'],5)
  self.assertEqual(len(upgrade.player(d,1)['souvenirs']),1)
 def test_event(self):
  d={};now=time.time();upgrade.create_event(d,'Test',now-1,now+100);upgrade.create_event(d,'Future',now+100,now+200)
  self.assertEqual(len(upgrade.events(d)),1);self.assertEqual(len(upgrade.events(d,True)),2)
