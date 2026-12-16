"""Isolated, ephemeral owner-only simulation. No production storage imports."""
import time

class Sandbox:
    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.reset()

    def reset(self):
        self.players = []
        self.status = 'waiting'
        self.deadline = self.clock() + 300
        self.turn = 0
        self.messages = []
        self.rewarded = False
        self.phase = "lobby"
        self.votes = {}
        self.missed = 0

    def tick(self):
        if self.status == 'waiting' and self.clock() >= self.deadline:
            if len(self.players) >= 2:
                self.start()
            else:
                self.status = 'cancelled'
                self.phase = 'finished'
        elif self.status == 'playing' and self.clock() >= self.deadline:
            self.missed += 1
            self.messages.append('Test: vaqt tugadi')
            self.advance()

    def start(self):
        if self.status != "waiting" or len(self.players) < 2:
            raise ValueError("At least two virtual players required")
        self.status = "playing"
        self.phase = "question"
        self.deadline = self.clock() + 40

    def advance(self):
        self.turn = (self.turn + 1) % len(self.players)
        self.phase = 'question'
        self.votes = {}
        self.deadline = self.clock() + 40
        self.messages = self.messages[-30:]

    def action(self, action, text=None):
        self.tick()
        if action == 'reset': self.reset()
        elif action == 'join' and self.status == 'waiting' and len(self.players) < 8:
            self.players.append({'name': f'Test {len(self.players)+1}', 'diamonds': 0})
        elif action == 'start': self.start()
        elif action == 'leave' and self.status == 'waiting' and self.players:
            self.players.pop()
        elif action == 'cancel' and self.status in ('waiting', 'playing'):
            self.status = 'cancelled'
            self.phase = 'finished'
            self.messages.append('Test: o‘yin bekor qilindi')
        elif action == 'expire' and self.status == 'waiting':
            self.deadline = self.clock(); self.tick()
        elif action == 'timeout' and self.status == 'playing':
            self.deadline = self.clock(); self.tick()
        elif action == 'ask_vote' and self.status == 'playing' and self.phase == 'question':
            self.phase = 'voting'
            self.deadline = self.clock() + 20
            self.messages.append('Test: ovoz berish boshlandi')
        elif action in ('vote_yes', 'vote_no') and self.status == 'playing' and self.phase == 'voting':
            voter = next(i for i in range(len(self.players)) if i != self.turn and i not in self.votes)
            self.votes[voter] = action == 'vote_yes'
            if len(self.votes) == len(self.players)-1:
                yes = sum(self.votes.values())
                self.messages.append(f'Test: ha {yes}, yo‘q {len(self.votes)-yes}')
                self.advance()
        elif action == 'chat' and self.status == 'playing':
            if not isinstance(text, str) or not 1 <= len(text.strip()) <= 300:
                raise ValueError('Invalid chat message')
            self.messages.append('Admin: ' + text.strip())
            self.messages = self.messages[-30:]
        elif action == 'question' and self.status == 'playing' and self.phase == 'question':
            if text is not None and (not isinstance(text, str) or not 1 <= len(text.strip()) <= 300):
                raise ValueError('Invalid question')
            self.messages.append(self.players[self.turn]['name'] + ': ' + (text.strip() if text is not None else 'Test savol'))
            self.messages = self.messages[-30:]
            self.advance()
        elif action == 'win' and self.status == 'playing' and not self.rewarded and self.phase == 'question':
            self.players[self.turn]['diamonds'] += 5
            self.rewarded = True
            self.messages.append(self.players[self.turn]['name'] + ': Test g‘alaba (+5 virtual olmos)')
            self.status = 'finished'
            self.phase = 'finished'
        else: raise ValueError('Invalid sandbox action')
        return self.state()

    def state(self):
        self.tick()
        return {'status': self.status, 'players': [p.copy() for p in self.players], 'turn': self.turn, 'messages': list(self.messages), 'phase': self.phase, 'votes': len(self.votes), 'missed': self.missed, 'seconds': max(0, int(self.deadline-self.clock())) if self.status in ('waiting', 'playing') else 0}
