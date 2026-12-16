"""Account-scoped language preferences."""
import copy
LANGUAGES = ('uz', 'uz-Cyrl', 'ru', 'en')

def get(data, uid):
    value = data.get('premium', {}).get('players', {}).get(str(uid), {}).get('language')
    return value if value in LANGUAGES else None

def set_language(data, uid, value, save):
    if not isinstance(value, str) or value not in LANGUAGES:
        raise ValueError('Invalid language')
    if get(data, uid) == value:
        return value
    before = copy.deepcopy(data.get('premium'))
    data.setdefault('premium', {}).setdefault('players', {}).setdefault(str(uid), {})['language'] = value
    try:
        save(data)
    except Exception:
        if before is None: data.pop('premium', None)
        else: data['premium'] = before
        raise
    return value
