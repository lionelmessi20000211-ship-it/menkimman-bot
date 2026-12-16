"""Persisted balance-delta accounting; no invented historical transactions."""
import uuid
from datetime import datetime, timezone, timedelta


def balances(data):
    return {str(k): int(v) for k,v in data.get('diamonds', {}).items()}


def capture(data, previous, reason='unclassified', now=None):
    now = now or datetime.now(timezone.utc)
    day = now.astimezone(timezone(timedelta(hours=5))).date().isoformat()
    ledger = data.setdefault('economy_ledger', {'since': now.isoformat(), 'days': {}})
    current = balances(data)
    for uid in current.keys() | previous.keys():
        delta = current.get(uid,0)-previous.get(uid,0)
        if not delta: continue
        row = ledger['days'].setdefault(day, {}).setdefault(reason, {'issued':0,'spent':0,'changes':0,'large_changes':0})
        row['issued' if delta>0 else 'spent'] += abs(delta)
        row['changes'] += 1
        row['large_changes'] += int(abs(delta)>=1000)
        ledger.setdefault('transactions', []).append({'id':uuid.uuid4().hex,'uid':uid,'before':previous.get(uid,0),'after':current.get(uid,0),'delta':delta,'reason':reason,'at':now.isoformat(),'flagged':abs(delta)>=1000})
    if 'transactions' in ledger:
        ledger['transactions'] = ledger['transactions'][-10000:]
    return current


def report(data, now=None):
    now = now or datetime.now(timezone.utc)
    today = now.astimezone(timezone(timedelta(hours=5))).date()
    ledger = data.get('economy_ledger', {})
    result = {'since':ledger.get('since'), 'balance':sum(balances(data).values()), 'periods':{}}
    for name, start in [('daily',today),('weekly',today-timedelta(days=today.weekday())),('monthly',today.replace(day=1))]:
        total = dict(issued=0,spent=0,changes=0,large_changes=0); reasons={}
        for day, rows in ledger.get('days',{}).items():
            if not start.isoformat() <= day <= today.isoformat(): continue
            for reason,row in rows.items():
                target=reasons.setdefault(reason,dict.fromkeys(total,0))
                for key in total:
                    total[key]+=row.get(key,0); target[key]+=row.get(key,0)
        result['periods'][name]={**total,'reasons':reasons}
    return result


def transactions(data, flagged=False, limit=100):
    rows=data.get('economy_ledger',{}).get('transactions',[])
    return [dict(row) for row in reversed(rows) if not flagged or row['flagged']][:max(1,min(200,limit))]


def commit(data, uid, delta, reason, mutate, save):
    """Apply entitlement and balance in one synchronous durable save."""
    import copy
    before = copy.deepcopy(data)
    uid = str(uid)
    try:
        balances_map = data.setdefault('diamonds', {})
        old = balances_map.get(uid, 0)
        if old + delta < 0:
            raise ValueError('Insufficient diamonds')
        mutate()
        balances_map[uid] = old + delta
        totals = data.setdefault('diamond_totals', {})
        key = 'issued' if delta > 0 else 'spent'
        totals[key] = totals.get(key, 0) + abs(delta)
        save(data, reason)
    except Exception:
        data.clear()
        data.update(before)
        raise
