"""Private player report and collection, using recorded data only."""
from collections import defaultdict
from datetime import datetime, timezone

def report(data, uid, year):
    uid = str(uid)
    if type(year) is not int or not 2000 <= year <= 2100:
        raise ValueError('Invalid year')
    extra = data.get('extras', {}).get(uid, {})
    player = data.get('premium', {}).get('players', {}).get(uid, {})
    wins = data.get('wins', {}).get(uid, 0)
    games = data.get('games_played', {}).get(uid, 0)
    months = data.get('progress_events', {}).get(uid, {})
    rows = []
    for m in range(1,13):
        key = f'{year}-{m:02d}'
        row = months.get(key)
        rows.append({'month':key,'games':row['games'] if row else None,'wins':row['wins'] if row else None})
    recorded = [r for r in rows if r['games'] is not None]
    g = sum(r['games'] for r in recorded); w = sum(r['wins'] for r in recorded)
    history = sorted(extra.get('history', []), key=lambda h:h['ts'])
    trophies = []
    for target in (1,10,25,50,100,250,500,1000):
        trophies.append({'name':f'{target} g‘alaba','target':target,'unlocked':wins>=target,'date':None})
    trophies.append({'name':'5 ketma-ket g‘alaba','target':5,'unlocked':player.get('best_streak',0)>=5,'date':None})
    return {'games':games,'wins':wins,'losses':max(0,games-wins),'win_rate':round(100*wins/games,1) if games else None,'year':year,'months':rows,'recorded_games':g,'recorded_wins':w,'recorded_win_rate':round(100*w/g,1) if g else None,'best_streak':player.get('best_streak'),'trophies':trophies,'souvenirs':player.get('souvenirs',[]),'owned':extra.get('owned',[]),'history_count':len(history)}
