"""Non-destructive owner-managed role overrides."""
import hashlib

def role_id(mode, role):
    return hashlib.sha256((mode+'\0'+role[0]).encode()).hexdigest()[:24]

def catalog(pools, data, mode):
    if mode not in pools: raise ValueError('Unknown mode')
    overrides=data.get('role_overrides',{}).get(mode,{})
    result={role_id(mode,r):dict(id=role_id(mode,r),name=r[0],description=r[1],category=r[2],enabled=True) for r in pools[mode][1]}
    for key, row in overrides.items(): result[key]=dict(row,id=key)
    return list(result.values())

def apply(pools,data,uid,owner,body):
    if uid!=owner: raise PermissionError()
    mode=body.get('mode'); rows=catalog(pools,data,mode)
    key=body.get('id'); old=next((r for r in rows if r['id']==key),None)
    if key and not old: raise ValueError('Unknown role')
    name=body.get('name',old['name'] if old else '')
    desc=body.get('description',old['description'] if old else '')
    category=body.get('category',old['category'] if old else 'general')
    enabled=body.get('enabled',old['enabled'] if old else True)
    if not isinstance(name,str) or not 1<=len(name.strip())<=120 or not isinstance(desc,str) or not 1<=len(desc.strip())<=2000 or category not in ('general','sport') or type(enabled) is not bool: raise ValueError('Invalid role')
    name=name.strip(); key=key or role_id(mode,(name,))
    if any(r['name'].casefold()==name.casefold() and r['id']!=key for r in rows): raise ValueError('Duplicate name')
    if not enabled and sum(r['enabled'] for r in rows if r['id']!=key)<2: raise ValueError('At least two roles required')
    data.setdefault('role_overrides',{}).setdefault(mode,{})[key]=dict(name=name,description=desc.strip(),category=category,enabled=enabled)

def effective(pools,data,mode):
    return [(r['name'],r['description'],r['category']) for r in catalog(pools,data,mode) if r['enabled']]
