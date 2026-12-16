"""Durable per-match player settlement, with rollback on failed save."""
import copy

def settle(data, match_id, uid, won, trophies, diamonds, mutate, save):
    key = str(match_id) + ':' + str(uid)
    previous = data.get('reward_receipts', {}).get(key)
    if previous is not None:
        return dict(previous)
    before = copy.deepcopy(data)
    try:
        uid = str(uid)
        inv = data.setdefault('inventory', {}).setdefault(uid, {})
        mult = 2 if won and inv.get('double', 0) > 0 else 1
        if mult == 2: inv['double'] -= 1
        t, d = trophies * mult, diamonds * mult
        held = d if data.get('premium', {}).get('reward_freeze') and d > 0 else 0
        for field, delta in [('trophies', t), ('diamonds', d-held)]:
            balances = data.setdefault(field, {})
            balances[uid] = max(0, balances.get(uid, 0) + delta)
        totals = data.setdefault('diamond_totals', {})
        totals['issued'] = totals.get('issued', 0) + d-held
        if held:
            data.setdefault('pending_rewards', {})[key] = {'uid': uid, 'diamonds': held}
        mutate()
        receipt = {'trophies': t, 'diamonds': d-held, 'held_diamonds': held, 'mult': mult, 'won': won}
        data.setdefault('reward_receipts', {})[key] = receipt
        save(data, 'game_reward')
        return dict(receipt)
    except Exception:
        data.clear(); data.update(before)
        raise


def pending_summary(data):
    entries = data.get('pending_rewards', {})
    return {'count': len(entries), 'diamonds': sum(x['diamonds'] for x in entries.values())}


def control(data, actor, owner, action, value, save):
    if actor != owner:
        raise PermissionError('Owner only')
    before = copy.deepcopy(data)
    try:
        premium = data.setdefault('premium', {})
        if action == 'reward_freeze' and type(value) is bool:
            premium['reward_freeze'] = value
        elif action == 'release_rewards':
            if premium.get('reward_freeze'):
                raise ValueError('Avval mukofotlarni oching')
            for entry in data.get('pending_rewards', {}).values():
                uid, amount = entry['uid'], entry['diamonds']
                balances = data.setdefault('diamonds', {})
                balances[uid] = balances.get(uid, 0) + amount
                totals = data.setdefault('diamond_totals', {})
                totals['issued'] = totals.get('issued', 0) + amount
            data['pending_rewards'] = {}
        else:
            raise ValueError('Noma’lum amal')
        import time
        audit = premium.setdefault('audit', [])
        audit.append({'action': action, 'ts': time.time(), 'actor': actor})
        del audit[:-200]
        save(data, action)
    except Exception:
        data.clear(); data.update(before)
        raise
