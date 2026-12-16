"""
Hikeline stat-based question templates (nflverse player stats, play-by-play, draft, combine).

Used by hikeline_gen.py with  --stats FOLDER.  FOLDER holds:
  stats_YYYY.csv        stats_player_reg_YYYY.csv  (release "stats_player"), 1999+
  week/w_YYYY.csv       stats_player_week_YYYY.csv (release "stats_player"), 1999+
  pbp/pbp_YYYY.csv.gz   play_by_play_YYYY.csv.gz   (release "pbp"), 1999+
  combine.csv           (release "combine"), optional

All questions include the season in progress ('has done it at least once' stays true),
so re-running weekly keeps them current.
"""
import csv, glob, os, sys
from collections import defaultdict

LAST_FULL = 2099          # include the season in progress: 'did it at least once' stays true
FIRST = 1999              # nflverse stats/pbp start

def _f(v):
    try: return float(v)
    except (TypeError, ValueError): return 0.0

def comma(n): return f'{n:,}'

def load_week(folder, franchise):
    """(pid, season, team) -> summed regular-season stats, plus names/positions."""
    tot = defaultdict(lambda: defaultdict(float)); name = {}; pos = {}; games = defaultdict(set); threw_td = set()
    keys = ['passing_yards', 'passing_tds', 'rushing_yards', 'rushing_tds', 'receptions', 'receiving_yards',
            'receiving_tds', 'def_sacks', 'def_interceptions', 'carries', 'fg_made', 'def_tds', 'special_teams_tds']
    for f in sorted(glob.glob(os.path.join(folder, 'week', 'w_*.csv'))):
        with open(f, newline='', encoding='utf-8') as fh:
            for r in csv.DictReader(fh):
                st = r.get('season_type')
                if st not in ('REG', 'POST'): continue
                s = int(r['season'])
                if s > LAST_FULL: continue
                t = franchise(r.get('team') or r.get('recent_team'), s)
                pid = r['player_id']
                if not pid or not t: continue
                name[pid] = r.get('player_display_name') or r.get('player_name'); pos[pid] = r.get('position') or ''
                g = {k: _f(r.get(k)) for k in keys}
                if g['passing_tds'] > 0: threw_td.add((pid, t))
                if st == 'REG':                       # season totals are regular season only
                    d = tot[(pid, s, t)]
                    for k in keys: d[k] += g[k]
                for key, test in GAME_TESTS.items():
                    if test(g): games[key].add((pid, t))
    return tot, name, pos, games, threw_td

# single-game feats (regular season + playoffs): key -> test on one game's stat line
GAME_TESTS = {
    'rush100': lambda g: g['rushing_yards'] >= 100, 'rec100': lambda g: g['receiving_yards'] >= 100,
    'pass300': lambda g: g['passing_yards'] >= 300, 'rush200': lambda g: g['rushing_yards'] >= 200,
    'rec200': lambda g: g['receiving_yards'] >= 200, 'pass400': lambda g: g['passing_yards'] >= 400,
    'passtd5': lambda g: g['passing_tds'] >= 5, 'rushtd3': lambda g: g['rushing_tds'] >= 3,
    'rectd3': lambda g: g['receiving_tds'] >= 3, 'sacks3': lambda g: g['def_sacks'] >= 3,
    'ints2': lambda g: g['def_interceptions'] >= 2,
}

def load_pbp(folder):
    """Passer -> receiver catches / TDs, passer -> interceptor. REG + POST, 1999 to now."""
    import pandas as pd
    cols = ['season', 'season_type', 'passer_player_id', 'receiver_player_id', 'complete_pass', 'pass_touchdown',
            'interception', 'interception_player_id']
    catches = defaultdict(set); tds = defaultdict(set); ints = defaultdict(set); tdto = defaultdict(set)
    comp = defaultdict(int); ptd = defaultdict(int); thrown_int = defaultdict(int); rtd = defaultdict(int)
    for f in sorted(glob.glob(os.path.join(folder, 'pbp', 'pbp_*.csv.gz'))):
        df = pd.read_csv(f, usecols=cols, low_memory=False)
        df = df[df.season_type.isin(['REG', 'POST'])]
        c = df[(df.complete_pass == 1) & df.passer_player_id.notna() & df.receiver_player_id.notna()]
        for p, r in zip(c.passer_player_id, c.receiver_player_id):
            comp[p] += 1
            if p != r: catches[p].add(r)
        t = c[c.pass_touchdown == 1]
        for p, r in zip(t.passer_player_id, t.receiver_player_id):
            ptd[p] += 1; rtd[r] += 1
            if p != r: tds[p].add(r); tdto[r].add(p)
        i = df[(df.interception == 1) & df.passer_player_id.notna() & df.interception_player_id.notna()]
        for p, d in zip(i.passer_player_id, i.interception_player_id): ints[p].add(d); thrown_int[p] += 1
        print('  pbp', os.path.basename(f), file=sys.stderr)
    return catches, tds, ints, tdto, comp, ptd, thrown_int, rtd

