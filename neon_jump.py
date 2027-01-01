"""Neon Jump: replay tap timings, keep Telegram account and group records."""
import asyncio
import logging
import math
import secrets
import time
from pathlib import Path
from urllib.parse import parse_qs

from aiohttp import web
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

ROOT = Path(__file__).resolve().parent


def platform(seed, j):
    state = (seed + 7919*j) % 2147483647
    def rand():
        nonlocal state
        state = state*48271 % 2147483647
        return state/2147483647
    gap = 185 if j==1 else 152+67*rand()
    kind = 0 if j<2 else 1 if j==2 else 6 if j==3 else 0 if j<6 or rand()<.34 else 1+int(6*rand())
    return gap,kind,max(34,54-j*.46),rand()*6


def replay(seed,taps):
    # Each accepted jump has a release time, held duration and first landing frame (ms).
    score=streak=fire=land=0
    offset=0
    kind=0
    radius=54
    for j,item in enumerate(taps,1):
        if not isinstance(item,list) or len(item)!=3 or any(type(n)!=int for n in item):
            raise ValueError
        release,hold,now=item
        wait=release-land
        if not (0<=hold<=wait and 520<=now-release<=581 and now<=3600000):
            raise ValueError
        if kind==2 and wait>2000:
            raise ValueError
        if kind==3:
            offset+=min(11,radius*.95-offset)*(1-(1-min(1,wait/480))**2)
        length=70+235*min(1,hold/(790 if kind==5 else 1040))+(16 if kind==5 else 0)
        gap,kind,radius,phase=platform(seed,j)
        shift=21*math.sin(3*((release+520)/1000)+phase) if kind==4 else 0
        offset+=length-gap
        err=offset-shift
        limit=radius*.95
        if abs(err)>limit+1e-7:
            raise ValueError
        perfect=abs(err)<limit*.23
        streak=streak+1 if perfect else 0
        if streak and streak%10==0:
            fire=now+5000
        points=5 if streak==3 else 10 if streak==5 else 2 if perfect else 1
        score+=(points*(2 if kind==1 else 1)+(3 if kind==6 else 0))*(2 if fire>now else 1)
        land=now
    return score,land


class NeonJump:
    def __init__(self, club):
        self.club = club
        self.db = club.records.db
        self.runs = {}
        self.pending = set()
        self.db.execute("""CREATE TABLE IF NOT EXISTS jump_boards(
            chat INTEGER PRIMARY KEY, token TEXT UNIQUE, message INTEGER)""")

    async def card(self, chat, create=False):
        if create:
            with self.db:
                self.db.execute("INSERT OR IGNORE INTO jump_boards VALUES(?,?,0)",
                                (chat, secrets.token_urlsafe(12)))
        token, mid = self.db.execute("SELECT token,message FROM jump_boards WHERE chat=?", (chat,)).fetchone()
        url = await self.club.link() + "?startapp=njg_" + token
        kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="▶ PLAY", url=url)]])
        lines = ["🟢 NEON JUMP", "Sakrash kuchini tanlash uchun bosib turing va qo‘yib yuboring.", "", "Guruh rekordlari"]
        for i, (name, value) in enumerate(self.club.records.top(chat, "jump", 8), 1):
            lines.append(f"{i}. {name} — {value}")
        if len(lines) == 4:
            lines.append("Birinchi rekordni siz o‘rnating!")
        kwargs = dict(chat_id=chat, text="\n".join(lines), reply_markup=kb, parse_mode=None)
        if create:
            msg = await self.club.bot.send_message(**kwargs)
            with self.db:
                self.db.execute("UPDATE jump_boards SET message=? WHERE chat=?", (msg.message_id, chat))
        elif mid:
            await self.club.bot.edit_message_text(message_id=mid, **kwargs)

    async def command(self, message):
        if message.chat.type in ("group", "supergroup"):
            return await self.card(message.chat.id, True)
        url = await self.club.link() + "?startapp=nj"
        kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="▶ PLAY", url=url)]])
        await message.answer("🟢 Neon Jump", reply_markup=kb)

    async def refresh(self, chat):
        await asyncio.sleep(3)
        self.pending.discard(chat)
        try:
            await self.card(chat)
        except Exception:
            logging.info("Jump board could not be refreshed")

    def save(self, uid, name, group, score):
        if not score:
            return
        with self.db:
            for scope in {group, 0}:
                update = self.db.execute("""INSERT INTO scores VALUES(?,?,?,?,?)
                    ON CONFLICT(scope,mode,uid) DO UPDATE SET score=excluded.score,name=excluded.name
                    WHERE excluded.score>scores.score""", (scope, "jump", uid, name, score))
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
            row = self.db.execute("SELECT chat FROM jump_boards WHERE token=?", (str(data["group"]),)).fetchone()
            if not row:
                return web.json_response({"error": "Guruhda /jump orqali yangi havola oling."})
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
            taps = data.get("taps")
            try:
                if not isinstance(taps,list) or len(taps)>5000:
                    raise ValueError
                score, elapsed = replay(run[3],taps)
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
            result.update(top=self.club.records.top(scope,"jump"), own=self.club.records.best(scope,"jump",uid))
        result.update(best=self.club.records.best(0,"jump",uid),base=await self.club.link())
        return web.json_response(result)

    def install(self, app):
        async def script(request):
            return web.FileResponse(ROOT/"neon_jump.js",headers={"Cache-Control":"no-cache"})
        app.router.add_get("/neon_jump.js",script)
        app.router.add_post("/api/jump",self.api)
