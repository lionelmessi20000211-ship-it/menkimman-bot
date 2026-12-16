import unittest, language, json
class LanguageTests(unittest.TestCase):
    def test_account_and_reload(self):
        d={}; language.set_language(d,1,'ru',lambda d:None)
        self.assertEqual(language.get(json.loads(json.dumps(d)),1),'ru')
        self.assertIsNone(language.get(d,2))
    def test_invalid(self):
        d={}
        with self.assertRaises(ValueError): language.set_language(d,1,[],lambda d:None)
        self.assertEqual(d,{})
    def test_rollback(self):
        d={}
        def fail(d): raise OSError()
        with self.assertRaises(OSError): language.set_language(d,1,'en',fail)
        self.assertEqual(d,{})
