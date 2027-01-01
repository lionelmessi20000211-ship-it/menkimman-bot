"""1+2=3 • Telegram account and group high scores."""
import asyncio
import logging
import secrets
import time
from pathlib import Path
from urllib.parse import parse_qs

from aiohttp import web
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

ROOT = Path(__file__).resolve().parent


def question(seed, i):
    # Keep in sync with quick_math.js. Reject sums outside the three keys.
    state = (seed + 7919 * i) % 2147483646 + 1

    def draw(n):
        nonlocal state
        state = state * 48271 % 2147483647
        return state % n

    extra = min(i // 6, 3)
    while True:
        total = 1 + draw(3)
        for _ in range(1 + extra):
            term = 1 + draw(3)
            total += term if draw(2) else -term
        if 1 <= total <= 3:
            return total, max(1400, 3500 - 85 * i) + 450 * extra


def replay(seed, answers):
    elapsed = score = 0
    for i, item in enumerate(answers):
        if not isinstance(item, list) or len(item) != 2 or any(type(x) != int for x in item):
            raise ValueError
        value, ms = item
        target, limit = question(seed, i)
        if value != target or not 70 <= ms < limit:
            raise ValueError
        elapsed += ms
        score += 10 + (limit - ms) * 10 // limit
    return score, elapsed


class QuickMath:
    def __init__(self, club):
        self.club = club
        self.db = club.records.db
        self.runs = {}
        self.pending = set()
        self.db.execute("""CREATE TABLE IF NOT EXISTS math_boards(
            chat INTEGER PRIMARY KEY, token TEXT UNIQUE, message INTEGER)""")

    async def card(self, chat, create=False):
        if create:
            with self.db:
                self.db.execute("INSERT OR IGNORE INTO math_boards VALUES(?,?,0)",
                                (chat, secrets.token_urlsafe(12)))
        token, mid = self.db.execute("SELECT token,message FROM math_boards WHERE chat=?", (chat,)).fetchone()
        url = await self.club.link() + "?startapp=mathg_" + token
        kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="▶ PLAY", url=url)]])
        lines = ["🧮 1+2=3", "Tez hisoblang va 1, 2 yoki 3 ni tanlang!", "", "Guruh rekordlari"]
        for i, (name, value) in enumerate(self.club.records.top(chat, "math", 8), 1):
            lines.append(f"{i}. {name} — {value}")
        if len(lines) == 4:
            lines.append("Birinchi rekordni siz o‘rnating!")
        kwargs = dict(chat_id=chat, text="\n".join(lines), reply_markup=kb, parse_mode=None)
        if create:
            msg = await self.club.bot.send_message(**kwargs)
            with self.db:
                self.db.execute("UPDATE math_boards SET message=? WHERE chat=?", (msg.message_id, chat))
        elif mid:
            await self.club.bot.edit_message_text(message_id=mid, **kwargs)

    async def command(self, message):
        if message.chat.type in ("group", "supergroup"):
            return await self.card(message.chat.id, True)
        url = await self.club.link() + "?startapp=math"
        kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="▶ PLAY", url=url)]])
        await message.answer("🧮 1+2=3", reply_markup=kb)

    async def refresh(self, chat):
        await asyncio.sleep(3)
        self.pending.discard(chat)
        try:
            await self.card(chat)
        except Exception:
            logging.info("Math board could not be refreshed")

    def save(self, uid, name, group, score):
        if not score:
            return
        with self.db:
            for scope in {group, 0}:
                update = self.db.execute("""INSERT INTO scores VALUES(?,?,?,?,?)
                    ON CONFLICT(scope,mode,uid) DO UPDATE SET score=excluded.score,name=excluded.name
                    WHERE excluded.score>scores.score""", (scope, "math", uid, name, score))
                if scope and update.rowcount and scope not in self.pending:
                    self.pending.add(scope)
                    self.club.spawn(self.refresh(scope))

    async def api(self, request):
        try:
            data = await request.json()
            raw = data["auth"]
            user = self.club.verify(raw)
            if not user or abs(time.time()-int(parse_qs(raw)["auth_date"][0])) > 86400:
                raise ValueError
            uid = user["id"]
            action = data["action"]
        except (TypeError, ValueError, IndexError, KeyError):
            return web.json_response({"error": "Telegram orqali qayta oching."})
        group = 0
        if data.get("group"):
            row = self.db.execute("SELECT chat FROM math_boards WHERE token=?", (str(data["group"]),)).fetchone()
            if not row:
                return web.json_response({"error": "Guruhda /race math orqali yangi havola oling."})
            group = row[0]
            if not await self.club.member(group, uid):
                return web.json_response({"error": "Guruh a’zoligini tekshirib bo‘lmadi."})
        now = time.monotonic()
        result = {}
        if action == "start":
            if not (await self.club.eligible(uid))[0]:
                return web.json_response({"error": "Botga /start yuboring va kanalga obuna bo‘ling."})
            while self.runs and (len(self.runs) >= 2500 or next(iter(self.runs.values()))[0] < now-3600):
                self.runs.pop(next(iter(self.runs)))
            key = secrets.token_urlsafe(16)
            seed = secrets.randbelow(10000000)
            self.runs[key] = (time.monotonic(), uid, group, seed)
            result.update(run=key, seed=seed)
        elif action == "finish":
            key = str(data.get("run"))
            run = self.runs.get(key)
            if not run or run[1:3] != (uid,group) or now-run[0] > 3600:
                return web.json_response({"error": "Sessiya tugadi. Yangi o‘yin boshlang."})
            answers = data.get("answers")
            try:
                if not isinstance(answers,list) or len(answers)>5000:
                    raise ValueError
                score, elapsed = replay(run[3],answers)
                if elapsed > (now-run[0])*1000+300:
                    raise ValueError
            except ValueError:
                return web.json_response({"error": "Natija tasdiqlanmadi."})
            if len(run)==4:
                self.save(uid," ".join(user["full_name"].split())[:24],group,score)
                self.runs[key]=(*run,score)
            result["score"]=self.runs[key][4]
        elif action == "board":
            scope = group if data.get("local") else 0
            result.update(top=self.club.records.top(scope,"math"), own=self.club.records.best(scope,"math",uid))
        result.update(best=self.club.records.best(0,"math",uid),base=await self.club.link())
        return web.json_response(result)

    def install(self, app):
        from math_duel import DuelHub
        self.duels = DuelHub(self.club)
        app.router.add_get("/api/math/duel", self.duels.socket)
        async def script(request):
            return web.FileResponse(ROOT/"quick_math.js",headers={"Cache-Control":"no-cache"})
        app.router.add_get("/quick_math.js",script)
        app.router.add_post("/api/math",self.api)
