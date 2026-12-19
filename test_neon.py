import unittest, tempfile, ast
from pathlib import Path
from unittest.mock import Mock
import recovery

class NeonTests(unittest.TestCase):
    def test_activity(self):
        # Isolate the pure counter from Telegram bot startup.
        tree = ast.parse(Path('bot.py').read_text(encoding='utf-8'))
        tree.body = [n for n in tree.body if getattr(n,'name',None)=='record_presence']
        clock = Mock()
        clock.monotonic.return_value = 1
        ns = dict(time=clock, _last_seen={}, _next_sweep=0,
                  rooms={'A':dict(status='lobby'),'B':dict(status='playing')},
                  games={12:dict(status='playing')})
        exec(compile(tree,'bot.py','exec'), ns)
        record = ns['record_presence']
        self.assertEqual(record(2,1), {})
        self.assertEqual(record(2,1), {})
        self.assertEqual(record(1,1), {'admin_activity':{'online':2,'playing':2}})
        clock.monotonic.return_value = 46
        self.assertEqual(record(1,1)['admin_activity']['online'],1)

    def test_restored_reaction(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'rooms'
            recovery.save(path,{'A':{'chat':[{'reactions':{'5':'👍'}}]}},{})
            self.assertEqual(recovery.load(path)[0]['A']['chat'][0]['reactions']['5'],'👍')
