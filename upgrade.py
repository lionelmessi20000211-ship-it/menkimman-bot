"""Persistent optional features; no dependency on Telegram runtime."""
import datetime as dt
import time
import uuid

TASKS = {'games': (3,2), 'wins': (2,3)}
FLAGS = ('polls','daily_tasks','themes','notifications')

def day(ts=None):
    return dt.datetime.fromtimestamp(time.time() if ts is None else ts, dt.timezone.utc).date().isoformat()

def root(data):
    return data.setdefault('premium', {})

def player(data, uid):
    return root(data).setdefault('players', {}).setdefault(str(uid), {})

def participation(data, uid, won):
    p=player(data,uid)
    d=p.setdefault('daily',{})
    if d.get('date') != day():
        d.clear(); d.update(date=day(),games=0,wins=0,claimed=[])
    d['games']+=1; d['wins']+=int(won)
    for event in events(data):
        if event.get('souvenir') and not any(x.get('event_id')==event['id'] for x in p.get('souvenirs',[])):
            p.setdefault('souvenirs',[]).append({'event_id':event['id'],'name':event['title'],'date':day()})
        amount=event.get('diamonds',0)
        if amount and event['id'] not in p.get('event_rewards',[]):
            p.setdefault('event_rewards',[]).append(event['id'])
            key=str(uid)
            if root(data).get('reward_freeze'):
                data.setdefault('pending_rewards',{})['event:'+event['id']+':'+key]={'uid':key,'diamonds':amount}
            else:
                balances=data.setdefault('diamonds',{})
                balances[key]=balances.get(key,0)+amount
                totals=data.setdefault('diamond_totals',{})
                totals['issued']=totals.get('issued',0)+amount
    p['streak']=p.get('streak',0)+1 if won else 0
    p['best_streak']=max(p.get('best_streak',0),p['streak'])

def daily(data,uid):
    d=player(data,uid).get('daily',{})
    if d.get('date') != day(): d={}
    return [{'key':k,'target':v[0],'reward':v[1],'count':d.get(k,0),'claimed':k in d.get('claimed',[])} for k,v in TASKS.items()]

def claim(data,uid,key):
    if root(data).get('freeze') or not root(data).get('flags',{}).get('daily_tasks',True): raise ValueError('Mukofotlar vaqtincha yopilgan')
    t=next((t for t in daily(data,uid) if t['key']==key),None)
    if not t or t['claimed'] or t['count']<t['target']: raise ValueError('Vazifa tayyor emas')
    player(data,uid)['daily']['claimed'].append(key)
    balances=data['diamonds']; uid=str(uid); balances[uid]=balances.get(uid,0)+t['reward']
    totals=data.setdefault('diamond_totals',{}); totals['issued']=totals.get('issued',0)+t['reward']

def public_polls(data,uid):
    return [dict(id=k,title=p['title'],options=p['options'],ends=p['ends'],vote=p['votes'].get(str(uid)),counts=[list(p['votes'].values()).count(i) for i in range(len(p['options']))]) for k,p in root(data).get('polls',{}).items() if p['ends']>time.time()]

def vote(data,uid,key,choice):
    p=root(data).get('polls',{}).get(key)
    if not p or p['ends']<=time.time() or type(choice) is not int or not 0<=choice<len(p['options']): raise ValueError('Ovoz berish yopilgan yoki tanlov xato')
    if str(uid) in p['votes']: raise ValueError('Avval ovoz bergansiz')
    p['votes'][str(uid)]=choice

def create_poll(data,title,options,hours):
    if not isinstance(options,list) or not 2<=len(options)<=8 or not all(isinstance(x,str) and 0<len(x.strip())<=100 for x in options) or not isinstance(title,str) or not 0<len(title.strip())<=200 or not 1<=hours<=720: raise ValueError('So‘rovnoma ma’lumotlari xato')
    root(data).setdefault('polls',{})[uuid.uuid4().hex]={'title':title.strip(),'options':[x.strip() for x in options],'ends':time.time()+hours*3600,'votes':{}}

REFERRAL_MILESTONES=(5,10,25,50,100)

def referral_register(data,uid,inviter):
    uid,inviter=str(uid),str(inviter)
    if uid==inviter or inviter not in data.get('profiles',{}) or data.get('games_played',{}).get(uid,0): return False
    players = root(data).get('players', {})
    if inviter in players.get(uid, {}).get('blocked', []) or uid in players.get(inviter, {}).get('blocked', []): return False
    p=player(data,uid)
    if 'referrer' in p: return False
    p['referrer']=inviter
    return True

def referral_verify(data,uid):
    p=player(data,uid)
    if not p.get('referrer') or p.get('referral_verified') or data.get('games_played',{}).get(str(uid),0)<3: return
    p['referral_verified']=True
    owner=player(data,p['referrer'])
    owner['referral_count']=owner.get('referral_count',0)+1
    for n in REFERRAL_MILESTONES:
        if owner['referral_count']==n:
            owner.setdefault('souvenirs',[]).append({'name':f'Referal {n}', 'date':day()})

def create_event(data,title,start,end,description="",souvenir=False,diamonds=0,theme="",music=""):
    if theme not in ("", "Galaxy", "Royal", "Ice", "Fire", "Emerald", "Midnight") or music not in ("", "Telegram", "Arcade", "Galaxy", "Royal", "Mystery", "Minimal", "Cinematic", "Cyberpunk", "Piano", "Horror"): raise ValueError("Tadbir dizayni yoki musiqasi xato")
    if type(diamonds) is not int or not 0<=diamonds<=100: raise ValueError("Tadbir mukofoti xato")
    if not isinstance(description,str) or len(description)>500 or type(souvenir) is not bool: raise ValueError("Tadbir sozlamalari xato")
    if not isinstance(title,str) or not 1<=len(title.strip())<=100 or not time.time()-60<=start<end or end-start>366*86400: raise ValueError('Tadbir ma’lumotlari xato')
    root(data).setdefault('events',{})[uuid.uuid4().hex]={'title':title.strip(),'start':start,'end':end,'description':description.strip(),'souvenir':souvenir,'diamonds':diamonds,'theme':theme,'music':music}

def events(data,owner=False):
    now=time.time()
    return [dict(id=k,**v,active=v['start']<=now<v['end']) for k,v in root(data).get('events',{}).items() if owner or v['start']<=now<v['end']]


def event_appearance(data):
    active = sorted(events(data), key=lambda e: (e["start"], e["id"]), reverse=True)
    return {k: next((e[k] for e in active if e.get(k)), "") for k in ("theme", "music")}
