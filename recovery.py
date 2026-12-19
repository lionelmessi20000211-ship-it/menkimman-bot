"""Private atomic snapshots; no executable deserialization."""
import json, os, tempfile, time, math
from pathlib import Path

def clean(value):
    if isinstance(value, dict):
        return {k: clean(v) for k,v in value.items() if k not in ('timer_task','lobby_timer_task')}
    if isinstance(value,(list,tuple)): return [clean(v) for v in value]
    if value is None or isinstance(value,(str,int,float,bool)): return value
    raise TypeError(type(value).__name__)

def save(path, rooms, games, stats_digest=None):
    path=Path(path)
    payload={'version':1,'saved_at':time.time(),'rooms':clean(rooms),'games':clean(games),'stats_digest':stats_digest}
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.recovery-')
    try:
        with os.fdopen(fd,'w') as f:
            json.dump(payload,f,ensure_ascii=False,allow_nan=False); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
        directory = os.open(path.parent, os.O_RDONLY)
        try: os.fsync(directory)
        finally: os.close(directory)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def load(path):
    try: data=json.loads(Path(path).read_text())
    except FileNotFoundError: return {},{}
    if data['version']!=1: raise ValueError('Unsupported snapshot')
    rooms=data['rooms']; games={int(k):v for k,v in data['games'].items()}
    for item in list(rooms.values())+list(games.values()):
        for key in ('players','votes'):
            if key in item: item[key]={int(k):v for k,v in item[key].items()}
        for message in item.get('chat',[]):
            if 'reactions' in message: message['reactions']={str(k):v for k,v in message['reactions'].items()}
        item['timer_task']=None; item['lobby_timer_task']=None
    return rooms,games

def remaining(deadline, default):
    return max(0,min(default,(deadline or time.time()+default)-time.time()))

# Crash checkpoints are restored only if the durable statistics have not changed.
# Otherwise fail closed rather than replaying a potentially settled reward.
def stats_digest(path):
    import hashlib
    try:
        digest = hashlib.sha256()
        with Path(path).open('rb') as f:
            for chunk in iter(lambda: f.read(65536), b''):
                digest.update(chunk)
        return digest.hexdigest()
    except FileNotFoundError: return 'missing'

def checkpoint(path, stats_path, rooms, games):
    save(path, rooms, games, stats_digest(stats_path))

def load_checkpoint(path, stats_path):
    try: data=json.loads(Path(path).read_text())
    except FileNotFoundError: return {},{}
    if data.get('stats_digest') != stats_digest(stats_path):
        raise ValueError('Checkpoint statistics mismatch; unsafe to replay')
    return load(path)


def recover_latest(graceful, crash, stats_path):
    """Prefer newest valid snapshot; keep files until replacement is durable."""
    candidates = []
    for path in (graceful, crash):
        try:
            data = json.loads(Path(path).read_text())
            stamp = float(data['saved_at'])
            if not math.isfinite(stamp):
                raise ValueError('Invalid snapshot timestamp')
            candidates.append((stamp, path))
        except FileNotFoundError:
            continue
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise ValueError('Unreadable recovery snapshot; unsafe to select older state') from exc
    if not candidates:
        if any(Path(p).exists() for p in (graceful, crash)):
            raise ValueError('No readable recovery snapshot')
        return {}, {}
    # Never fall back to an older state after a newer checkpoint fails validation.
    _, path = max(candidates, key=lambda item: item[0])
    return load_checkpoint(path, stats_path)
