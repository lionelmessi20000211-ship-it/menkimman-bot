"""Mahalla 2048. Authoritative moves, one saved town per player and scope."""
import json
import secrets
import time
from pathlib import Path
from urllib.parse import parse_qs

from aiohttp import web


def slide(board, direction):
    if direction not in ('L', 'R', 'U', 'D'):
        raise ValueError
    result = [0] * 16
    gain, paths = 0, []
    for line in range(4):
        cells = [line*4+i if direction in ('L', 'R') else i*4+line for i in range(4)]
        if direction in ('R', 'D'):
            cells.reverse()
        pending = [i for i in cells if board[i]]
        for dest in cells:
            if not pending:
                break
            src = pending.pop(0)
            paths.append([src, dest])
            value = board[src]
            if pending and board[pending[0]] == value:
                paths.append([pending.pop(0), dest])
                value *= 2
                gain += value
            result[dest] = value
    return result, gain, paths


def finished(board):
    return 0 not in board and all(slide(board, d)[0] == board for d in ('L', 'U'))


def new_board():
    cells = [0] * 16
    cells[5] = cells[6] = 2
    return cells


class City:
    def __init__(self, club):
        self.club = club
        self.db = club.records.db
        self.checked = {}
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS city_boards(
              chat INTEGER PRIMARY KEY, token TEXT UNIQUE, message INTEGER);
            CREATE TABLE IF NOT EXISTS city_draws(
              scope INTEGER, uid INTEGER, draws TEXT, PRIMARY KEY(scope,uid));
            CREATE TABLE IF NOT EXISTS city_games(
              scope INTEGER, uid INTEGER, cells TEXT, score INTEGER, revision INTEGER,
              PRIMARY KEY(scope,uid));
        """)

    async def api(self, request):
        try:
            data = await request.json()
            raw = data['auth']
            user = self.club.verify(raw)
            if not user or abs(time.time()-int(parse_qs(raw)['auth_date'][0])) > 86400:
                raise ValueError
            uid = user['id']
            action = data['action']
            if action not in ('open', 'move', 'restart', 'board'):
                raise ValueError
        except (TypeError, ValueError, KeyError, IndexError):
            return web.json_response(dict(error="Telegram orqali qayta oching."))
        group = 0
        if data.get('group'):
            found = self.db.execute('SELECT chat FROM city_boards WHERE token=?',
                                    (str(data['group']),)).fetchone()
            if not found:
                return web.json_response(dict(error="Guruh havolasi yoki a’zoligingizni tekshiring."))
            group = found[0]
        key = (group, uid)
        now = time.monotonic()
        if action != 'move' or self.checked.get(key, 0) <= now:
            self.checked.pop(key, None)
            if group and not await self.club.member(group, uid):
                return web.json_response(dict(error="Guruh a’zoligingizni tekshiring."))
            if not (await self.club.eligible(uid))[0]:
                return web.json_response(dict(error="Botga /start yuboring va kanalga obuna bo‘ling."))
            if len(self.checked) >= 2000:
                self.checked.pop(next(iter(self.checked)))
            self.checked[key] = now + 60
        if action == 'board':
            scope = group if data.get('local') else 0
            return web.json_response(dict(top=self.club.records.top(scope,'city'),
                                          own=self.club.records.best(scope,'city',uid)))
        directions = data.get('moves', data.get('dir'))
        if action == 'move' and (not isinstance(directions, str) or
                not 1 <= len(directions) <= 32 or any(d not in 'LRUD' for d in directions)):
            return web.json_response(dict(error="Yo‘nalish noto‘g‘ri."))
        db = self.db
        base = await self.club.link()
        with db:
            row = db.execute('SELECT cells,score,revision FROM city_games WHERE scope=? AND uid=?',
                             (group,uid)).fetchone()
            # Persist upcoming draws with the board so retries and other devices agree.
            deck = db.execute('SELECT draws FROM city_draws WHERE scope=? AND uid=?',
                              (group,uid)).fetchone()
            draws = json.loads(deck[0]) if row and deck else []
            def refill():
                while len(draws) < 32:
                    draws.append(secrets.randbelow(10000000))
            refill()
            paths, gain, spawn = [], 0, -1
            if not row:
                cells, score, rev = new_board(), 0, 1
            else:
                cells, score, rev = json.loads(row[0]), row[1], row[2]
                if data.get('rev') == rev:
                    if action == 'restart':
                        cells, score, rev = new_board(), 0, rev+1
                    elif action == 'move':
                        for direction in directions:
                            moved, points, paths = slide(cells, direction)
                            if moved == cells:
                                paths = []
                                continue
                            draw = draws.pop(0)
                            empty = [i for i,n in enumerate(moved) if not n]
                            spawn = empty[(draw // 10) % len(empty)]
                            moved[spawn] = 4 if draw % 10 == 0 else 2
                            gain += points
                            cells, score, rev = moved, score+points, rev+1
            if not deck or not row or rev != row[2]:
                if action == 'restart' and row and rev != row[2]:
                    draws.clear()
                refill()
                db.execute('INSERT OR REPLACE INTO city_draws VALUES(?,?,?)',
                           (group,uid,json.dumps(draws)))
            if not row or rev != row[2]:
                db.execute('INSERT OR REPLACE INTO city_games VALUES(?,?,?,?,?)',
                           (group,uid,json.dumps(cells),score,rev))
                if gain:
                    for scope in {0,group}:
                        db.execute("""INSERT INTO scores VALUES(?,?,?,?,?)
                            ON CONFLICT(scope,mode,uid) DO UPDATE SET score=excluded.score,name=excluded.name
                            WHERE excluded.score>scores.score""",
                            (scope,'city',uid,' '.join(user['full_name'].split())[:24],score))
        return web.json_response(dict(cells=cells, draws=draws, score=score, rev=rev, gain=gain, paths=paths,
            spawn=spawn, over=finished(cells), best=self.club.records.best(0,'city',uid),base=base))

    def install(self, app):
        async def script(request):
            return web.FileResponse(Path(__file__).with_name('city.js'),headers={'Cache-Control':'no-cache'})
        app.router.add_get('/city.js',script)
        app.router.add_post('/api/city',self.api)
