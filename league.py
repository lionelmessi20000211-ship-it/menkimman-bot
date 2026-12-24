"""Competition periods use local dates in Tashkent (UTC+5)."""
from datetime import datetime, date, timedelta, timezone
import economy
import upgrade

def today():
    return datetime.now(timezone(timedelta(hours=5))).date()

def periods(day):
    return ((day-timedelta(days=day.weekday())).isoformat(), day.strftime('%Y-%m'))

def profile(data, uid):
    return upgrade.player(data, uid).setdefault('league', {})

def visit(data, uid, save):
    d = today()
    p = profile(data, uid)
    if p.get('visit') == d.isoformat():
        return
    consecutive = p.get('visit') == (d-timedelta(days=1)).isoformat()
    streak = p.get('days', 0)+1 if consecutive else 1

    def check_in():
        close_week(data, periods(d)[0])
        p.update(visit=d.isoformat(), days=streak, loyal=streak>=7 or p.get("loyal",False))
    economy.commit(data, uid, 0, 'visit', check_in, save)

def close_week(data, week):
    root = upgrade.root(data)
    last = root.get("tournament_week")
    if last == week:
        return
    if last:
        entries = [v.get("league",{}) for v in root.get("players",{}).values()]
        contestants = [p for p in entries if p.get("week",{}).get("id")==last]
        high = max((p["week"]["wins"] for p in contestants),default=0)
        for p in contestants:
            if high and p["week"]["wins"]==high:
                p["titles"] = p.get("titles",0)+1
    root["tournament_week"]=week


def played(data, uid, won):
    p = profile(data, uid)
    ids = periods(today())
    close_week(data, ids[0])
    for tag, period in zip(('week','season'), ids):
        if p.get(tag, {}).get('id') != period:
            p[tag] = dict(id=period, games=0, wins=0, claimed=[])
        row = p[tag]
        row['games'] += 1
        row['wins'] += int(won)
    p['wins'] = p.get('wins',0)+int(won)
    if upgrade.player(data,uid).get("streak",0)>=3: p["hat"] = True
    owned = data.setdefault('extras',{}).setdefault(str(uid),{}).setdefault('owned',[])
    for n, frame in [(3,'aurora'), (10,'eclipse')]:
        if p['wins'] >= n and frame not in owned:
            owned.append(frame)

def board(data, tag, period, uid):
    rows = []
    for key, info in upgrade.root(data).get('players',{}).items():
        rec = info.get('league',{}).get(tag,{})
        if rec.get('id') == period and rec.get('wins'):
            rows.append((key,rec['wins']))
    rows.sort(key=lambda t: -t[1])
    out = []
    for i,(key, wins) in enumerate(rows):
        if i == 0 or rows[i-1][1] != wins:
            rank = i+1
        if i < 10 or key == str(uid):
            name = data.get('profiles',{}).get(key,{}).get('name') or 'O‘yinchi'
            if upgrade.player(data,key).get('private'):
                name = 'Maxfiy o‘yinchi'
            out.append(dict(name=name, rank=rank, wins=wins, me=key==str(uid)))
    return out

def panel(data,uid):
    p = profile(data,uid)
    d = today()
    week,season = periods(d)
    w = p.get('week',{})
    if w.get('id') != week:
        w = {}
    tasks = []
    for key,target,bonus in [('games',10,5),('wins',5,6)]:
        tasks.append(dict(key=key,target=target,reward=bonus,count=w.get(key,0),claimed=key in w.get('claimed',[])))
    bday = p.get('birthday')
    matches = bday == d.strftime('%m-%d') or (bday=='02-29' and d.month==2 and d.day==28 and (d+timedelta(days=1)).month==3)
    medals = [label for ok,label in [(p.get('wins',0)>0,'🥇 Ilk g‘alaba'),(p.get('days',0)>=7 or p.get('loyal'),'🎖 Sodiq o‘yinchi'),(p.get('wins',0)>=10,'🏅 Usta'),(p.get('hat'),'🔥 Ketma-ket 3 g‘alaba')] if ok]
    if p.get('titles'):
        medals.append('🏆 Hafta chempioni × '+str(p['titles']))
    enabled=upgrade.root(data).get('flags',{}).get('daily_tasks',True)
    return dict(week=week, season=season, tasks=tasks if enabled else [], daily=upgrade.daily(data,uid) if enabled else [],
                tournament=board(data,'week',week,uid), ranking=board(data,'season',season,uid),
                days=p.get('days',0), gift=min(7,p.get('days',0)), claimed=p.get('claimed')==d.isoformat(),
                birthday=bday, eligible=matches and p.get('year')!=d.year, medals=medals,
                wins=p.get('wins',0), frame=data.get('extras',{}).get(str(uid),{}).get('frame',''))

def claim(data,uid,key,value,save):
    p = profile(data,uid)
    d = today()
    state = panel(data,uid)
    config = upgrade.root(data)
    if config.get('freeze') or config.get('reward_freeze'):
        raise ValueError('Mukofotlar vaqtincha yopilgan')
    if key == 'birthday' and not state['birthday']:
        try:
            dt = date.fromisoformat('2000-'+str(value))
        except ValueError:
            raise ValueError('Oy va kunni tekshiring')
        mutate = lambda: p.update(birthday=dt.strftime('%m-%d'))
        amount = 0
    elif key == 'gift' and state['eligible']:
        mutate = lambda: p.update(year=d.year)
        amount = 10
    elif key == 'visit' and not state['claimed'] and p.get('visit') == d.isoformat():
        mutate = lambda: p.update(claimed=d.isoformat())
        amount = state['gift']
    else:
        task = next((t for t in state['tasks'] if t['key']==key),None)
        if not task or task['claimed'] or task['count'] < task['target'] or not config.get('flags',{}).get('daily_tasks',True):
            raise ValueError('Mukofot hozir mavjud emas')
        amount = task['reward']
        mutate = lambda: p['week']['claimed'].append(key)
    economy.commit(data,uid,amount,'league_'+key,mutate,save)
