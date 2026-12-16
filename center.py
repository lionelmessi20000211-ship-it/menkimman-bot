"""Persistent notification, privacy and owner feedback services."""
import time
import uuid
import upgrade

KINDS = ('announcement', 'feedback')

def notify(data, uid, kind, message):
    p = upgrade.player(data, uid)
    if not p.get('notification_settings', {}).get(kind, True):
        return
    items = p.setdefault('notifications', [])
    items.append(dict(id=uuid.uuid4().hex, kind=kind, text=message, ts=time.time(), read=False))
    del items[:-100]

def settings(data, uid, body):
    p = upgrade.player(data, uid)
    action = body.get('action')
    if action == 'notification':
        kind = body.get('kind')
        if kind not in KINDS or type(body.get('value')) is not bool: raise ValueError('Invalid setting')
        p.setdefault('notification_settings', {})[kind] = body['value']
    elif action == 'read':
        for item in p.get('notifications', []):
            if item['id'] == body.get('id'): item['read'] = True
    elif action in ('block', 'unblock'):
        target = body.get('target')
        if not isinstance(target, str) or target == str(uid) or target not in data.get('profiles', {}): raise ValueError('Invalid player')
        blocked = p.setdefault('blocked', [])
        if action == 'block' and target not in blocked:
            if len(blocked) >= 200: raise ValueError('Block list full')
            blocked.append(target)
        elif action == 'unblock' and target in blocked: blocked.remove(target)
    elif action == 'privacy':
        if type(body.get('value')) is not bool: raise ValueError('Invalid setting')
        p['private'] = body['value']
    else: raise ValueError('Unknown action')

def public_profile(data, viewer, target):
    target = str(target)
    if target not in data.get('profiles', {}): return None
    if str(viewer) != target:
        players = upgrade.root(data).get('players', {})
        t = players.get(target, {})
        v = players.get(str(viewer), {})
        if t.get('private') or str(viewer) in t.get('blocked', []) or target in v.get('blocked', []): return None
    return dict(passport='MK-'+target, wins=data.get('wins',{}).get(target,0), trophies=data.get('trophies',{}).get(target,0))

def owner_action(data, actor, owner, body):
    if actor != owner: raise PermissionError('Owner only')
    action = body.get('action')
    message = body.get('text')
    if not isinstance(message,str) or not 1 <= len(message.strip()) <= 1000: raise ValueError('Invalid message')
    message = message.strip()
    if action == 'reply':
        idx = body.get('index')
        entries = data.get('feedback', [])
        if type(idx) is not int or not 0 <= idx < len(entries): raise ValueError('Invalid report')
        entry = entries[idx]
        entry.setdefault('replies', []).append(dict(text=message, ts=time.time()))
        notify(data, entry['uid'], 'feedback', message)
    elif action == 'announce':
        for uid in data.get('profiles', {}): notify(data, uid, 'announcement', message)
    else: raise ValueError('Unknown action')

def view(data, uid):
    p = upgrade.player(data,uid)
    return dict(notifications=p.get('notifications',[]), settings={k:p.get('notification_settings',{}).get(k,True) for k in KINDS}, private=p.get('private',False), blocked=p.get('blocked',[]))
