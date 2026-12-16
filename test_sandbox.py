import unittest
from sandbox_game import Sandbox
class SandboxTest(unittest.TestCase):
    def test_cancel(self):
        s=Sandbox();s.action('join');self.assertEqual(s.action('expire')['status'],'cancelled')
    def test_game(self):
        s=Sandbox();s.action('join');s.action('join');s.action('expire');s.action('question');self.assertEqual(s.action('win')['players'][1]['diamonds'],5)
        with self.assertRaises(ValueError): s.action('win')
    def test_isolation(self):
        a,b=Sandbox(),Sandbox();a.action('join');self.assertEqual(b.state()['players'],[])
    def test_voting(self):
        s=Sandbox(); s.action('join'); s.action('join'); s.action('join'); s.action('expire')
        self.assertEqual(s.action('ask_vote')['phase'],'voting')
        self.assertEqual(s.action('vote_yes')['votes'],1)
        result=s.action('vote_no'); self.assertEqual(result['turn'],1); self.assertEqual(result['phase'],'question')
        self.assertIn('ha 1',result['messages'][-1])
    def test_timeout(self):
        now=[0]; s=Sandbox(clock=lambda:now[0]); s.action('join'); s.action('join'); s.action('expire')
        now[0]=40; self.assertEqual(s.state()['turn'],1)
        s.action('ask_vote'); now[0]=60; self.assertEqual(s.state()['missed'],2)
        self.assertEqual(s.state()['phase'],'question')

    def test_manual_start(self):
        s=Sandbox(); s.action('join')
        with self.assertRaises(ValueError): s.action('start')
        s.action('join'); self.assertEqual(s.action('start')['phase'],'question')
        self.assertEqual(s.action('cancel')['status'],'cancelled')
        self.assertEqual(sum(p['diamonds'] for p in s.state()['players']),0)
    def test_leave_before_expiry(self):
        s=Sandbox(); s.action('join'); s.action('join'); s.action('leave')
        self.assertEqual(s.action('expire')['phase'],'finished')
    def test_chat_outcome(self):
        s=Sandbox(); s.action('join'); s.action('join'); s.action('start')
        result=s.action('win')
        self.assertIn('virtual olmos',result['messages'][-1])
        self.assertEqual(result['players'][0]['diamonds'],5)
    def test_cancel_message(self):
        s=Sandbox(); self.assertIn('bekor',s.action('cancel')['messages'][-1])

    def test_custom_chat_and_question(self):
        s=Sandbox(); s.action('join'); s.action('join'); s.action('start')
        before=s.state(); result=s.action('chat','Salom')
        self.assertEqual(result['turn'],before['turn'])
        self.assertEqual(result['messages'][-1],'Admin: Salom')
        self.assertEqual(s.action('question','Men insonmanmi?')['turn'],1)
        self.assertIn('Men insonmanmi?',s.state()['messages'][-1])
    def test_invalid_text(self):
        s=Sandbox(); s.action('join'); s.action('join'); s.action('start')
        for value in (' ', 'x'*301, 123):
            with self.assertRaises(ValueError): s.action('chat',value)
            with self.assertRaises(ValueError): s.action('question',value)
        self.assertEqual(s.state()['turn'],0)
