"""Owner controls and privacy preferences, independent of Telegram transport."""
import time
import uuid
import upgrade

def apply(data, actor, owner, body):
    if actor != owner: raise PermissionError('Ruxsat yo‘q')
    r=upgrade.root(data); action=body.get('action')
    if action in ('maintenance','freeze'):
        if type(body.get('value')) is not bool: raise ValueError('Qiymat xato')
        r[action]=body['value']
    elif action == 'flag':
        flag = body.get('flag')
        if flag not in ('polls', 'daily_tasks') or type(body.get('value')) is not bool:
            raise ValueError('Sozlama xato')
        r.setdefault('flags', {})[flag] = body['value']
    elif action == 'event':
        start, end = body.get('start'), body.get('end')
        if type(start) is not int or type(end) is not int:
            raise ValueError('Vaqt xato')
        upgrade.create_event(data, body.get('title'), start, end, body.get('description',''), body.get('souvenir',False),body.get('diamonds',0), body.get("theme",""), body.get("music",""))
    elif action == 'poll_create':
        hours = body.get('hours')
        if type(hours) is not int: raise ValueError('Vaqt xato')
        upgrade.create_poll(data, body.get('title'), body.get('options'), hours)
    elif action in ('poll_close', 'event_close'):
        key = body.get('id')
        if not isinstance(key, str): raise ValueError('ID xato')
        entry = r.get('polls' if action == 'poll_close' else 'events', {}).get(key)
        field = 'ends' if action == 'poll_close' else 'end'
        if not entry or entry[field] <= time.time(): raise ValueError('Faol yozuv topilmadi')
        entry[field] = time.time()
    elif action=='announcement':
        msg=body.get('text')
        if not isinstance(msg,str) or not 1<=len(msg.strip())<=1000: raise ValueError('Matn xato')
        r.setdefault('announcements',[]).append({'id':uuid.uuid4().hex,'text':msg.strip(),'ts':time.time()})
        r['announcements']=r['announcements'][-50:]
    elif action=='reply':
        idx=body.get('index'); msg=body.get('text'); entries=data.get('feedback',[])
        if type(idx) is not int or not 0<=idx<len(entries) or not isinstance(msg,str) or not 1<=len(msg.strip())<=1000: raise ValueError('Javob xato')
        entries[idx]['reply']=msg.strip(); entries[idx]['replied_at']=time.time()
    else: raise ValueError('Noma’lum amal')
    r.setdefault('audit',[]).append({'action':action,'ts':time.time()}); r['audit']=r['audit'][-200:]

def inbox(data,uid):
    p=upgrade.player(data,uid)
    return {'announcements':upgrade.root(data).get('announcements',[]) if p.get('announcements',True) else [],'feedback':[{'text':e['text'],'reply':e.get('reply'),'ts':e['ts']} for e in data.get('feedback',[]) if str(e['uid'])==str(uid)],'private':p.get('private',False),'enabled':p.get('announcements',True)}


def poll_summary(data):
    return [dict(id=k, title=p['title'], options=p['options'], ends=p['ends'], counts=[sum(v == i for v in p['votes'].values()) for i in range(len(p['options']))]) for k,p in upgrade.root(data).get('polls', {}).items()]
