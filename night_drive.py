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
MODES = ("solo", "rush", "race", "survival")
ATTACKS = ("oil", "bolt", "fog")
STEP = 0.05
POWER = {"nitro": 5, "shield": 30, "slow": 8, "ghost": 7, "wave": 3}
TRAFFIC = ("car", "van", "truck", "brake", "oncoming")


class Records:
    def __init__(self, path):
        self.db = sqlite3.connect(path, timeout=0.5)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS scores(
          scope INTEGER, mode TEXT, uid INTEGER, name TEXT, score INTEGER,
          PRIMARY KEY(scope,mode,uid));
        CREATE INDEX IF NOT EXISTS top ON scores(scope,mode,score DESC,uid);
        CREATE TABLE IF NOT EXISTS ghosts(
          scope INTEGER, uid INTEGER, score INTEGER, car INTEGER, trace TEXT,
          PRIMARY KEY(scope,uid));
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
        score = int(p.score if mode in ("solo","rush") else p.d)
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
                    if mode == "solo":
                        self.db.execute("DELETE FROM ghosts WHERE scope=? AND uid=?", (group, p.uid))
                        if p.trace:
                            self.db.execute("INSERT INTO ghosts VALUES(?,?,?,?,?)",
                                            (group, p.uid, score, p.car, compact(p.trace)))
        return changed

    def rival(self, group, uid):
        if not group:
            return None
        row = self.db.execute("""SELECT s.name,s.score,g.car,g.trace
              FROM scores s LEFT JOIN ghosts g ON g.scope=s.scope AND g.uid=s.uid AND g.score=s.score
              WHERE s.scope=? AND s.mode='solo' AND s.uid!=? ORDER BY s.score DESC,s.uid LIMIT 1""",
              (group,uid)).fetchone()
        if row:
            return dict(name=row[0], score=row[1], car=row[2], trace=json.loads(row[3]) if row[3] else [])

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
        self.width = 3
        self.d = self.score = self.dead = self.next_row = 0
        self.penalty = self.coins = 0
        self.hp = 3
        self.timers = {}
        self.item = ""
        self.reserve = ""
        self.connected = True
        self.saved = False
        self.steps = self.combo = self.life_ticks = 0
        self.activate = self.rescued = False
        self.trace = []

    def steer(self, direction):
        if self.hp and not self.timers.get("slip"):
            self.lane = max(0, min(self.width-1, self.lane + direction))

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
        self.expired = False
        self.phase = "wait"
        self.age = self.elapsed = self.count = 0
        self.rows = {}
        self.rng = random.Random()
        self.width = 3
        self.last_safe = 1
        self.challenge = False
        self.auto_bonus = False
        self.powers = []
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
            self.age = 0
            self.phase = "count"
            self.count = 3 if self.mode != "solo" else 1

    def fast_wave(self):
        rng = self.rng
        i = self.index
        # Always leave a connected escape route through consecutive waves.
        safe = rng.choice([x for x in range(4) if abs(x-self.last_safe)==1])
        self.last_safe = safe
        self.last_d += max(39, 49 - self.last_d * .004)
        lanes = [x for x in range(4) if x != safe]
        rng.shuffle(lanes)
        count = 2 + int(i > 3 and rng.random() < min(.75, i/50))
        if i == 0:
            lanes.remove(1)
        items = [[x, rng.choice(("car","van","truck","car","oncoming")), x]
                 for x in lanes[:count]]
        if self.mode == "rush":
            bonus = {5:"shield", 17:"slow"}.get(i % 24, "coin")
        elif self.mode == "solo":
            bonus = ("nitro","shield","slow","ghost","wave")[(i//9)%5] if i%9==4 else None
            if i%6==5:
                items[0][1] = rng.choice(("cone","barrier","oil","crate"))
        else:
            options = ["nitro","shield","slow","repair"]
            if self.mode == "survival":
                options += ["attack","bolt","fog"]*2
            bonus = rng.choice(options) if i%9==4 else None
        if bonus:
            items.append([safe, bonus, safe])
        self.rows[i] = [int(self.last_d), items]
        self.index += 1

    def generate(self):
        if self.width == 4:
            return self.fast_wave()
        # Rows are indexed by track position, so every client sees the same course.
        rng = self.rng
        safe = rng.choice([x for x in range(3) if abs(x - self.last_safe) <= 1])
        if self.challenge:
            if self.index < 3 or self.last_safe == safe:
                safe = self.rng.choice([0,2]) if self.last_safe == 1 else 1
        self.last_safe = safe
        self.last_d += max(45, 50 - self.last_d * .002) if self.challenge else max(37, 64 - self.last_d * .006)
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
        if self.challenge:
            if self.index == 0:
                items = [[2-safe, "car", 2-safe]]
            elif self.index == 1:
                items = [[lanes[0], "brake", lanes[0]]]
            elif self.index in (2, 3, 4):
                x = lanes[0]
                items = [[x, ("crate", "oncoming", "car")[self.index-2], x]]
            elif rng.random() < .42:
                x = lanes[0]
                items = [[x,rng.choice(["crate","brake","oncoming"]),x]]
            if self.index % 3 == 0:
                if not self.powers:
                    self.powers = list(POWER)
                    rng.shuffle(self.powers)
                    if not self.index:
                        self.powers.remove("nitro")
                        self.powers.append("nitro")
                items.append([safe, self.powers.pop(), safe])
        elif self.index % 4 == 2:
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

    def challenge_step(self, p):
        p.steps += 1
        t = p.timers
        if p.activate and p.item:
            t[p.item] = POWER[p.item]
            p.item, p.reserve = p.reserve, ""
        p.activate = False
        speed = min(180, 76 + int(p.d / 230) * 8)
        if self.width == 4:
            speed = min(170, 116 + int(p.d / 180) * 9)
        speed *= 1.28 if "nitro" in t else 1
        speed *= .56 if any(k in t for k in ("slow", "hole", "slip")) else 1
        p.speed = int(speed)
        p.x += max(-.29, min(.29, p.lane - p.x))
        delta = speed / 3.6 * STEP
        p.d += delta
        p.score += delta * (4 if "double" in t else 2)
        row = self.rows.get(p.next_row)
        if row and p.d >= row[0]:
            p.next_row += 1
            self.challenge_row(p, row[1])
        if self.mode == "rush" and p.steps + p.penalty >= 1200:
            self.phase = "end"
        if p.hp == 1 and not p.rescued:
            p.life_ticks += 1
            if p.life_ticks >= 240:
                p.hp = 2
                p.rescued = True
        else:
            p.life_ticks = 0
        if self.group and p.steps % 10 == 0:
            p.trace.append([round(p.d, 1), round(p.x, 2), int(p.score)])

    def challenge_row(self, p, items):
        near = False
        crash = False
        for x, k, _ in items:
            gap = abs(p.x - x)
            if self.mode == "rush" and k in ("coin","shield","slow"):
                if gap < .48:
                    if k == "coin":
                        p.coins += 1
                        p.score += 30 + min(5, p.coins) * 10
                    else:
                        p.timers[k] = 5 if k == "slow" else 60
                elif k == "coin":
                    p.coins = 0
                continue
            if k in POWER or k == "repair":
                if gap < .48:
                    if k == "repair":
                        p.hp = min(3, p.hp + 1)
                    elif self.auto_bonus:
                        p.timers[k] = POWER[k]
                    elif not p.item:
                        p.item = k
                    elif not p.reserve:
                        p.reserve = k
                continue
            if gap < .48:
                crash = True
                if "ghost" in p.timers or "wave" in p.timers:
                    return
                p.combo = 0
                if self.mode == "rush":
                    if "safe" not in p.timers:
                        if not p.timers.pop("shield", 0):
                            p.penalty = min(1200-p.steps, p.penalty+60)
                            p.coins = 0
                        p.timers["safe"] = 1.5
                    break
                if k in ("hole", "oil"):
                    if not p.timers.pop("shield", 0):
                        p.timers["hole" if k == "hole" else "slip"] = .55
                else:
                    p.hit()
                break
            if gap < (.95 if self.mode == "rush" else .8) and k in TRAFFIC:
                near = True
        if not crash and near and "wave" not in p.timers and "ghost" not in p.timers:
            p.combo = min(4, p.combo + 1)
            p.score += 15 * (1, 2, 3, 5, 10)[p.combo]

    def advance(self, p):
        p.timers = {k: v - STEP for k, v in p.timers.items() if v > STEP}
        t = p.timers
        if self.challenge:
            return self.challenge_step(p)
        speed = min(240, 60 + int(p.d / 240) * 10)
        if self.width == 4:
            speed = min(175, 114 + int(p.d / 200)*9)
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
            if k in ("car", "van", "truck", "oncoming", "wreck", "barrier", "cone", "train"):
                p.hit()
            elif k in ("hole", "oil"):
                if not t.pop("shield", 0):
                    t["hole" if k == "hole" else "slip"] = 0.55
            else:
                p.effect("oil" if k == "attack" else k)
                if self.auto_bonus and p.item:
                    self.use(p)
            break

    def tick(self):
        self.age += STEP
        if self.phase == "wait" or self.paused:
            if self.age >= 900:
                self.expired = self.phase == "wait"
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
            phase=self.phase, expired=self.expired, saved=p.saved,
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
        self.recovery = {}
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

    async def group_menu(self, chat):
        # One persistent group link per game. Leave existing score cards untouched.
        base = await self.link()
        rows = []
        db = self.records.db
        with db:
            for table, prefix, title in (
                ("boards", "ndg_", "🚘 Night Drive"),
                ("jump_boards", "njg_", "🟢 Neon Jump"),
                ("math_boards", "mathg_", "🧮 1+2=3"),
                ("city_boards", "cityg_", "🏡 Mahalla 2048"),
            ):
                db.execute(f"INSERT OR IGNORE INTO {table} VALUES(?,?,0)",
                           (chat, secrets.token_urlsafe(12)))
                token = db.execute(f"SELECT token FROM {table} WHERE chat=?", (chat,)).fetchone()[0]
                rows.append([InlineKeyboardButton(text="▶ " + title,
                             url=base + "?startapp=" + prefix + token)])
        await self.bot.send_message(
            chat_id=chat,
            text="🏆 Guruhda o‘ynash\nO‘yinni tanlang va guruh rekordini yangilang!\n"
                 "Natijalar har bir o‘yinning «Reyting» bo‘limida.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
        )

    async def command(self, message):
        if (message.chat.type in ("group", "supergroup")
                and (getattr(message, "text", "") or "").split()[1:] == ["drive"]):
            return await self.group_menu(message.chat.id)
        if (getattr(message, "text", "") or "").split()[1:] == ["math"]:
            return await self.math.command(message)
        if (getattr(message, "text", "") or "").split()[1:] == ["jump"]:
            return await self.jump.command(message)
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
        try:
            changed = self.records.save(m.group, m.mode, p)
            p.saved = True
            if changed and m.mode == "solo":
                self.refresh(m.group)
        except sqlite3.Error:
            p.retry_after = time.monotonic() + 5
            logging.exception("Night Drive record error")

    async def run(self, m):
        loop = asyncio.get_running_loop()
        target = loop.time()
        try:
            while m.code in self.rooms:
                m.tick()
                for p in m.players.values():
                    if m.phase == "end" or (not p.hp and not p.saved and time.monotonic() >= getattr(p, "retry_after", 0)):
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
        try:
            while not ws.closed:
                state = m.snapshot(p.uid)
                await asyncio.wait_for(ws.send_json(state, dumps=compact), 3)
                if state["phase"] == "end":
                    break
                await asyncio.sleep(0.4 if m.phase == "wait" or m.paused else 0.1)
        except (ConnectionError, asyncio.TimeoutError):
            pass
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

        # Restore only positions and effects already replayed on the server.
        if m.index:
            await ws.send_json(dict(phase="track", rows=[m.rows[i] for i in range(p.next_row,m.index)]),dumps=compact)
            if m.index-p.next_row <= 16:
                await track(32)
        else:
            await track(48)
        initial = dict(m.snapshot(p.uid), local=True, autoBonus=m.auto_bonus, best=self.records.best(0,m.mode,p.uid))
        if m.challenge:
            initial.update(version=6 if m.width==4 else 5, rival=self.records.rival(m.group,p.uid) if m.mode=="solo" else None)
            if p.steps:
                initial["checkpoint"] = dict(
                    steps=p.steps, penalty=p.penalty, coins=p.coins, lane=p.lane, goal=p.lane, x=p.x, d=p.d, points=p.score,
                    hp=p.hp, fx=p.timers, item=p.item, reserve=p.reserve, combo=p.combo,
                    life=p.life_ticks, rescued=p.rescued, speed=p.speed
                )
        await ws.send_json(initial, dumps=compact)
        async for msg in ws:
            if msg.type != WSMsgType.TEXT:
                break
            if time.monotonic() - started > 1800:
                raise ValueError("Sessiya tugadi")
            if msg.data == "leave":
                m.abandoned = True
                return
            if msg.data == "hold":
                continue
            batch = msg.data
            if not 1 <= len(batch) <= 20 or set(batch) - set("01234567" if m.width==4 else "012345" if m.challenge else "012"):
                raise ValueError("Boshqaruv xato")
            if (steps + len(batch)) * STEP > time.monotonic() - started + .35:
                raise ValueError("O‘yin vaqtini tekshirib bo‘lmadi")
            for action in batch:
                p.activate = not m.auto_bonus and int(action) >= m.width
                lane = int(action) % m.width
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

    def remember(self, m, p):
        # Only one checkpoint per Telegram account, with bounded memory.
        if len(self.recovery) >= 200:
            self.recovery.pop(next(iter(self.recovery)))
        key = p.uid
        self.recovery[key] = m
        stamp = m.recovery_stamp = object()
        def expire():
            current = self.recovery.get(key)
            if current and current.recovery_stamp is stamp:
                self.recovery.pop(key, None)
        asyncio.get_running_loop().call_later(60, expire)

    async def socket(self, request):
        ws = web.WebSocketResponse(heartbeat=15, max_msg_size=16384)
        await ws.prepare(request)
        self.sockets.add(ws)
        m = tx = p = None
        local = False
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
            resume = str(data.get("resume",""))
            if uid in self.live and self.live[uid].phase != "end":
                if resume and self.live[uid].code == resume:
                    await ws.send_json(dict(error="Oldingi ulanish yopilmoqda",retry=True))
                    return ws
                raise ValueError("Boshqa o‘yin oynasini yoping")
            if code and self.rooms.get(code) is not room:
                raise ValueError("Xona yopildi")
            if len(self.live) >= 200:
                raise ValueError("Server band. Qayta urinib ko‘ring.")
            car = data.get("car")
            if type(car) != int or not 0 <= car < len(CARS):
                raise ValueError("Mashina xato")
            local = not room and mode in ("solo","rush") and data.get("local") is True
            if mode == "rush" and (not local or data.get("version") != 6):
                raise ValueError("Rush rejimini yangilang")
            auto_bonus = data.get("autoBonus") is True
            if resume:
                previous = self.recovery.get(uid)
                if (not local or not previous or previous.code != resume
                        or previous.auto_bonus != auto_bonus or previous.mode != mode or previous.group != group or data.get("version") != (6 if previous.width==4 else 5)):
                    raise ValueError("Poygani tiklash vaqti tugadi. Qayta boshlang.")
                m = self.recovery.pop(uid)
                p = m.players[uid]
                p.connected = True
                p.saved = False
            else:
                p = Driver(user, car)
                game = room or Match(mode, group)
                if room and (game.mode == "solo" or uid in game.players):
                    raise ValueError("Kirish yopiq")
                width = 4 if data.get("version")==6 else 3
                if room and (game.width != width or game.auto_bonus != auto_bonus):
                    raise ValueError("Ikkala o‘yinchi ham mini-appni qayta ochishi kerak.")
                game.auto_bonus = auto_bonus
                p.width = game.width = width
                game.join(p)
                m = game
                self.recovery.pop(uid, None)
                m.challenge = local and data.get("version") in (5,6)
            self.live[uid] = m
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
            last = {}
            async for msg in ws:
                if msg.type != WSMsgType.TEXT:
                    break
                now = time.monotonic()
                action = msg.data
                if action not in ("start", "pause", "L", "R", "use"):
                    continue
                if now - last.get(action, -1) < .025:
                    continue
                last[action] = now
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
        except ConnectionError:
            pass
        except (ValueError, TypeError, asyncio.TimeoutError) as err:
            if local and m:
                m.abandoned = True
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
                if self.live.get(p.uid) is m:
                    self.live.pop(p.uid, None)
                if local and m.phase != "end":
                    self.record(m,p)
                    if m.challenge and not getattr(m,"abandoned",False):
                        self.remember(m,p)
                elif m.phase in ("wait", "count"):
                    if m.phase=="count" and len(m.players)<=2:
                        m.phase="wait"
                        m.count=0
                        m.age=0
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
        from neon_jump import NeonJump
        self.jump = NeonJump(self)
        self.jump.install(app)
        from quick_math import QuickMath
        self.math = QuickMath(self)
        self.math.install(app)
        from city import City
        self.city = City(self)
        self.city.install(app)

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
            self.recovery.clear()
            self.records.db.close()

        app.router.add_get("/night_drive.js", script)
        app.router.add_get("/api/drive/ws", self.socket)
        app.on_shutdown.append(close)


def compact(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False)
