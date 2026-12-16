"""Owner-only health checks and scheduled reporting; no private player data."""
import asyncio
import json
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path


def snapshot(data, rooms, games, stats_file, audio_dir=None, now=None):
    now = time.time() if now is None else now
    issues = []
    path = Path(stats_file)
    if path.exists():
        try:
            with path.open(encoding='utf-8') as f:
                if not isinstance(json.load(f), dict): raise ValueError()
        except (OSError, ValueError): issues.append('Statistika fayli o‘qilmadi')
    elif data.get('users'): issues.append('Statistika fayli mavjud emas')
    if audio_dir is None: audio_dir = Path(__file__).resolve().parent / "audio" / "v1"
    audio_count = sum(1 for p in Path(audio_dir).glob('*/*.wav') if p.stat().st_size > 44)
    if audio_count < 160: issues.append('Audio resurslari yetishmaydi')
    if any(not isinstance(v, (int,float)) or v < 0 for v in data.get('diamonds', {}).values()): issues.append('Noto‘g‘ri olmos balansi')
    return {'users':len(data.get('users',[])), 'player_games':sum(data.get('games_played',{}).values()), 'wins':sum(data.get('wins',{}).values()), 'rooms':sum(r.get('status') in ('waiting','lobby','playing') for r in rooms.values()), 'group_games':len(games), 'audio_files':audio_count,'issues':issues,'checked_at':now}


def due_periods(state, now):
    local = now.astimezone(timezone(timedelta(hours=5)))
    if local.hour < 9: return []
    day = local.date().isoformat()
    week = '%04d-W%02d' % local.isocalendar()[:2]
    return [(kind,key) for kind,key in [('daily',day),('weekly',week)] if state.get(kind)!=key]


def report_text(s, kind):
    return (f'Men Kimman? — {kind}\nFoydalanuvchilar: {s["users"]}\n'
            f'O‘yinchi ishtiroklari (jami): {s["player_games"]}\nG‘alabalar (jami): {s["wins"]}\n'
            f'Mini App faol xonalari: {s["rooms"]}\nGuruh o‘yinlari: {s["group_games"]}\n'
            f'Audio: {s["audio_files"]}/160\nMuammolar: '+('; '.join(s['issues']) or 'Aniqlanmadi'))


async def monitor(bot, owner, data, rooms, games, stats_file, save):
    while True:
        try:
            state = data.setdefault('diagnostic_state', {})
            s = await asyncio.to_thread(snapshot, data.copy(), rooms.copy(), games.copy(), stats_file)
            try: await asyncio.wait_for(bot.get_me(), timeout=15)
            except Exception: s['issues'].append('Telegram API tekshiruvi muvaffaqiyatsiz')
            signature = '|'.join(s['issues'])
            if signature and (signature != state.get('last_issue') or time.time()-state.get('last_alert',0)>86400):
                await bot.send_message(owner, report_text(s,'Diagnostika ogohlantirishi'), parse_mode=None)
                state.update(last_issue=signature,last_alert=time.time()); save(data)
            elif not signature and state.get('last_issue'):
                state['last_issue']=''; save(data)
            for kind,key in due_periods(state, datetime.now(timezone.utc)):
                await bot.send_message(owner, report_text(s,'Kunlik hisobot' if kind=='daily' else 'Haftalik hisobot'), parse_mode=None)
                state[kind]=key; save(data)
        except asyncio.CancelledError: raise
        except Exception:
            import logging
            logging.getLogger(__name__).warning('Owner diagnostic cycle failed')
        await asyncio.sleep(300)
