FRAME_KEYS = frozenset(('galaxy','royal','ice','fire','emerald','legend','lightning','aurora','eclipse'))
BANNER_KEYS = frozenset(('midnight','banner_galaxy','banner_royal','banner_ice','banner_fire','banner_emerald'))

def visible_cosmetics(extra):
    owned = extra.get('owned', [])
    legacy = extra.get('equipped', '')
    frame = extra.get('frame', legacy)
    banner = extra.get('banner', legacy)
    return {'frame': frame if frame in FRAME_KEYS and frame in owned else '', 'banner': banner if banner in BANNER_KEYS and banner in owned else ''}

def equip(extra, key, slot=None):
    if key and key not in extra.get('owned', []):
        return False
    if key:
        slot = 'frame' if key in FRAME_KEYS else 'banner' if key in BANNER_KEYS else None
    if slot not in ('frame','banner'):
        return False
    previous = visible_cosmetics(extra)
    for name, value in previous.items():
        extra.setdefault(name, value)
    extra[slot] = key
    extra['equipped'] = key
    return True
