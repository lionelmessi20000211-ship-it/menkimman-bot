import unittest,time
import upgrade,owner_tools
class EventTests(unittest.TestCase):
 def test_once(self):
  d={}; n=int(time.time()); owner_tools.apply(d,1,1,dict(action='event',title='Bayram',start=n-1,end=n+60,description='Test',souvenir=True))
  upgrade.participation(d,2,False); upgrade.participation(d,2,True)
  self.assertEqual(len(upgrade.player(d,2)['souvenirs']),1)
  self.assertEqual(upgrade.events(d)[0]['description'],'Test')
 def test_invalid(self):
  n=int(time.time()); d={}
  with self.assertRaises(ValueError): upgrade.create_event(d,'X',n,n+60,souvenir='true')
  self.assertEqual(upgrade.events(d),[])
 def test_future(self):
  d={}; n=int(time.time()); upgrade.create_event(d,'X',n+60,n+120,souvenir=True)
  upgrade.participation(d,2,True); self.assertFalse(upgrade.player(d,2).get('souvenirs'))
 def test_diamond_once(self):
  d={}; n=int(time.time()); upgrade.create_event(d,'X',n-1,n+60,diamonds=7)
  upgrade.participation(d,2,False); upgrade.participation(d,2,True)
  self.assertEqual(d['diamonds']['2'],7)
  self.assertEqual(d['diamond_totals']['issued'],7)
 def test_diamond_frozen(self):
  d={'premium':{'reward_freeze':True}}; n=int(time.time()); upgrade.create_event(d,'X',n-1,n+60,diamonds=7)
  upgrade.participation(d,2,True); upgrade.participation(d,2,True)
  self.assertEqual(sum(x['diamonds'] for x in d['pending_rewards'].values()),7)
  self.assertFalse(d.get('diamonds'))
 def test_diamond_invalid(self):
  n=int(time.time())
  for amount in (-1,101,True,1.5):
   with self.assertRaises(ValueError): upgrade.create_event({},'X',n-1,n+60,diamonds=amount)
 def test_appearance(self):
  d={}; n=int(time.time()); upgrade.create_event(d,'X',n-1,n+60,theme='Ice',music='Piano')
  self.assertEqual(upgrade.event_appearance(d),{'theme':'Ice','music':'Piano'})
 def test_invalid_appearance(self):
  n=int(time.time())
  with self.assertRaises(ValueError): upgrade.create_event({},'X',n-1,n+60,music='../bad')
