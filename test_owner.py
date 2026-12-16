import unittest
import owner_tools
class OwnerTests(unittest.TestCase):
    def test_auth(self):
        with self.assertRaises(PermissionError): owner_tools.apply({},2,1,{'action':'maintenance','value':True})
    def test_inbox(self):
        d={'feedback':[{'uid':2,'text':'a','ts':0},{'uid':3,'text':'b','ts':0}]}
        owner_tools.apply(d,1,1,{'action':'reply','index':0,'text':'ok'})
        owner_tools.apply(d,1,1,{'action':'announcement','text':'hello'})
        self.assertEqual(owner_tools.inbox(d,2)['feedback'][0]['reply'],'ok')
        self.assertEqual(len(owner_tools.inbox(d,2)['feedback']),1)
        self.assertEqual(owner_tools.inbox(d,3)['announcements'][0]['text'],'hello')
    def test_freeze(self):
        d={}
        owner_tools.apply(d,1,1,{'action':'freeze','value':True})
        self.assertTrue(owner_tools.upgrade.root(d)['freeze'])
        with self.assertRaises(ValueError): owner_tools.apply(d,1,1,{'action':'freeze','value':'false'})
        with self.assertRaises(PermissionError): owner_tools.apply(d,2,1,{'action':'freeze','value':False})
        owner_tools.apply(d,1,1,{'action':'freeze','value':False})
        self.assertFalse(owner_tools.upgrade.root(d)['freeze'])
    def test_flags(self):
        d={}
        owner_tools.apply(d,1,1,{'action':'flag','flag':'polls','value':False})
        self.assertFalse(owner_tools.upgrade.root(d)['flags']['polls'])
        with self.assertRaises(ValueError): owner_tools.apply(d,1,1,{'action':'flag','flag':'polls','value':'false'})
        with self.assertRaises(PermissionError): owner_tools.apply(d,2,1,{'action':'flag','flag':'polls','value':True})
    def test_event(self):
        import time
        d={}; now=int(time.time())
        owner_tools.apply(d,1,1,{'action':'event','title':'Navroz','start':now+100,'end':now+200})
        self.assertEqual(len(owner_tools.upgrade.events(d,True)),1)
        self.assertEqual(owner_tools.upgrade.events(d),[])
        with self.assertRaises(ValueError): owner_tools.apply(d,1,1,{'action':'event','title':'x','start':now+200,'end':now})

    def test_poll_lifecycle(self):
        d={}
        owner_tools.apply(d,1,1,{'action':'poll_create','title':'Test','options':['A','B'],'hours':24})
        p=owner_tools.poll_summary(d)[0]
        owner_tools.upgrade.vote(d,2,p['id'],0)
        self.assertEqual(owner_tools.poll_summary(d)[0]['counts'],[1,0])
        with self.assertRaises(PermissionError): owner_tools.apply(d,2,1,{'action':'poll_close','id':p['id']})
        owner_tools.apply(d,1,1,{'action':'poll_close','id':p['id']})
        self.assertEqual(owner_tools.upgrade.public_polls(d,2),[])
        self.assertEqual(owner_tools.poll_summary(d)[0]['counts'],[1,0])
    def test_event_close(self):
        import time
        d={}; now=int(time.time())
        owner_tools.apply(d,1,1,{'action':'event','title':'Test','start':now,'end':now+100})
        e=owner_tools.upgrade.events(d)[0]
        owner_tools.apply(d,1,1,{'action':'event_close','id':e['id']})
        self.assertEqual(owner_tools.upgrade.events(d),[])
        self.assertEqual(len(owner_tools.upgrade.events(d,True)),1)
