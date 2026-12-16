#!/usr/bin/env python3
"""
Hikeline question generator
===========================

Builds thousands of trivia questions by combining facts about players
(team x position, team x decade, team x college, played for both teams, ...),
keeps only questions with a sensible number of answers, gives every answer a
rarity tier, and writes them into the game.

Two data sources are supported:

  1. nflverse (recommended, full history). Download these CSV files from the
     nflverse-data releases on GitHub and put them in one folder:
        - draft_picks.csv                   (release "draft_picks")
        - roster_YYYY.csv for every season  (release "rosters"), or one combined rosters.csv
     Then run:
        python3 hikeline_gen.py --nflverse path/to/folder --html ../index.html

  2. The lists already collected for Hikeline (../data/*.txt). Works today,
     smaller result:
        python3 hikeline_gen.py --local ../data --html ../index.html

Options:
  --min N / --max N   keep questions with N..M answers (default 5..400)
  --out file.json     also write the questions as JSON
  --dry               print counts and samples, do not touch the HTML

Output format injected into index.html (between GENQ markers):
  const GENQ={p:[player names], q:[[id, title, "idx,idx,...", "rarities"], ...]}
Indices are base-36; rarities are one digit (1-5) per answer, same order.
"""
import argparse, csv, glob, json, os, re, sys, unicodedata
from collections import defaultdict

# ---------------------------------------------------------------- franchises
FR = {
 'ARI':'Cardinals','ATL':'Falcons','BAL':'Ravens','BUF':'Bills','CAR':'Panthers','CHI':'Bears',
 'CIN':'Bengals','CLE':'Browns','DAL':'Cowboys','DEN':'Broncos','DET':'Lions','GB':'Packers',
 'HOU':'Texans','IND':'Colts','JAX':'Jaguars','KC':'Chiefs','LV':'Raiders','LAC':'Chargers',
 'LAR':'Rams','MIA':'Dolphins','MIN':'Vikings','NE':'Patriots','NO':'Saints','NYG':'Giants',
 'NYJ':'Jets','PHI':'Eagles','PIT':'Steelers','SEA':'Seahawks','SF':'49ers','TB':'Buccaneers',
 'TEN':'Titans','WAS':'Commanders',
}

def franchise(abbr, season=None):
    """Map a team code (nflverse roster codes or PFR draft codes, any era) to a current franchise.
    Season decides shared codes (e.g. STL = Cardinals 1960-87, Rams 1995-2015). Defunct teams -> None."""
    a = (abbr or '').strip().upper()
    try: y = int(season)
    except (TypeError, ValueError): y = None
    Y = y if y is not None else 2000
    simple = {'ATL':'ATL','CAR':'CAR','JAX':'JAX','TB':'TB','TAM':'TB','SEA':'SEA','NO':'NO','NOR':'NO',
              'NE':'NE','NWE':'NE','NYJ':'NYJ','NYT':'NYJ','DEN':'DEN','ARI':'ARI','ARZ':'ARI','PHO':'ARI',
              'CHC':'ARI','CRD':'ARI','GB':'GB','GNB':'GB','CHI':'CHI','CHB':'CHI','DEC':'CHI','CHS':'CHI','SF':'SF','SFO':'SF',
              'IND':'IND','CLT':'IND','TEN':'TEN','OTI':'TEN','HTX':'HOU','HST':'HOU','LAC':'LAC','SD':'LAC','SDG':'LAC',
              'OAK':'LV','RAI':'LV','LV':'LV','LVR':'LV','RAM':'LAR','LAR':'LAR','SL':'LAR','BLT':'BAL','RAV':'BAL',
              'CLV':'CLE','TEX':'KC','KAN':'KC','PHI':'PHI','PIT':'PIT','NYG':'NYG','POR':'DET'}
    if a in simple: return simple[a]
    if a == 'DET': return 'DET' if Y >= 1930 else None
    if a == 'NY': return 'NYG' if Y >= 1925 else None
    if a == 'WAS': return 'WAS' if Y >= 1937 else None
    if a == 'BOS': return 'NE' if Y >= 1960 else 'WAS' if 1932 <= Y <= 1936 else None
    if a == 'CLE': return 'CLE' if Y >= 1946 else 'LAR' if 1937 <= Y <= 1945 else None
    if a == 'LA': return 'LAR' if Y >= 1946 else None
    if a == 'STL': return 'ARI' if 1960 <= Y <= 1987 else 'LAR' if 1995 <= Y <= 2015 else None
    if a == 'BAL': return 'IND' if 1953 <= Y <= 1983 else 'BAL' if Y >= 1996 else None
    if a == 'HOU': return 'TEN' if 1960 <= Y <= 1996 else 'HOU' if Y >= 2002 else None
    if a == 'KC': return 'KC' if Y >= 1963 else None
    if a == 'MIA': return 'MIA' if Y >= 1966 else None
    if a == 'MIN': return 'MIN' if Y >= 1961 else None
    if a == 'BUF': return 'BUF' if Y >= 1960 else None
    if a == 'DAL': return 'DAL' if Y >= 1960 else None
    if a == 'CIN': return 'CIN' if Y >= 1968 else None
    return None

