"""Interactive, one-time game launch notice. Run from the bot's server directory."""
import ast
import asyncio
import json
import os
import sqlite3
from pathlib import Path

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramRetryAfter
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

TEXT = """🎮 <b>«Men Kimman?»ga 3 ta yangi o‘yin qo‘shildi!</b>

Do‘stlaringiz orasida kim eng tez hisoblaydi? Kimning rekordi eng baland?

🚘 <b>Night Drive</b> — 4 qatorli yo‘lda mashinalardan qoching va Rush 60’da bir daqiqada imkon qadar ko‘p ball to‘plang.

🟢 <b>Neon Jump</b> — sakrash kuchini tanlang, ustundan ustunga o‘ting va rekord o‘rnating.

🧮 <b>1+2=3</b> — do‘stingizni duelga chaqiring! 3 ta jon, 500 ballgacha poyga. Tezroq to‘g‘ri javob bergan ko‘proq ball oladi.

🏆 <b>Guruhingizda ham bellashing!</b> O‘yinni oching, «Guruhda o‘ynash»ni bosing va guruhni tanlang.

👇 Qaysi biridan boshlaysiz?"""


def config():
    values = {}
    if Path('.env').exists():
        for line in Path('.env').read_text().splitlines():
            key, _, val = line.strip().removeprefix('export ').partition('=')
            if key.strip() in ('BOT_TOKEN','OWNER_ID'):
                values[key.strip()] = val.strip().strip("'").strip('"')
    token = os.getenv('BOT_TOKEN') or values.get('BOT_TOKEN')
    owner = os.getenv('OWNER_ID') or values.get('OWNER_ID')
    if not owner:
        # Read just the owner's default without importing or starting the running bot.
        for node in ast.walk(ast.parse(Path('bot.py').read_text())):
            if (isinstance(node, ast.Call) and len(node.args)==2
                    and isinstance(node.args[0], ast.Constant) and node.args[0].value=='OWNER_ID'
                    and isinstance(node.args[1], ast.Constant)):
                owner = str(node.args[1].value)
    if not token or not owner or not owner.isdecimal():
        raise SystemExit("Serverda BOT_TOKEN va OWNER_ID sozlamalarini tekshiring.")
    return token, int(owner)


def audience(data, owner):
    return sorted({int(str(uid)) for uid in data['started_users']
                   if str(uid).isdecimal() and int(uid)>0} - {owner})


async def announce(bot, owner, users, db, confirm=input):
    name = (await bot.get_me()).username
    if name.lower() != 'menkimman1bot':
        raise SystemExit("Boshqa bot tanlangan. Yuborish bekor qilindi.")
    buttons = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=label, url=f'https://t.me/{name}?startapp={game}')]
        for label, game in [('🚘 Night Drive','nd'),('🟢 Neon Jump','nj'),('🧮 1+2=3','math')]])
    db.execute('CREATE TABLE IF NOT EXISTS launch_v1(uid INTEGER PRIMARY KEY, status TEXT)')
    known = dict(db.execute('SELECT uid,status FROM launch_v1'))
    todo = [uid for uid in users if uid not in known]
    print(f"Yangi qabul qiluvchilar: {len(todo)}. Oldingi noaniq urinishlar: {list(known.values()).count('pending')}.")
    if not todo:
        return

    async def send(uid):
        await bot.send_message(chat_id=uid, text=TEXT, parse_mode="HTML", reply_markup=buttons)

    await send(owner)
    print(f"Sinov xabari bot egasiga yuborildi. Uchala tugmani tekshiring.")
    if confirm(f"{len(todo)} kishiga yuborish uchun YUBORISH deb yozing: ").strip() != 'YUBORISH':
        print("Ommaviy yuborish bekor qilindi.")
        return
    for i, uid in enumerate(todo,1):
        # Reserve before sending so a crash or a second process cannot double-send.
        with db:
            if not db.execute("INSERT OR IGNORE INTO launch_v1 VALUES(?, 'pending')",(uid,)).rowcount:
                continue
        while True:
            try:
                await send(uid)
                status = 'sent'
                break
            except TelegramRetryAfter as exc:
                await asyncio.sleep(exc.retry_after + 1)
            except (TelegramForbiddenError, TelegramBadRequest):
                status = 'unavailable'
                break
        with db:
            db.execute("UPDATE launch_v1 SET status=? WHERE uid=?", (status,uid))
        if i % 50 == 0:
            print(f"{i}/{len(todo)}", flush=True)
        await asyncio.sleep(.10)
    totals = dict(db.execute("SELECT status, count(*) FROM launch_v1 GROUP BY status"))
    print(f"Yuborildi: {totals.get('sent',0)}. Yetkazilmadi: {totals.get('unavailable',0)}. Noaniq: {totals.get('pending',0)}.")


async def main():
    os.chdir(Path(__file__).resolve().parent)
    os.umask(0o077)
    token, owner = config()
    users = audience(json.loads(Path('stats.json').read_text()), owner)
    directory = Path('private_backups')
    directory.mkdir(exist_ok=True)
    db = sqlite3.connect(directory / 'games_notice.sqlite3')
    try:
        async with Bot(token=token) as bot:
            await announce(bot, owner, users, db)
    finally:
        db.close()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except (EOFError, KeyboardInterrupt):
        print("To‘xtatildi.")
    except Exception as exc:
        print(f"Xatolik: {type(exc).__name__}. Jarayon to‘xtadi. Qayta ishga tushirganda avvalgi urinishlar takrorlanmaydi.")
        raise SystemExit(1)
