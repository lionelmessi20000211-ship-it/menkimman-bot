import unittest
from spectator import view
class SpectatorTests(unittest.TestCase):
    def test_secrets(self):
        room={'room_id':'ABCDEF','status':'playing','players':{1:{'name':'A','role':'SECRET','desc':'SECRET','hint':'SECRET'}},'chat':[{'kind':'chat','text':'SECRET','ts':1}], 'role_pool':['SECRET']}
        self.assertNotIn('SECRET',str(view(room)))
        self.assertEqual(view(room)['players'],[{'name':'A','guessed':False}])
    def test_bounded(self):
        self.assertEqual(len(view({'room_id':'ABCDEF','status':'playing','chat':[{}]*100})['chat']),50)