def rookie_years(P, raw_folder):
    ry = {}
    for f in glob.glob(os.path.join(raw_folder, 'roster_*.csv')):
        yr = int(os.path.basename(f)[7:11])
        if yr < FIRST: continue
        with open(f, newline='', encoding='utf-8') as fh:
            for r in csv.DictReader(fh):
                g = r.get('gsis_id'); v = r.get('rookie_year') or r.get('entry_year')
                if g and v and v.isdigit(): ry[g] = int(v)
    for pid, r in P.p.items():
        if r['drafted'] and pid not in ry: ry[pid] = r['drafted'][0]
    return ry

def stat_templates(P, folder, raw_folder, FR, franchise):
    Q = []
    tot, wname, wpos, games, threw_td = load_week(folder, franchise)
    for pid, n in wname.items(): P.get(pid, n)     # make sure every stat player exists
    ry = rookie_years(P, raw_folder)
    # season totals across teams
    season = defaultdict(lambda: defaultdict(float)); season_teams = defaultdict(set)
    for (pid, s, t), d in tot.items():
        for k, v in d.items(): season[(pid, s)][k] += v
        season_teams[(pid, s)].add(t)
    since = f'(since {FIRST})'

    def league(qid, title, test):
        v = sorted({pid for (pid, s), d in season.items() if test(pid, s, d)})
        Q.append((qid, title, v))

    for n in (1000, 1200, 1400, 1500, 1600):
        league(f'ss_rushyds_{n}', f'Ran for {comma(n)}+ yards in a season {since}', lambda p, s, d, n=n: d['rushing_yards'] >= n)
    for n in (12, 15, 18):
        league(f'ss_rushtd_{n}', f'Ran for {n}+ touchdowns in a season {since}', lambda p, s, d, n=n: d['rushing_tds'] >= n)
    for n in (1000, 1200, 1300, 1400, 1500):
        league(f'ss_recyds_{n}', f'Had {comma(n)}+ receiving yards in a season {since}', lambda p, s, d, n=n: d['receiving_yards'] >= n)
    for n in (100, 110, 120):
        league(f'ss_rec_{n}', f'Caught {n}+ passes in a season {since}', lambda p, s, d, n=n: d['receptions'] >= n)
    for n in (10, 12, 14):
        league(f'ss_rectd_{n}', f'Caught {n}+ touchdown passes in a season {since}', lambda p, s, d, n=n: d['receiving_tds'] >= n)
    for n in (4000, 4500, 5000):
        league(f'ss_passyds_{n}', f'Threw for {comma(n)}+ yards in a season {since}', lambda p, s, d, n=n: d['passing_yards'] >= n)
    for n in (30, 35):
        league(f'ss_passtd_{n}', f'Threw {n}+ touchdown passes in a season {since}', lambda p, s, d, n=n: d['passing_tds'] >= n)
    for n in (10, 12, 14, 16):
        league(f'ss_sacks_{n}', f'Had {n}+ sacks in a season {since}', lambda p, s, d, n=n: d['def_sacks'] >= n)
    for n in (6, 8):
        league(f'ss_ints_{n}', f'Had {n}+ interceptions (on defense) in a season {since}', lambda p, s, d, n=n: d['def_interceptions'] >= n)
    pos = lambda p: wpos.get(p, '')
    league('ss_te_1000', f'Tight end with a 1,000-yard receiving season {since}', lambda p, s, d: pos(p) == 'TE' and d['receiving_yards'] >= 1000)
    league('ss_te_10td', f'Tight end with 10+ TD catches in a season {since}', lambda p, s, d: pos(p) == 'TE' and d['receiving_tds'] >= 10)
    league('ss_rb_80rec', f'Running back with 80+ catches in a season {since}', lambda p, s, d: pos(p) == 'RB' and d['receptions'] >= 80)
    league('ss_rb_combo', f'Running back with 1,000 rushing and 500 receiving yards in a season {since}', lambda p, s, d: pos(p) == 'RB' and d['rushing_yards'] >= 1000 and d['receiving_yards'] >= 500)
    league('ss_qb_rush600', f'QB who ran for 600+ yards in a season {since}', lambda p, s, d: pos(p) == 'QB' and d['rushing_yards'] >= 600)
    league('ss_qb_rushtd8', f'QB who ran for 8+ touchdowns in a season {since}', lambda p, s, d: pos(p) == 'QB' and d['rushing_tds'] >= 8)
    rk = lambda p, s: ry.get(p) == s
    league('ss_rook_rush1000', f'Ran for 1,000+ yards as a rookie {since}', lambda p, s, d: rk(p, s) and d['rushing_yards'] >= 1000)
    league('ss_rook_rec1000', f'Had 1,000+ receiving yards as a rookie {since}', lambda p, s, d: rk(p, s) and d['receiving_yards'] >= 1000)
    league('ss_rook_pass3000', f'Threw for 3,000+ yards as a rookie {since}', lambda p, s, d: rk(p, s) and d['passing_yards'] >= 3000)
    league('ss_rook_sacks8', f'Had 8+ sacks as a rookie {since}', lambda p, s, d: rk(p, s) and d['def_sacks'] >= 8)

    # team seasons
    for t in FR:
        def team(qid, title, test):
            v = sorted({pid for (pid, s, tt), d in tot.items() if tt == t and test(d)})
            Q.append((qid, title, v))
        team(f'ts_{t}_rush1000', f'Had a 1,000-yard rushing season for the {FR[t]} {since}', lambda d: d['rushing_yards'] >= 1000)
        team(f'ts_{t}_rec1000', f'Had a 1,000-yard receiving season for the {FR[t]} {since}', lambda d: d['receiving_yards'] >= 1000)
        team(f'ts_{t}_pass3500', f'Threw for 3,500+ yards in a season for the {FR[t]} {since}', lambda d: d['passing_yards'] >= 3500)
        team(f'ts_{t}_sacks10', f'Had 10+ sacks in a season for the {FR[t]} {since}', lambda d: d['def_sacks'] >= 10)
        team(f'ts_{t}_rectd8', f'Caught 8+ TD passes in a season for the {FR[t]} {since}', lambda d: d['receiving_tds'] >= 8)
        Q.append((f'ts_{t}_passtd', f'Threw a TD pass for the {FR[t]} (since {FIRST}, playoffs count)', sorted({p for p, tt in threw_td if tt == t})))
        team(f'ts_{t}_rushtd5', f'Ran for 5+ TDs in a season for the {FR[t]} {since}', lambda d: d['rushing_tds'] >= 5)

    # single games
    GL = {'rush200': 'Ran for 200+ yards in a game', 'rec200': 'Had 200+ receiving yards in a game',
          'pass400': 'Threw for 400+ yards in a game', 'passtd5': 'Threw 5+ touchdown passes in a game',
          'rushtd3': 'Ran for 3+ touchdowns in a game', 'rectd3': 'Caught 3+ touchdown passes in a game',
          'sacks3': 'Had 3+ sacks in a game', 'ints2': 'Had 2+ interceptions (on defense) in a game'}
    for k, title in GL.items():
        Q.append((f'gm_{k}', f'{title} (since {FIRST}, playoffs count)', sorted({p for p, t in games[k]})))
    GT = {'rush100': 'Had a 100-yard rushing game for the {}', 'rec100': 'Had a 100-yard receiving game for the {}',
          'pass300': 'Threw for 300+ yards in a game for the {}', 'sacks3': 'Had 3+ sacks in a game for the {}'}
    for t in FR:
        for k, title in GT.items():
            Q.append((f'gt_{t}_{k}', title.format(FR[t]) + f' (since {FIRST}, playoffs count)', sorted({p for p, tt in games[k] if tt == t})))

    # passer / receiver connections (regular season + playoffs, 1999 to now)
    catches, tds, ints, tdto, comp, ptd, thrown_int, rtd = load_pbp(folder)
    for pid in set(catches) | set(tdto) | set(ints):
        if pid not in P.p: P.get(pid, wname.get(pid) or pid)
    nm = lambda p: P.p[p]['name'] if p in P.p else wname.get(p, p)
    def era(p):   # only mention the 1999 cut-off for players whose careers started before it
        first = min((y for v in P.p[p]['teams'].values() for y in v), default=FIRST) if p in P.p else FIRST
        return f' ({FIRST} or later)' if first < FIRST else ''
    for p, rs in catches.items():
        if comp[p] >= 1200: Q.append((f'pr_{p}', f'Caught a pass from {nm(p)}{era(p)}', sorted(rs)))
    for p, rs in tds.items():
        if ptd[p] >= 60: Q.append((f'ptd_{p}', f'Caught a touchdown pass from {nm(p)}{era(p)}', sorted(rs)))
    for r, qs in tdto.items():
        if rtd[r] >= 45: Q.append((f'tto_{r}', f'Threw a touchdown pass to {nm(r)}{era(r)}', sorted(qs)))
    for p, ds in ints.items():
        if thrown_int[p] >= 90: Q.append((f'pi_{p}', f'Intercepted a pass from {nm(p)}{era(p)}', sorted(ds)))

    # draft (from draft_picks via P)
    yr_r1 = defaultdict(list); col_r1 = defaultdict(list); pos_r1 = defaultdict(list); top = defaultdict(list); overall = defaultdict(list)
    for pid, r in P.p.items():
        d = r.get('pick')
        if not d: continue
        y, rd, pk, dpos, college = d
        if rd == 1:
            if y >= 2005: yr_r1[y].append(pid)
            if y >= 2000 and college: col_r1[college].append(pid)
            if y >= 2010 and dpos: pos_r1[dpos].append(pid)
        if pk <= 5 and y >= 2005: top['top5'].append(pid)
        if pk <= 10 and y >= 2015: top['top10'].append(pid)
        if pk <= 3: overall[pk].append(pid)
    for y, v in yr_r1.items(): Q.append((f'dy_{y}', f'First-round pick in the {y} draft', v))
    for c, v in col_r1.items():
        if len(v) >= 10: Q.append((f'dx_col_{"".join(ch for ch in c if ch.isalnum())}', f'First-round pick from {c} (since 2000)', v))
    PN = {'QB': 'QB', 'RB': 'running back', 'WR': 'wide receiver', 'TE': 'tight end', 'OL': 'offensive lineman',
          'DL': 'defensive lineman', 'LB': 'linebacker', 'DB': 'defensive back'}
    for ps, v in pos_r1.items():
        if ps in PN: Q.append((f'dx_pos_{ps}', f'{PN[ps][0].upper() + PN[ps][1:]} taken in the first round since 2010', v))
    Q.append(('dx_top5', 'Top-5 draft pick since 2005', top['top5']))
    Q.append(('dx_top10', 'Top-10 draft pick since 2015', top['top10']))
    for pk, v in overall.items():
        if pk in (2, 3): Q.append((f'dx_no{pk}', f'No. {pk} overall draft pick (since 1980)', v))

    # combine (optional)
    cf = os.path.join(folder, 'combine.csv')
    if os.path.exists(cf):
        idx = defaultdict(list); byp = {}
        for pid, r in P.p.items():
            idx[r['name'].lower()].append(pid)
            if r.get('pfr'): byp[r['pfr']] = pid
        fast, hops, bench = [], [], []
        with open(cf, newline='', encoding='utf-8') as fh:
            for r in csv.DictReader(fh):
                c = [byp[r['pfr_id']]] if r.get('pfr_id') in byp else idx.get((r.get('player_name') or '').lower(), [])
                if len(c) != 1: continue
                if 0 < _f(r.get('forty')) <= 4.33: fast.append(c[0])
                if _f(r.get('vertical')) >= 42: hops.append(c[0])
                if _f(r.get('bench')) >= 36: bench.append(c[0])
        Q.append(('cb_forty', 'NFL player who ran a 4.33 or faster 40 at the Combine', fast))
        Q.append(('cb_vert', 'NFL player with a 42-inch or higher vertical at the Combine', hops))
        Q.append(('cb_bench', 'NFL player who did 36+ bench press reps at the Combine', bench))
    print(f'stats templates: {len(Q)} candidates', file=sys.stderr)
    return Q
