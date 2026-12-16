import unittest, copy
import economy
class AtomicEconomyTest(unittest.TestCase):
    def test_commit(self):
        d={'diamonds':{'1':10},'items':[]}; saved=[]
        economy.commit(d,1,-5,'purchase',lambda:d['items'].append('hint'),lambda data,reason:saved.append(copy.deepcopy(data)))
        self.assertEqual(len(saved),1); self.assertEqual(saved[0]['diamonds']['1'],5); self.assertEqual(saved[0]['items'],['hint'])
    def test_failure(self):
        d={'diamonds':{'1':10},'items':[]}; before=copy.deepcopy(d)
        def fail(*args): raise OSError('disk failure')
        with self.assertRaises(OSError): economy.commit(d,1,-5,'purchase',lambda:d['items'].append('hint'),fail)
        self.assertEqual(d,before)
    def test_insufficient(self):
        d={'diamonds':{'1':2},'items':[]}
        with self.assertRaises(ValueError): economy.commit(d,1,-5,'purchase',lambda:d['items'].append('hint'),lambda *args:None)
        self.assertEqual(d,{'diamonds':{'1':2},'items':[]})
