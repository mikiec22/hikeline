"""
Inject the upcoming NFL schedule into index.html for Game Day mode.

Usage:  python3 generator/schedule.py games.csv index.html
games.csv = nflverse-data release "schedules" (games.csv). Keeps every game from
yesterday through the end of the current season (including playoffs once they're set).
"""
import csv, json, re, sys, datetime as dt

CODE = {'LA': 'LAR', 'OAK': 'LV', 'SD': 'LAC', 'STL': 'LAR'}   # nflverse -> Hikeline team codes
START, END = '// ===== NFLSCHED (schedule.py)', '// ===== END NFLSCHED'

def main(games_csv, html):
    today = dt.date.today() - dt.timedelta(days=1)
    rows = []
    with open(games_csv, newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            d = r.get('gameday') or ''
            if not d or dt.date.fromisoformat(d) < today: continue
            a, h = CODE.get(r['away_team'], r['away_team']), CODE.get(r['home_team'], r['home_team'])
            if not a or not h or a == 'TBD' or h == 'TBD': continue
            rows.append([d, r.get('gametime') or '', a, h, r.get('game_type') or 'REG', r.get('week') or ''])
    rows.sort()
    block = f"{START}\nconst NFLSCHED={json.dumps(rows, separators=(',', ':'))};\n{END}"
    s = open(html, encoding='utf-8').read()
    if START in s:
        s = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda m: block, s, flags=re.S)
    else:
        anchor = '// ===== GENQ (hikeline_gen.py)'
        if anchor not in s: sys.exit('anchor not found in ' + html)
        s = s.replace(anchor, block + '\n' + anchor, 1)
    open(html, 'w', encoding='utf-8').write(s)
    print(f'schedule: {len(rows)} upcoming games injected')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