POS = {'QB':'QB','RB':'RB','HB':'RB','FB':'RB','TB':'RB','WB':'RB','BB':'RB','WR':'WR','TE':'TE',
       'T':'OL','OT':'OL','G':'OL','OG':'OL','C':'OL','OL':'OL','LS':None,
       'DE':'DL','DT':'DL','NT':'DL','DL':'DL','EDGE':'DL',
       'LB':'LB','OLB':'LB','ILB':'LB','MLB':'LB',
       'CB':'DB','S':'DB','SS':'DB','FS':'DB','DB':'DB','SAF':'DB',
       'K':'K','PK':'K','P':'P'}
POS_NAME = {'QB':'QB','RB':'running back','WR':'wide receiver','TE':'tight end','OL':'offensive lineman',
            'DL':'defensive lineman','LB':'linebacker','DB':'defensive back','K':'kicker','P':'punter'}

def norm(s):
    s = unicodedata.normalize('NFD', s or '')
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()
    s = re.sub(r"[.'’`\-]", '', s)
    s = re.sub(r'\b(jr|sr|ii|iii|iv)\b', '', s)
    s = re.sub(r'[^a-z ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()

def clean(name):
    name = unicodedata.normalize('NFC', (name or '').strip())
    return re.sub(r'\s+', ' ', name).replace(', Jr.', ' Jr.')

# ---------------------------------------------------------------- player table
class Players:
    def __init__(self):
        self.p = {}          # pid -> record
        self.by_name = {}    # normalized name -> pid (local data only)

    def get(self, pid, name):
        if pid not in self.p:
            self.p[pid] = {'name': clean(name), 'pos': set(), 'teams': defaultdict(set), 'drafted': None,
                           'college': None, 'probowls': 0, 'allpro': 0, 'av': 0.0, 'hof': False, 'jersey': defaultdict(set),
                           'tags': set()}
        return self.p[pid]

    def by(self, name):
        k = norm(name)
        if k not in self.by_name:
            self.by_name[k] = 'L' + str(len(self.by_name))
        return self.get(self.by_name[k], name)

def col(row, *names):
    for n in names:
        if n in row and row[n] not in (None, '', 'NA'):
            return row[n]
    return None

# ---------------------------------------------------------------- nflverse loader
def load_nflverse(folder):
    P = Players()
    files = sorted(glob.glob(os.path.join(folder, 'roster_*.csv'))) + sorted(glob.glob(os.path.join(folder, 'rosters*.csv')))
    nrows = 0
    for f in files:
        with open(f, newline='', encoding='utf-8') as fh:
            for row in csv.DictReader(fh):
                name = col(row, 'full_name', 'player_name', 'display_name', 'name')
                if not name: continue
                season = col(row, 'season')
                fr = franchise(col(row, 'team', 'team_abbr', 'recent_team'), season)
                if not fr: continue
                pid = col(row, 'gsis_id', 'pfr_id', 'espn_id', 'player_id') or ('N:' + norm(name) + ':' + (col(row, 'birth_date') or ''))
                rec = P.get(pid, name)
                if season and str(season).isdigit(): rec['teams'][fr].add(int(season))
                else: rec['teams'][fr]
                pos = POS.get((col(row, 'position', 'depth_chart_position') or '').upper())
                if pos: rec['pos'].add(pos)
                c = col(row, 'college', 'college_name')
                if c: rec['college'] = c.strip()
                j = col(row, 'jersey_number')
                if j and season:
                    try: rec['jersey'][fr].add(int(float(j)))
                    except ValueError: pass
                nrows += 1
    dfile = os.path.join(folder, 'draft_picks.csv')
    if os.path.exists(dfile):
        idx = {}
        for pid, r in P.p.items(): idx.setdefault(norm(r['name']), []).append(pid)
        with open(dfile, newline='', encoding='utf-8') as fh:
            for row in csv.DictReader(fh):
                name = col(row, 'pfr_player_name', 'player_name', 'full_name')
                if not name: continue
                pid = col(row, 'gsis_id')
                if not pid or pid not in P.p:
                    cand = idx.get(norm(name), [])
                    pid = cand[0] if len(cand) == 1 else ('D:' + norm(name) + ':' + str(col(row, 'season')))
                rec = P.get(pid, name)
                yr, rd = col(row, 'season'), col(row, 'round')
                fr = franchise(col(row, 'team'), yr)
                if yr and rd and fr: rec['drafted'] = (int(yr), int(rd), fr)
                if col(row, 'pfr_player_id'): rec['pfr'] = col(row, 'pfr_player_id')
                if yr and rd and col(row, 'pick'):
                    rec['pick'] = (int(yr), int(rd), int(col(row, 'pick')), POS.get((col(row, 'position') or '').upper()), (col(row, 'college') or '').strip())
                pos = POS.get((col(row, 'position') or '').upper())
                if pos: rec['pos'].add(pos)
                if col(row, 'college') and not rec['college']: rec['college'] = col(row, 'college').strip()
                for k, key in (('probowls', 'probowls'), ('allpro', 'allpro'), ('av', 'car_av'), ('av', 'w_av')):
                    v = col(row, key)
                    try:
                        if v: rec[k] = max(rec[k], float(v))
                    except ValueError: pass
                if (col(row, 'hof') or '').upper() in ('TRUE', '1'): rec['hof'] = True
    print(f'nflverse: {nrows} roster rows, {len(P.p)} players', file=sys.stderr)
    return P

# ---------------------------------------------------------------- local loader (Hikeline data/*.txt)
def year_list(txt):
    txt = txt.strip(); out = []
    if re.fullmatch(r'\d{1,2}', txt): return out
    for part in re.split(r',\s*', txt):
        m = re.fullmatch(r'(\d{4})\s*[–-]\s*(\d{2,4})?', part.strip())
        if m:
            a = int(m.group(1)); b = m.group(2)
            b = 2026 if not b else int(b) if len(b) == 4 else (a // 100) * 100 + int(b)
            if b < a: b += 100
            out += list(range(a, b + 1))
        elif re.fullmatch(r'\d{4}', part.strip()): out.append(int(part))
    return out

def load_local(folder):
    P = Players()
    for f in glob.glob(os.path.join(folder, 'qb_*.txt')):
        t = os.path.basename(f)[3:-4]
        for line in open(f, encoding='utf-8'):
            if '|' not in line: continue
            n, y = line.rstrip('\n').split('|', 1)
            r = P.by(n); r['pos'].add('QB')
            yrs = year_list(y); r['teams'][t].update(yrs); r.setdefault('qbyrs', defaultdict(set))[t].update(yrs or [0])
            r['av'] += max(len(yrs), int(y) if y.strip().isdigit() else 1) * 2
    for f in glob.glob(os.path.join(folder, 'r1_*.txt')):
        t = os.path.basename(f)[3:-4]
        for line in open(f, encoding='utf-8'):
            p = line.rstrip('\n').split('|')
            if len(p) < 2 or not p[0].isdigit(): continue
            r = P.by(p[1]); r['drafted'] = (int(p[0]), 1, t); r['av'] += 6 + (8 if int(p[0]) >= 2015 else 0)
    for f in glob.glob(os.path.join(folder, 'ro_*.txt')):
        t = os.path.basename(f)[3:-4]
        for n in open(f, encoding='utf-8').read().split(','):
            if n.strip():
                r = P.by(n); r['teams'][t].add(2026); r['tags'].add('current')
    for f in glob.glob(os.path.join(folder, 'pb_*.txt')):
        t = os.path.basename(f)[3:-4]
        for n in open(f, encoding='utf-8').read().split(','):
            if n.strip():
                r = P.by(n); r['teams'][t]; r['probowls'] += 1; r['av'] += 15
    hp = os.path.join(folder, 'hof_all.txt')
    if os.path.exists(hp):
        for item in open(hp, encoding='utf-8').read().strip().split(';'):
            n, pos = item.split('|'); r = P.by(n); r['hof'] = True; r['av'] += 40
            pp = POS.get(pos.split('/')[0]); pp and r['pos'].add(pp)
    for yr in ('2024', '2025'):
        fp = os.path.join(folder, f'allpro_{yr}.txt')
        if os.path.exists(fp):
            for line in open(fp, encoding='utf-8'):
                if line.strip(): r = P.by(line.split('|')[0]); r['allpro'] += 1; r['av'] += 20
    posmap = {'passyds':'QB','passtd':'QB','rushyds':'RB','rushtd':'RB','sacks':'DL','ints':'DB'}
    for f in glob.glob(os.path.join(folder, 'st_*.txt')):
        key = os.path.basename(f)[3:-4]
        for item in open(f, encoding='utf-8').read().strip().split(';'):
            n = item.split('|')[0]; r = P.by(n); r['av'] += 25
            if key in posmap and not r['pos']: r['pos'].add(posmap[key])
    print(f'local: {len(P.p)} players', file=sys.stderr)
    return P

# ---------------------------------------------------------------- fame and rarity
def fame(r):
    seasons = sum(len(v) for v in r['teams'].values())
    f = r['av'] + seasons * 1.5 + r['probowls'] * 8 + r['allpro'] * 12 + (60 if r['hof'] else 0)
    if r['drafted'] and r['drafted'][1] == 1: f += 10
    if 'current' in r['tags']: f += 4
    return f

def scope_of(qid):
    """Which team (and decade) a question is about, so rarity reflects fame *with that team*."""
    p = qid.split('_')
    if p[0] in ('tp', 'tc', 'tj'): return [(p[1], None)]
    if p[0] in ('tpd',): return [(p[1], int(p[3]))]
    if p[0] in ('td',): return [(p[1], int(p[2]))]
    if p[0] in ('pair', 'de'): return [(p[1], None), (p[2], None)]
    if p[0] in ('ts', 'gt', 'span'): return [(p[1], None)]
    return []

def tiers(pids, P, scope=()):
    """Most recognisable answers are Common (1); the least known are Legendary (5).
    Recognition = career fame + seasons spent with the team (and era) the question is about."""
    def score(i):
        r = P.p[i]; s = fame(r)
        for t, d in scope:
            s += 9 * sum(1 for y in r['teams'].get(t, ()) if d is None or y // 10 * 10 == d)
        return s
    ranked = sorted(pids, key=lambda i: -score(i))
    N = len(ranked); out = {}
    for i, pid in enumerate(ranked):
        q = i / max(N, 1)
        out[pid] = 1 if q < .12 else 2 if q < .32 else 3 if q < .58 else 4 if q < .82 else 5
    return out

# ---------------------------------------------------------------- question templates
TOP_COLLEGES = 60
COLLEGE_SINCE = 2010   # college data in nflverse rosters is complete from about 2010
NOTABLE = 45   # fame score that counts as a 'notable' player
DECADES = [(1950, '1950s'), (1960, '1960s'), (1970, '1970s'), (1980, '1980s'), (1990, '1990s'), (2000, '2000s'), (2010, '2010s'), (2020, '2020s')]

def templates(P, local=False):
    Q = []
    teams = defaultdict(list); team_pos = defaultdict(list); team_pos_dec = defaultdict(list)
    team_dec = defaultdict(list); team_col = defaultdict(list); pairs = defaultdict(list)
    draft_team_round = defaultdict(list); draft_team_dec = defaultdict(list)
    drafted_elsewhere = defaultdict(list); col_pos = defaultdict(list); team_jersey = defaultdict(list)
    current_r1 = defaultdict(list)
    for pid, r in P.p.items():
        ts = sorted(r['teams'])
        for t in ts:
            teams[t].append(pid)
            for pos in r['pos']:
                team_pos[(t, pos)].append(pid)
            decs = {y // 10 * 10 for y in r['teams'][t]}
            for d in decs:
                team_dec[(t, d)].append(pid)
                for pos in r['pos']: team_pos_dec[(t, pos, d)].append(pid)
            if r['college'] and max(r['teams'][t] or {0}) >= COLLEGE_SINCE: team_col[(t, r['college'])].append(pid)
            for j in r['jersey'].get(t, ()): team_jersey[(t, j)].append(pid)
        for i in range(len(ts)):
            for j in range(i + 1, len(ts)): pairs[(ts[i], ts[j])].append(pid)
        if r['drafted']:
            y, rd, dt = r['drafted']
            if rd <= 3: draft_team_round[(dt, rd)].append(pid)
            if rd == 1: draft_team_dec[(dt, y // 10 * 10)].append(pid)
            for t in ts:
                if t != dt: drafted_elsewhere[(dt, t)].append(pid)
            if rd == 1 and 'current' in r['tags']:
                for t in ts:
                    if 2026 in r['teams'][t]: current_r1[t].append(pid)
        if r['college'] and max((y for v in r['teams'].values() for y in v), default=0) >= COLLEGE_SINCE:
            for pos in r['pos']: col_pos[(r['college'], pos)].append(pid)

    def dname(d): return dict(DECADES).get(d, f'{d}s')
    # well-known colleges only (most NFL players), so college questions are fair
    ccount = defaultdict(int)
    for r in P.p.values():
        if r['college']: ccount[r['college']] += 1
    TOPC = {c for c, n in sorted(ccount.items(), key=lambda x: -x[1])[:TOP_COLLEGES]}
    if local:
        # Local lists are complete only for starting QBs, first-round picks and current rosters,
        # so only build questions that those lists can answer in full.
        qd = defaultdict(list); qp = defaultdict(list)
        for pid, r in P.p.items():
            qy = r.get('qbyrs') or {}
            for t, yrs in qy.items():
                for d in {y // 10 * 10 for y in yrs if y}: qd[(t, d)].append(pid)
            ts = sorted(qy)
            for i in range(len(ts)):
                for j in range(i + 1, len(ts)): qp[(ts[i], ts[j])].append(pid)
        for (t, d), v in qd.items():
            Q.append((f'qd_{t}_{d}', f'Started a game at QB for the {FR[t]} in the {dname(d)}', v))
        for (a, b), v in qp.items():
            Q.append((f'qp_{a}_{b}', f'Started at QB for both the {FR[a]} and the {FR[b]}', v))
        for (t, d), v in draft_team_dec.items():
            Q.append((f'dd_{t}_{d}', f'First-round pick of the {FR[t]} in the {dname(d)}', v))
        for t, v in current_r1.items():
            Q.append((f'cr1_{t}', f'On the {FR[t]} roster now and was a first-round pick (any team)', v))
        now_from = defaultdict(list)
        for pid, r in P.p.items():
            if r['drafted'] and r['drafted'][1] == 1 and 'current' in r['tags']:
                for t in r['teams']:
                    if 2026 in r['teams'][t] and t != r['drafted'][2]:
                        now_from[r['drafted'][2]].append(pid)
        for t, v in now_from.items():
            Q.append((f'gone_{t}', f'First-round pick of the {FR[t]} now on a different team', v))
        return Q
    for (t, pos), v in team_pos.items():
        Q.append((f'tp_{t}_{pos}', f'Played {POS_NAME[pos]} for the {FR[t]}', v))
    for (t, pos, d), v in team_pos_dec.items():
        Q.append((f'tpd_{t}_{pos}_{d}', f'Played {POS_NAME[pos]} for the {FR[t]} in the {dname(d)}', v))
    for (t, d), v in team_dec.items():
        Q.append((f'td_{t}_{d}', f'Played for the {FR[t]} in the {dname(d)}', v))
    # 'since 2000' team lists (too big for the per-decade cap, so they get their own, larger cap)
    span = defaultdict(list)
    for pid, r in P.p.items():
        for t, yrs in r['teams'].items():
            if any(y >= 2000 for y in yrs): span[t].append(pid)
    for t, v in span.items():
        if t in FR: Q.append((f'span_{t}', f'Played for the {FR[t]} since 2000', v))
    for (t, c), v in team_col.items():
        if c not in TOPC: continue
        Q.append((f'tc_{t}_{norm(c).replace(" ", "")}', f'Played for the {FR[t]} since {COLLEGE_SINCE} and went to college at {c}', v))
    for (a, b), v in pairs.items():
        Q.append((f'pair_{a}_{b}', f'Played for both the {FR[a]} and the {FR[b]}', v))
    for (t, rd), v in draft_team_round.items():
        Q.append((f'dr_{t}_{rd}', f'Drafted by the {FR[t]} in round {rd} (since 1980)', v))
    for (t, d), v in draft_team_dec.items():
        Q.append((f'dd_{t}_{d}', f'First-round pick of the {FR[t]} in the {dname(d)}', v))
    for (a, b), v in drafted_elsewhere.items():
        Q.append((f'de_{a}_{b}', f'Drafted by the {FR[a]} (1980 or later), also played for the {FR[b]}', v))
    for t, v in current_r1.items():
        Q.append((f'cr1_{t}', f'On the {FR[t]} roster now and was a first-round pick (any team)', v))
    for (c, pos), v in col_pos.items():
        if c not in TOPC: continue
        Q.append((f'cp_{norm(c).replace(" ", "")}_{pos}', f'{POS_NAME[pos].capitalize()} from {c} on an NFL roster since {COLLEGE_SINCE}', v))
    for (t, j), v in team_jersey.items():
        if not (1 <= j <= 49 or 80 <= j <= 99): continue
        Q.append((f'tj_{t}_{j}', f'Wore #{j} for the {FR[t]}', v))
    return Q

# ---------------------------------------------------------------- build
SPAN_MAX = 2000   # 'since 2000' team lists can run past 1,000 players
EXTRA_Q = []   # stat-based templates (stats_gen.py), filled in main() when --stats is given

def build(P, lo, hi, local=False):
    names = []; index = {}
    out = []
    for qid, title, pids in templates(P, local) + EXTRA_Q:
        pids = sorted(set(pids))
        # de-duplicate players who share a display name inside one question
        seen = {}; keep = []
        for pid in pids:
            k = norm(P.p[pid]['name'])
            if k not in seen: seen[k] = pid; keep.append(pid)
        if not (lo <= len(keep) <= (SPAN_MAX if qid.startswith('span_') else hi)): continue
        if not qid.startswith(('dy_', 'dx_')) and sum(1 for i in keep if fame(P.p[i]) >= NOTABLE) < 2: continue
        tr = tiers(keep, P, scope_of(qid))
        ids = []; rs = ''
        for pid in sorted(keep, key=lambda i: P.p[i]['name']):
            nm = P.p[pid]['name']
            if nm not in index: index[nm] = len(names); names.append(nm)
            ids.append(index[nm]); rs += str(tr[pid])
        out.append([qid, title, ','.join(base36(i) for i in ids), rs])
    out.sort(key=lambda q: q[0])
    # global fame score per player (0-99), used to rank name suggestions
    best = {}
    for pid, r in P.p.items():
        nm = r['name']
        if nm in index: best[nm] = max(best.get(nm, 0), fame(r))
    ranked = sorted(best, key=lambda n: best[n]); pct = {n: int(99 * i / max(len(ranked) - 1, 1)) for i, n in enumerate(ranked)}
    return {'p': names, 'q': out, 'f': [pct.get(n, 0) for n in names]}

def base36(n):
    s = '0123456789abcdefghijklmnopqrstuvwxyz'; o = ''
    while True:
        n, r = divmod(n, 36); o = s[r] + o
        if n == 0: return o

def inject(html_path, data):
    html = open(html_path, encoding='utf-8').read()
    js = '// ===== GENQ (hikeline_gen.py)\nconst GENQ=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n// ===== END GENQ\n'
    if '// ===== GENQ (hikeline_gen.py)' in html:
        a = html.index('// ===== GENQ (hikeline_gen.py)'); b = html.index('// ===== END GENQ\n') + len('// ===== END GENQ\n')
        html = html[:a] + js + html[b:]
    else:
        anchor = 'const EXTRA='
        html = html.replace(anchor, js + anchor, 1)
    open(html_path, 'w', encoding='utf-8').write(html)

def boost(P, folder):
    """Add fame from Hikeline's hand-collected lists (Hall of Fame, stat leaders, All-Pro, Pro Bowl)."""
    byname = defaultdict(list)
    for pid, r in P.p.items(): byname[norm(r['name'])].append(pid)
    def add(name, pts, hof=False):
        for pid in byname.get(norm(name), []):
            P.p[pid]['av'] += pts
            if hof: P.p[pid]['hof'] = True
    hp = os.path.join(folder, 'hof_all.txt')
    if os.path.exists(hp):
        for item in open(hp, encoding='utf-8').read().strip().split(';'): add(item.split('|')[0], 40, True)
    for f in glob.glob(os.path.join(folder, 'st_*.txt')):
        for item in open(f, encoding='utf-8').read().strip().split(';'): add(item.split('|')[0], 25)
    for f in glob.glob(os.path.join(folder, 'allpro_*.txt')):
        for line in open(f, encoding='utf-8'):
            if line.strip(): add(line.split('|')[0], 20)
    for f in glob.glob(os.path.join(folder, 'pb_*.txt')):
        for n in open(f, encoding='utf-8').read().split(','):
            if n.strip(): add(n, 12)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--nflverse'); ap.add_argument('--local')
    ap.add_argument('--html'); ap.add_argument('--out')
    ap.add_argument('--min', type=int, default=5); ap.add_argument('--max', type=int, default=400)
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--boost', help='folder with Hikeline data/*.txt lists to raise fame of legends')
    ap.add_argument('--stats', help='folder with nflverse stats/pbp files (see stats_gen.py) for stat questions')
    a = ap.parse_args()
    if not (a.nflverse or a.local): ap.error('give --nflverse FOLDER or --local FOLDER')
    P = load_nflverse(a.nflverse) if a.nflverse else load_local(a.local)
    if a.boost and a.nflverse: boost(P, a.boost)
    if a.stats and a.nflverse:
        from stats_gen import stat_templates
        EXTRA_Q.extend(stat_templates(P, a.stats, a.nflverse, FR, franchise))
    data = build(P, a.min, a.max, local=bool(a.local))
    kinds = defaultdict(int)
    for q in data['q']: kinds[q[0].split('_')[0]] += 1
    total = sum(len(q[3]) for q in data['q'])
    print(f"{len(data['q'])} questions, {total} answers, {len(data['p'])} players", file=sys.stderr)
    print('by template: ' + ', '.join(f'{k}={v}' for k, v in sorted(kinds.items())), file=sys.stderr)
    for q in data['q'][:: max(1, len(data['q']) // 6)][:6]:
        print('  e.g.', q[1], f'({len(q[3])} answers)', file=sys.stderr)
    if a.out: json.dump(data, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False)
    if a.html and not a.dry: inject(a.html, data); print('injected into', a.html, file=sys.stderr)

if __name__ == '__main__':
    main()
