"""Night Drive: authoritative simulation, Telegram group cards and best scores."""

import asyncio
import json
import logging
import math
import random
import secrets
import sqlite3
import time
from pathlib import Path
from urllib.parse import parse_qs

from aiohttp import web, WSMsgType
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

ROOT = Path(__file__).resolve().parent
CARS = ("Matiz", "Damas", "Nexia 3", "Gentra", "Tracker")
MODES = ("solo", "race", "survival")
ATTACKS = ("oil", "bolt", "fog")
STEP = 0.05


class Records:
    def __init__(self, path):
        self.db = sqlite3.connect(path, timeout=0.5)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS scores(
          scope INTEGER, mode TEXT, uid INTEGER, name TEXT, score INTEGER,
          PRIMARY KEY(scope,mode,uid));
        CREATE INDEX IF NOT EXISTS top ON scores(scope,mode,score DESC,uid);
        CREATE TABLE IF NOT EXISTS boards(
          chat INTEGER PRIMARY KEY, token TEXT UNIQUE, message INTEGER);
        """)

    def best(self, scope, mode, uid):
        row = self.db.execute(
            "SELECT score FROM scores WHERE scope=? AND mode=? AND uid=?",
            (scope, mode, uid),
        ).fetchone()
        return row[0] if row else 0

    def top(self, scope, mode, limit=20):
        return self.db.execute(
            "SELECT name,score FROM scores WHERE scope=? AND mode=? ORDER BY score DESC,uid LIMIT ?",
            (scope, mode, limit),
        ).fetchall()

    def save(self, scope, mode, p):
        score = int(p.score if mode == "solo" else p.d)
        changed = False
        with self.db:
            for group in {0, scope}:
                cur = self.db.execute(
                    """INSERT INTO scores VALUES(?,?,?,?,?)
                    ON CONFLICT(scope,mode,uid) DO UPDATE SET score=excluded.score,name=excluded.name
                    WHERE excluded.score>scores.score""",
                    (group, mode, p.uid, p.name, score),
                )
                if group and cur.rowcount:
                    changed = True
        return changed

    def group(self, token):
        row = self.db.execute(
            "SELECT chat FROM boards WHERE token=?", (token,)
        ).fetchone()
        return row[0] if row else 0


class Driver:
    def __init__(self, user, car):
        self.uid = user["id"]
        self.name = " ".join(user["full_name"].split())[:18] or "Player"
        self.car = car
        self.lane = self.x = 1
        self.d = self.score = self.dead = self.next_row = 0
        self.hp = 3
        self.timers = {}
        self.item = ""
        self.connected = True
        self.saved = False

    def steer(self, direction):
        if self.hp and not self.timers.get("slip"):
            self.lane = max(0, min(2, self.lane + direction))

    def hit(self):
        if self.timers.get("safe"):
            return
        if self.timers.pop("shield", 0):
            self.timers["safe"] = 1
        else:
            self.hp -= 1
            self.timers["safe"] = 2

    def effect(self, kind):
        if kind == "repair":
            self.hp = min(3, self.hp + 1)
        elif kind in ATTACKS:
            self.item = kind
        else:
            self.timers[kind] = dict(nitro=3, slow=5, double=10, shield=30)[kind]


class Match:
    def __init__(self, mode, group=0):
        self.mode, self.group = mode, group
        self.code = secrets.token_urlsafe(10)
        self.players = {}
        self.host = None
        self.phase = "wait"
        self.age = self.elapsed = self.count = 0
        self.rows = {}
        self.rng = random.Random()
        self.last_safe = 1
        self.last_d = 0
        self.index = 0
        self.spills = []
        self.paused = False
        self.events = []

    def join(self, p):
        if self.phase != "wait" or len(self.players) >= (
            8 if self.mode == "survival" else 6
        ):
            raise ValueError("Xona to‘la yoki o‘yin boshlangan")
        if not self.players:
            self.host = p.uid
        self.players[p.uid] = p

    def start(self, uid):
        if (
            self.phase == "wait"
            and uid == self.host
            and (len(self.players) >= 2 or self.mode == "solo")
        ):
            self.phase = "count"
            self.count = 3 if self.mode != "solo" else 1

    def generate(self):
        # Rows are indexed by track position, so every client sees the same course.
        rng = self.rng
        safe = rng.choice([x for x in range(3) if abs(x - self.last_safe) <= 1])
        self.last_safe = safe
        self.last_d += max(37, 64 - self.last_d * 0.006)
        d = int(self.last_d)
        lanes = [x for x in range(3) if x != safe]
        rng.shuffle(lanes)
        kinds = ["car", "van"]
        if d > 260:
            kinds += ["cone", "hole"]
        if d > 530:
            kinds += ["barrier", "truck"]
        if d > 1400:
            kinds += ["oil", "wreck", "train"]
        items = []
        for x in lanes[: 1 + int(d > 400 and rng.random() < min(0.88, d / 2800))]:
            kind = rng.choice(kinds)
            # Lane changes stay outside the guaranteed open lane.
            origin = (
                lanes[1]
                if kind == "car"
                and d > 950
                and safe != 1
                and not items
                and rng.random() < 0.45
                else x
            )
            items.append([x, kind, origin])
            if origin != x:
                break
        if self.index % 4 == 2:
            options = ["nitro", "shield", "slow", "repair"]
            if self.mode == "solo":
                options.append("double")
            if self.mode == "survival":
                options += ["attack", "bolt", "fog"] * 2
            items.append([safe, rng.choice(options), safe])
        self.rows[self.index] = [d, items]
        self.index += 1

    def use(self, p):
        if self.phase != "run" or not p.hp or not p.item or self.mode != "survival":
            return
        others = [q for q in self.players.values() if q.hp and q is not p]
        if not others:
            return
        if p.item == "oil":
            self.spills.append((p.uid, p.lane, p.d - 3, self.elapsed + 7))
        else:
            q = max(others, key=lambda q: q.d)
            if not q.timers.pop("shield", 0):
                q.timers[p.item] = 2
        p.item = ""

    def advance(self, p):
        p.timers = {k: v - STEP for k, v in p.timers.items() if v > STEP}
        t = p.timers
        speed = min(240, 60 + int(p.d / 240) * 10)
        speed *= 1.28 if "nitro" in t else 1
        speed *= 0.56 if any(k in t for k in ("slow", "bolt", "hole", "slip")) else 1
        p.speed = int(speed)
        p.x += max(-0.29, min(0.29, p.lane - p.x))
        delta = speed / 3.6 * STEP
        p.d += delta
        p.score += delta * (4 if "double" in t else 2)
        for spill in self.spills[:]:
            uid, x, d, _ = spill
            if uid != p.uid and abs(p.d - d) < 2 and abs(x - p.x) < 0.45:
                self.spills.remove(spill)
                if not t.pop("shield", 0):
                    t["slip"] = 0.55
        if p.next_row not in self.rows:
            return
        d, items = self.rows[p.next_row]
        if p.d < d:
            return
        p.next_row += 1
        for x, k, _ in items:
            gap = abs(p.x - x)
            if gap >= 0.48:
                if gap < 0.7 and k in ("car", "van", "truck"):
                    p.score += 15
                continue
            if k in ("car", "van", "truck", "wreck", "barrier", "cone", "train"):
                p.hit()
            elif k in ("hole", "oil"):
                if not t.pop("shield", 0):
                    t["hole" if k == "hole" else "slip"] = 0.55
            else:
                p.effect("oil" if k == "attack" else k)
            break

    def tick(self):
        self.age += STEP
        if self.phase == "wait" or self.paused:
            if self.age >= 900:
                self.phase = "end"
            return
        if self.phase == "count":
            self.count -= STEP
            if self.count > 0:
                return
            self.phase = "run"
        if self.phase != "run":
            return
        self.elapsed += STEP
        live = [p for p in self.players.values() if p.hp]
        if not live:
            self.phase = "end"
            return
        front = max(p.d for p in live)
        while self.last_d < front + 135:
            self.generate()
        first = min(p.next_row for p in live)
        while self.rows and next(iter(self.rows)) < first:
            del self.rows[next(iter(self.rows))]
        self.spills = [s for s in self.spills if s[3] > self.elapsed]
        for p in live:
            self.advance(p)
            if not p.hp:
                p.dead = self.elapsed
        alive = sum(bool(p.hp) for p in live)
        if not alive or (self.mode == "survival" and alive <= 1) or self.elapsed >= 899.99999:
            self.phase = "end"

    def order(self):
        def rank(p):
            if self.mode == "survival":
                return (p.hp > 0, p.dead, p.d)
            return (p.d, p.score)

        return sorted(self.players.values(), key=rank, reverse=True)

    def snapshot(self, uid):
        order = self.order()
        p = self.players[uid]
        view = p if p.hp else next((q for q in order if q.hp), p)
        rows = [v for v in self.rows.values() if -4 < v[0] - view.d < 125]
        return dict(
            phase=self.phase,
            mode=self.mode,
            code=self.code,
            host=self.host == uid,
            me=uid,
            view=view.uid,
            count=math.ceil(self.count),
            pause=self.paused,
            players=[
                dict(
                    id=q.uid,
                    n=q.name,
                    c=q.car,
                    x=round(q.x, 2),
                    hp=q.hp,
                    d=round(q.d, 2),
                    score=int(q.score),
                    speed=getattr(q, "speed", 0),
                    fx=list(q.timers),
                    item=q.item,
                )
                for q in order
            ],
            rows=rows,
            oil=[[x, int(d)] for _, x, d, _ in self.spills],
        )


class Arcade:
    def __init__(self, bot, verify, eligible, dbfile=ROOT / "night_drive.sqlite3"):
        self.bot, self.verify, self.eligible = bot, verify, eligible
        self.records = Records(dbfile)
        self.rooms = {}
        self.live = {}
        self.pending = set()
        self.jobs = set()
        self.username = None
        self.sockets = set()

    async def link(self):
        if not self.username:
            self.username = (await self.bot.get_me()).username
        return "https://t.me/" + self.username

    async def card(self, chat, create=False):
        db = self.records.db
        row = db.execute(
            "SELECT token,message FROM boards WHERE chat=?", (chat,)
        ).fetchone()
        if not row:
            if not create:
                return
            row = (secrets.token_urlsafe(12), 0)
            with db:
                db.execute("INSERT OR IGNORE INTO boards VALUES(?,?,0)", (chat, row[0]))
        token, mid = row
        url = await self.link() + "?startapp=ndg_" + token
        kb = InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="▶ PLAY", url=url)]]
        )
        lines = ["🚗 NIGHT DRIVE", "Guruh rekordlari · Yakka o‘yin"]
        for i, (name, value) in enumerate(self.records.top(chat, "solo", 8), 1):
            lines.append(f"{i}. {name} — {value}")
        lines.append("Kim eng uzoqqa boradi?")
        body = "\n".join(lines)
        if create:
            msg = await self.bot.send_message(
                chat, body, parse_mode=None, reply_markup=kb
            )
            with db:
                db.execute(
                    "UPDATE boards SET message=? WHERE chat=?", (msg.message_id, chat)
                )
        elif mid:
            await self.bot.edit_message_text(
                text=body,
                parse_mode=None,
                chat_id=chat,
                message_id=mid,
                reply_markup=kb,
            )

    async def command(self, message):
        if message.chat.type in ("group", "supergroup"):
            await self.card(message.chat.id, True)
        else:
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="▶ PLAY", url=await self.link() + "?startapp=nd"
                        )
                    ]
                ]
            )
            await message.answer("🚗 Night Drive", reply_markup=kb)

    def refresh(self, chat):
        if chat in self.pending:
            return
        self.pending.add(chat)

        async def update():
            await asyncio.sleep(3)
            self.pending.discard(chat)
            try:
                await self.card(chat)
            except Exception:
                logging.warning("Night Drive card update unavailable")

        self.spawn(update())

    def spawn(self, coro):
        job = asyncio.create_task(coro)
        self.jobs.add(job)
        job.add_done_callback(self.jobs.discard)
        return job

    def record(self, m, p):
        if p.saved or not p.d:
            return
        p.saved = True
        try:
            if self.records.save(m.group, m.mode, p) and m.mode == "solo":
                self.refresh(m.group)
        except sqlite3.Error:
            logging.exception("Night Drive record error")

    async def run(self, m):
        loop = asyncio.get_running_loop()
        target = loop.time()
        try:
            while m.code in self.rooms:
                m.tick()
                for p in m.players.values():
                    if not p.hp or m.phase == "end":
                        self.record(m, p)
                if m.phase == "end":
                    await asyncio.sleep(1)
                    return
                target = max(target + STEP, loop.time() - 0.15)
                await asyncio.sleep(max(0, target - loop.time()))
        finally:
            m.phase = "end"
            self.rooms.pop(m.code, None)

    async def member(self, chat, uid):
        if not chat:
            return True
        try:
            info = await self.bot.get_chat_member(chat, uid)
            return info.status in ("member", "administrator", "creator") or bool(
                getattr(info, "is_member", False)
            )
        except Exception:
            return False

    async def transmit(self, ws, m, p):
        while not ws.closed:
            state = m.snapshot(p.uid)
            await asyncio.wait_for(ws.send_json(state, dumps=compact), 3)
            if state["phase"] == "end":
                break
            await asyncio.sleep(0.4 if m.phase == "wait" or m.paused else 0.1)
        await ws.close()

    async def solo_stream(self, ws, m, p):
        """Send track segments ahead. Replay only steering inputs, never accept points."""
        m.phase = "run"
        started = time.monotonic()
        steps = 0

        async def track(count):
            start = m.index
            for _ in range(count):
                m.generate()
            rows = [m.rows[i] for i in range(start, m.index)]
            await ws.send_json(dict(phase="track", rows=rows), dumps=compact)

        await track(48)
        await ws.send_json(dict(m.snapshot(p.uid), local=True), dumps=compact)
        async for msg in ws:
            if msg.type != WSMsgType.TEXT:
                break
            if time.monotonic() - started > 1800:
                raise ValueError("Sessiya tugadi")
            if msg.data == "hold":
                continue
            batch = msg.data
            if not 1 <= len(batch) <= 20 or set(batch) - set("012"):
                raise ValueError("Boshqaruv xato")
            if (steps + len(batch)) * STEP > time.monotonic() - started + .35:
                raise ValueError("O‘yin vaqtini tekshirib bo‘lmadi")
            for action in batch:
                lane = int(action)
                if abs(lane - p.lane) > 1:
                    raise ValueError("Yo‘lak xato")
                p.steer(lane - p.lane)
                m.tick()
                steps += 1
                if m.phase == "end":
                    self.record(m, p)
                    await ws.send_json(m.snapshot(p.uid), dumps=compact)
                    return
            if m.index - p.next_row <= 16:
                await track(32)

    async def socket(self, request):
        ws = web.WebSocketResponse(heartbeat=15, max_msg_size=16384)
        await ws.prepare(request)
        self.sockets.add(ws)
        m = tx = p = None
        try:
            data = await asyncio.wait_for(ws.receive_json(), 10)
            if not isinstance(data, dict):
                raise ValueError("So‘rov xato")
            raw = data.get("auth", "")
            user = self.verify(raw) if isinstance(raw, str) else None
            if (
                not user
                or abs(time.time() - int(parse_qs(raw).get("auth_date", ["0"])[0]))
                > 86400
            ):
                raise ValueError("Telegram orqali qayta oching")
            uid = user["id"]
            group = self.records.group(str(data.get("group", "")))
            if data.get("group") and not group:
                raise ValueError("Guruh havolasi eskirgan")
            code = str(data.get("join", ""))
            room = self.rooms.get(code)
            if code and not room:
                raise ValueError("Xona yopilgan. Yangisini yarating.")
            if room:
                group = room.group
            if not await self.member(group, uid):
                raise ValueError(
                    "Guruh a’zoligini tekshirib bo‘lmadi. Botga admin huquqi kerak bo‘lishi mumkin."
                )
            mode = data.get("mode", "solo")
            if mode not in MODES:
                raise ValueError("Rejim xato")
            if data.get("board"):
                await ws.send_json(
                    dict(
                        phase="board",
                        best=self.records.best(group, mode, uid),
                        top=self.records.top(group, mode),
                    )
                )
                return ws
            if not (await self.eligible(uid))[0]:
                raise ValueError("Botga /start yuboring va kanalga obuna bo‘ling")
            base = await self.link()
            if uid in self.live:
                raise ValueError("Boshqa o‘yin oynasini yoping")
            if code and self.rooms.get(code) is not room:
                raise ValueError("Xona yopildi")
            if len(self.live) >= 200:
                raise ValueError("Server band. Qayta urinib ko‘ring.")
            car = data.get("car")
            if type(car) != int or not 0 <= car < len(CARS):
                raise ValueError("Mashina xato")
            p = Driver(user, car)
            game = room or Match(mode, group)
            if room and (game.mode == "solo" or uid in game.players):
                raise ValueError("Kirish yopiq")
            game.join(p)
            m = game
            self.live[uid] = m
            local = not room and mode == "solo" and data.get("local") is True
            if not room and not local:
                self.rooms[m.code] = m
                self.spawn(self.run(m))
                if mode == "solo":
                    m.start(uid)
            await ws.send_json(
                dict(
                    phase="info",
                    base=base,
                    group=(
                        self.records.db.execute(
                            "SELECT token FROM boards WHERE chat=?", (group,)
                        ).fetchone()[0]
                        if group
                        else ""
                    ),
                )
            )
            if local:
                await self.solo_stream(ws, m, p)
                return ws
            tx = self.spawn(self.transmit(ws, m, p))
            last = 0
            async for msg in ws:
                if msg.type != WSMsgType.TEXT:
                    break
                now = time.monotonic()
                if now - last < 0.035:
                    continue
                last = now
                action = msg.data
                if action == "start":
                    m.start(uid)
                if m.phase != "run":
                    continue
                if action == "pause" and m.mode == "solo":
                    m.paused = not m.paused
                if m.paused:
                    continue
                if action in ("L", "R"):
                    p.steer(-1 if action == "L" else 1)
                if action == "use":
                    m.use(p)
        except (ValueError, TypeError, asyncio.TimeoutError) as err:
            if not ws.closed:
                await ws.send_json(
                    {
                        "error": (
                            str(err)[:120]
                            if type(err) == ValueError
                            else "Qayta urinib ko‘ring"
                        )
                    }
                )
        finally:
            if tx:
                tx.cancel()
            if m:
                self.live.pop(p.uid, None)
                if m.phase == "wait":
                    m.players.pop(p.uid, None)
                    m.host = next(iter(m.players), None)
                elif m.phase != "end":
                    p.connected = False
                    if p.hp:
                        p.hp = 0
                        p.dead = m.elapsed
                    self.record(m, p)
                if not any(q.connected for q in m.players.values()):
                    self.rooms.pop(m.code, None)
            self.sockets.discard(ws)
            await ws.close()
        return ws

    def install(self, app):
        async def script(request):
            return web.FileResponse(
                ROOT / "night_drive.js", headers={"Cache-Control": "no-cache"}
            )

        async def close(app):
            for ws in list(self.sockets):
                await ws.close()
            jobs = list(self.jobs)
            for job in jobs:
                job.cancel()
            await asyncio.gather(*jobs, return_exceptions=True)
            self.records.db.close()

        app.router.add_get("/night_drive.js", script)
        app.router.add_get("/api/drive/ws", self.socket)
        app.on_shutdown.append(close)


def compact(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False)
