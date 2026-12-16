import unittest, copy, json
import rewards
class RewardTests(unittest.TestCase):
    def test_repeat_after_reload(self):
        d={'inventory':{'1':{'double':1}}}; saved=[]
        def save(data,reason): saved.append(json.dumps(data))
        r=rewards.settle(d,'match',1,True,25,5,lambda:None,save)
        d=json.loads(saved[0]); r2=rewards.settle(d,'match',1,True,25,5,lambda:self.fail('duplicate'),save)
        self.assertEqual(r,r2); self.assertEqual(d['diamonds']['1'],10); self.assertEqual(len(saved),1)
    def test_rollback(self):
        d={'inventory':{'1':{'double':1}}}; before=copy.deepcopy(d)
        def fail(*args): raise OSError('disk')
        with self.assertRaises(OSError): rewards.settle(d,'m',1,True,25,5,lambda:None,fail)
        self.assertEqual(d,before)
    def test_distinct_matches(self):
        d={}
        for m in ['a','b']: rewards.settle(d,m,1,False,-5,3,lambda:None,lambda *a:None)
        self.assertEqual(d['diamonds']['1'],6)
    def test_frozen_release_once(self):
        d={}; save=lambda *a:None
        rewards.control(d,1,1,'reward_freeze',True,save)
        r=rewards.settle(d,'m',2,True,25,5,lambda:None,save)
        self.assertEqual(r['held_diamonds'],5)
        self.assertEqual(d['diamonds']['2'],0)
        rewards.settle(d,'m',2,True,25,5,lambda:self.fail('duplicate'),save)
        with self.assertRaises(ValueError): rewards.control(d,1,1,'release_rewards',None,save)
        rewards.control(d,1,1,'reward_freeze',False,save)
        for _ in range(2): rewards.control(d,1,1,'release_rewards',None,save)
        self.assertEqual(d['diamonds']['2'],5)
        self.assertEqual(d['trophies']['2'],25)
    def test_control_permission_and_rollback(self):
        d={}; save=lambda *a:None
        with self.assertRaises(PermissionError): rewards.control(d,2,1,'reward_freeze',True,save)
        def fail(*a): raise OSError('disk')
        with self.assertRaises(OSError): rewards.control(d,1,1,'reward_freeze',True,fail)
        self.assertEqual(d,{})
