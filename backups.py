"""Private, validated, rotating statistics snapshots."""
import json
import os
import tempfile
import time
from pathlib import Path


def validate(raw):
    data = json.loads(raw)
    if not isinstance(data, dict) or not isinstance(data.get('users'), list):
        raise ValueError('Invalid statistics schema')
    for key in ('diamonds', 'wins', 'trophies', 'inventory'):
        if not isinstance(data.get(key), dict):
            raise ValueError('Invalid field: '+key)
    return data


def create(source, directory, now=None, force=False, keep=30):
    source, directory = Path(source), Path(directory)
    now = time.time() if now is None else now
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(directory, 0o700)
    existing = sorted(directory.glob('stats-*.json'))
    if existing and not force and now-existing[-1].stat().st_mtime < 3600:
        return None
    raw = source.read_bytes()
    validate(raw)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix='.pending-')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(raw); f.flush(); os.fsync(f.fileno())
        target = directory / ('stats-%020d.json' % int(now*1000000))
        os.replace(tmp, target)
        os.utime(target, (now, now))
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    for old in sorted(directory.glob('stats-*.json'))[:-max(1,keep)]:
        old.unlink()
    return target.name


def inventory(directory):
    result=[]
    for path in sorted(Path(directory).glob('stats-*.json'), reverse=True):
        try: validate(path.read_bytes()); valid=True
        except (OSError, ValueError): valid=False
        result.append({'name':path.name,'valid':valid,'bytes':path.stat().st_size})
    return result


async def monitor(source, directory):
    import asyncio, logging
    while True:
        try:
            if Path(source).exists(): await asyncio.to_thread(create, source, directory)
        except Exception:
            logging.getLogger(__name__).exception('Statistics backup failed')
        await asyncio.sleep(300)
