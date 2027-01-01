"""Two-player arithmetic. One server clock, one guess per player per round."""
import asyncio
import secrets
import time
from urllib.parse import parse_qs

from aiohttp import web, WSMsgType

GOAL = 500
LIVES = 3
COUNTDOWN = 3
BREAK = .75


def problem(index):
    terms = 2 + min(3, index // 6)
    while True:
        total = 1 + secrets.randbelow(3)
        text = str(total)
        for _ in range(terms - 1):
            n = (1 + secrets.randbelow(3)) * secrets.choice((-1, 1))
            total += n
            text += ('+' if n > 0 else '−') + str(abs(n))
        if 1 <= total <= 3:
            return text, total


def awards(answers, target):
    correct = [ms for n, ms in answers.values() if n == target]
    fastest = min(correct, default=None)
    return [20 if n == target and ms == fastest else 10 if n == target else 0
            for n, ms in (answers.get(i, (None, None)) for i in range(2))]


def time_limit(index):
    return (max(1400, 3500 - 85 * index) + 450 * min(index // 6, 3)) / 1000


def winner(scores, lives):
    if (lives[0] == 0) != (lives[1] == 0):
        return 0 if lives[0] else 1
    if (not any(lives) or max(scores) >= GOAL) and scores[0] != scores[1]:
        return int(scores[1] > scores[0])
    return None


class Duel:
    def __init__(self, hub, public):
        self.hub = hub
        self.public = public
        self.code = secrets.token_urlsafe(10)
        self.players = []
        self.names = []
        self.ready = set()
        self.rematch = set()
        self.finished = False
        self.lives = [LIVES, LIVES]
        self.scores = [0, 0]
        self.round = -1
        self.done = False
        self.both = asyncio.Event()
        self.task = None

    async def send(self, kind, **kwargs):
        async def deliver(i, ws):
            if not ws.closed:
                try:
                    await ws.send_json(dict(kind=kind, me=i, names=self.names,
                                            scores=self.scores, lives=self.lives, **kwargs))
                except ConnectionError:
                    pass
        await asyncio.gather(*(deliver(i, ws) for i, ws in enumerate(self.players)))

    async def lobby(self):
        await self.send('lobby', code=self.code, public=self.public,
                        ready=list(self.ready), base=self.hub.base)

    async def receive(self, i, data):
        if self.done or not isinstance(data, dict):
            return
        if self.finished:
            if data.get('kind') == 'rematch':
                self.rematch.add(i)
                if len(self.rematch) == 2:
                    self.finished = False
                    self.rematch.clear()
                    self.scores = [0, 0]
                    self.lives = [LIVES, LIVES]
                    self.task = self.hub.club.spawn(self.play())
                else:
                    await self.send('rematch', requested=i)
            return
        if self.task is None and data.get('kind') == 'ready' and len(self.players) == 2:
            self.ready.add(i)
            if len(self.ready) == 2:
                self.task = self.hub.club.spawn(self.play())
            else:
                await self.lobby()
        elif self.round >= 0 and data.get('kind') == 'answer':
            n = data.get('value')
            elapsed = time.monotonic() - self.started
            if (data.get('round') == self.round and i not in self.answers
                    and type(n) is int and 1 <= n <= 3 and elapsed < self.limit):
                self.answers[i] = (n, round(1000 * elapsed))
                if len(self.answers) == 2:
                    self.both.set()

    async def notify_exit(self, i):
        await self.send('left', left=i, started=bool(self.task))
        for j, other in enumerate(self.players):
            if j != i and not other.closed:
                await other.close()

    async def play(self):
        await self.send('countdown', seconds=COUNTDOWN)
        await asyncio.sleep(COUNTDOWN)
        index = 0
        sudden = False
        while not self.done:
            self.limit = time_limit(index)
            text, target = problem(index)
            self.answers = {}
            self.both.clear()
            self.round = index
            self.started = time.monotonic()
            await self.send('ask', text=text, round=index, sudden=sudden, seconds=self.limit)
            try:
                await asyncio.wait_for(self.both.wait(), max(0, self.limit - (time.monotonic()-self.started)))
            except asyncio.TimeoutError:
                pass
            self.round = -1
            gain = awards(self.answers, target)
            self.scores = [a + b for a, b in zip(self.scores, gain)]
            self.lives = [max(0, hp - int(not pts)) for hp, pts in zip(self.lives, gain)]
            won = winner(self.scores, self.lives)
            sudden = won is None and (not any(self.lives) or max(self.scores) >= GOAL)
            self.finished = won is not None
            await self.send('result', target=target, gain=gain, final=won is not None,
                            winner=won, sudden=sudden)
            if won is not None:
                return
            index += 1
            await asyncio.sleep(BREAK)


class DuelHub:
    def __init__(self, club):
        self.club = club
        self.rooms = {}
        self.users = {}

    async def socket(self, request):
        ws = web.WebSocketResponse(heartbeat=20, max_msg_size=16384)
        await ws.prepare(request)
        room = None
        try:
            data = await ws.receive_json(timeout=12)
            raw = data['auth']
            user = self.club.verify(raw)
            if not user or abs(time.time()-int(parse_qs(raw)['auth_date'][0])) > 86400:
                raise ValueError
            uid = user['id']
            if not (await self.club.eligible(uid))[0]:
                await ws.send_json(dict(kind='error', text='Avval botga /start yuboring va kanalga obuna bo‘ling.'))
                return ws
            self.base = await self.club.link()
            mode = data.get('mode')
            if uid in self.users:
                await ws.send_json(dict(kind='error', text='Siz boshqa duelga kirgansiz.'))
                return ws
            if mode == 'join':
                candidate = self.rooms.get(str(data.get('code')))
                if not candidate or candidate.public or len(candidate.players) != 1:
                    await ws.send_json(dict(kind='error', text='Xona to‘lgan yoki yopilgan.'))
                    return ws
            elif mode in ('find', 'create'):
                candidate = None
                if mode == 'find':
                    candidate = next((r for r in self.rooms.values() if r.public and len(r.players)==1), None)
                if not candidate:
                    candidate = Duel(self, mode == 'find')
                    self.rooms[candidate.code] = candidate
            else:
                raise ValueError
            room = candidate
            self.users[uid] = room
            i = len(room.players)
            room.players.append(ws)
            room.names.append(' '.join(user['full_name'].split())[:22])
            await room.lobby()
            expiry = time.monotonic() + 300
            while not room.done:
                msg = await ws.receive(timeout=max(.01, expiry-time.monotonic()))
                if msg.type != WSMsgType.TEXT:
                    break
                await room.receive(i, msg.json())
                if room.task:
                    expiry = time.monotonic() + 300
        except asyncio.TimeoutError:
            if not ws.closed:
                await ws.send_json(dict(kind='error', text='Kutish vaqti tugadi.'))
        except (ValueError, KeyError, IndexError, TypeError):
            if not ws.closed:
                await ws.send_json(dict(kind='error', text='Telegram orqali qayta oching.'))
        except ConnectionError:
            pass
        finally:
            if room:
                self.rooms.pop(room.code, None)
                if self.users.get(uid) is room:
                    self.users.pop(uid)
                if not room.done:
                    room.done = True
                    if room.task:
                        room.task.cancel()
                    # Keep the notification alive when aiohttp cancels the leaving request.
                    self.club.spawn(room.notify_exit(i))
        return ws
