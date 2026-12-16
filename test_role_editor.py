import unittest
import role_editor as r
class Roles(unittest.TestCase):
 def setUp(self): self.p={'random':('Random',[('A','a','general'),('B','b','sport'),('C','c','general')])};self.d={}
 def test_auth(self):
  with self.assertRaises(PermissionError): r.apply(self.p,self.d,2,1,{})
 def test_edit(self):
  key=r.catalog(self.p,self.d,'random')[0]['id'];r.apply(self.p,self.d,1,1,{'mode':'random','id':key,'description':'new'});self.assertEqual(r.effective(self.p,self.d,'random')[0][1],'new');self.assertEqual(self.p['random'][1][0][1],'a')
 def test_disable(self):
  key=r.catalog(self.p,self.d,'random')[0]['id'];r.apply(self.p,self.d,1,1,{'mode':'random','id':key,'enabled':False});self.assertEqual(len(r.effective(self.p,self.d,'random')),2)
