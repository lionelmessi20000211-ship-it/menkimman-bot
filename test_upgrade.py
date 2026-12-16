import unittest
import upgrade
class Tests(unittest.TestCase):
 def setUp(self): self.d={'diamonds':{}}
 def test_claim_once(self):
  for _ in range(3): upgrade.participation(self.d,1,True)
  upgrade.claim(self.d,1,'games'); self.assertEqual(self.d['diamonds']['1'],2)
  with self.assertRaises(ValueError): upgrade.claim(self.d,1,'games')
 def test_streak(self):
  for won in (True,True,False,True): upgrade.participation(self.d,1,won)
  self.assertEqual(upgrade.player(self.d,1)['best_streak'],2)
 def test_vote_once(self):
  upgrade.create_poll(self.d,'Test',['A','B'],1)
  k=next(iter(upgrade.root(self.d)['polls'])); upgrade.vote(self.d,1,k,0)
  with self.assertRaises(ValueError): upgrade.vote(self.d,1,k,1)
  self.assertEqual(upgrade.public_polls(self.d,2)[0]['counts'],[1,0])
 def test_disabled_claim(self):
  upgrade.root(self.d)['flags']={'daily_tasks':False}
  with self.assertRaises(ValueError): upgrade.claim(self.d,1,'games')
if __name__=='__main__': unittest.main()
