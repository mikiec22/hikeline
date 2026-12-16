"""Build team/decade/All-Pro categories from data/*.txt and inject them into index.html."""
import re, glob, os, json, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
HTML = os.path.join(HERE, 'index.html')

TEAMS = {
 'ARI':'Cardinals','ATL':'Falcons','BAL':'Ravens','BUF':'Bills','CAR':'Panthers','CHI':'Bears',
 'CIN':'Bengals','CLE':'Browns','DAL':'Cowboys','DEN':'Broncos','DET':'Lions','GB':'Packers',
 'HOU':'Texans','IND':'Colts','JAX':'Jaguars','KC':'Chiefs','LV':'Raiders','LAC':'Chargers',
 'LAR':'Rams','MIA':'Dolphins','MIN':'Vikings','NE':'Patriots','NO':'Saints','NYG':'Giants',
 'NYJ':'Jets','PHI':'Eagles','PIT':'Steelers','SEA':'Seahawks','SF':'49ers','TB':'Buccaneers',
 'TEN':'Titans','WAS':'Commanders',
}
CITY_NOTE = {'LV':' (Oakland, LA or Las Vegas)','LAR':' (LA or St. Louis)','LAC':' (San Diego or LA)',
 'IND':' (Baltimore or Indy)','TEN':' (Houston Oilers or Titans)','ARI':' (Chicago, St. Louis or Arizona)',
 'WAS':' (any team name)'}

def norm(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()
    s = re.sub(r"[.'’`\-]", '', s)
    s = re.sub(r'\b(jr|sr|ii|iii|iv)\b', '', s)
    s = re.sub(r'[^a-z ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()

def clean(name):
    name = unicodedata.normalize('NFC', name.strip())
    if ',' in name and not name.endswith(('Jr.', 'Sr.')):
        last, first = [x.strip() for x in name.split(',', 1)]
        name = f'{first} {last}'
    name = name.replace('Ö','O').replace('ö','o').replace('ñ','n').replace('é','e')
    return re.sub(r'\s+', ' ', name).replace(', Jr.', ' Jr.')

html = open(HTML, encoding='utf-8').read()

# ---- fame map from the hand-curated categories and the EXTRA list
fame = {}
for block in re.findall(r"a:`([^`]*)`", html):
    for item in block.split(';'):
        parts = item.split('|')
        if len(parts) >= 2 and parts[1].strip().isdigit():
            k = norm(parts[0]); r = int(parts[1])
            fame[k] = min(fame.get(k, 9), r)
m = re.search(r"const EXTRA=`([^`]*)`", html)
for n in m.group(1).split(';'):
    k = norm(n); fame[k] = min(fame.get(k, 9), 2)

STARS={norm(x) for x in '''Ed Jones;Randy White;Tony Dorsett;Michael Irvin;Dez Bryant;Ezekiel Elliott;Zack Martin;Tyron Smith;DeMarcus Ware;Julio Jones;Roddy White;Herman Moore;Ndamukong Suh;Aidan Hutchinson;Penei Sewell;A.J. Green;Joe Thomas;Kellen Winslow II;Braylon Edwards;Trent Richardson;Joe Haden;Denzel Ward;Larry Johnson;Tamba Hali;Eric Berry;Dwayne Bowe;Marcus Peters;Travis Etienne;Leonard Fournette;Fred Taylor;Tony Boselli;Jalen Ramsey;Blake Bortles;Josh Hines-Allen;Mario Williams;DeAndre Hopkins;Jadeveon Clowney;Eddie George;Earl Campbell;Bruce Matthews;Jevon Kearse;Albert Haynesworth;Adam Jones;Warrick Dunn;Warren Sapp;Derrick Brooks;Mike Evans;Tristan Wirfs;Bo Jackson;Gerald McCoy;Aqib Talib;Lee Roy Selmon;Reggie Bush;Ricky Williams;Deuce McAllister;Cameron Jordan;Mark Ingram II;Brandin Cooks;Chris Olave;Marshon Lattimore;Willie Roaf;Thomas Davis;DeAngelo Williams;Jonathan Stewart;D.J. Moore;Brian Burns;Patrick Peterson;Marvin Harrison Jr.;Kyle Pitts;Drake London;Calvin Ridley;Jerome Bettis;Torry Holt;Orlando Pace;Steven Jackson;Todd Gurley;Jared Goff;Chris Long;Tavon Austin;Jack Youngblood;Shawne Merriman;Antonio Cromartie;Melvin Gordon;Joey Bosa;Derwin James;Ryan Leaf;Keyshawn Johnson;Nick Mangold;Mark Sanchez;Sam Darnold;Jamal Adams;Quinnen Williams;Garrett Wilson;Zach Wilson;Al Toon;Art Monk;Sean Taylor;LaVar Arrington;Trent Williams;Chase Young;Reggie Wayne;Dwight Freeney;Quenton Nelson;Bubba Smith;Bert Jones;Heath Miller;Maurkice Pouncey;Najee Harris;Plaxico Burress;Alan Faneca;Jonathan Ogden;Haloti Ngata;Marlon Humphrey;Kyle Hamilton;Todd Heap;Michael Oher;Willis McGahee;Tre'Davious White;Sammy Watkins;Eric Moulds;Ryan Tannehill;Jaylen Waddle;Ronnie Brown;Ted Ginn Jr.;Minkah Fitzpatrick;Demaryius Thomas;Knowshon Moreno;Fletcher Cox;Lane Johnson;Jeremy Maclin;DeVonta Smith;Jalen Carter;Brandon Graham;William Perry;Dan Hampton;Mitchell Trubisky;Justin Fields;Greg Olsen;Cedric Benson;Roquan Smith;Clay Matthews;Jaire Alexander;Rashan Gary;A.J. Hawk;Tony Mandarich;Daunte Culpepper;Percy Harvin;Harrison Smith;Cordarrelle Patterson;Alan Page;Chris Doleman;Randall McDaniel;Teddy Bridgewater;Jameson Williams;Joey Harrington;Charles Rogers;T.J. Hockenson;Jeremy Shockey;Jason Pierre-Paul;Daniel Jones;Malik Nabers;Hakeem Nicks;Vernon Davis;Joe Staley;Michael Crabtree;Aldon Smith;Brandon Aiyuk;Trey Lance;Bryant Young;Neil Smith;Khalil Mack;Amari Cooper;Josh Jacobs;Brock Bowers;JaMarcus Russell;Darren McFadden;Gene Upshaw;Jack Tatum;Sebastian Janikowski;Nnamdi Asomugha;Ashton Jeanty;Richard Seymour;Vince Wilfork;Willie McGinest;Mac Jones;Logan Mankins;Devin McCourty;John Hannah;Irving Fryar;Earl Thomas;Walter Jones;Steve Hutchinson;Brian Bosworth;Devon Witherspoon;Kenny Easley;CeeDee Lamb;Travis Hunter;Ja'Marr Chase;Joe Burrow;Carson Palmer;Chad Pennington;John Abraham;Santana Moss;Jason Campbell;Champ Bailey;Darrell Green;Desmond Howard;Heath Shuler;Andrew Luck;Edgerrin James;Anthony Richardson;Sam Bradford;Tim Couch;Brady Quinn;Johnny Manziel;Baker Mayfield;David Njoku;Jake Long;Vontae Davis;Kevin Hardy;Fernando Mendoza;Jeremiyah Love;Malik Nabers'''.split(';')}
for k in STARS: fame[k]=min(fame.get(k,9),2)

def year_count(txt):
    txt = txt.strip()
    if re.fullmatch(r'\d{1,2}', txt):
        return int(txt)
    n = 0
    for part in re.split(r',\s*', txt):
        part = part.strip()
        mm = re.fullmatch(r'(\d{4})\s*[–-]\s*(\d{2,4})?', part)
        if mm:
            a = int(mm.group(1)); b = mm.group(2)
            if not b: b = 2026
            else:
                b = int(b)
                if b < 100: b = (a // 100) * 100 + b if (a // 100) * 100 + b >= a else (a // 100 + 1) * 100 + b
            n += max(1, b - a + 1)
        elif re.fullmatch(r'\d{4}', part):
            n += 1
    return max(n, 1)

# ---- read QB files
qb = {}
for f in sorted(glob.glob(os.path.join(DATA, 'qb_*.txt'))):
    t = os.path.basename(f)[3:-4]
    rows = []
    for line in open(f, encoding='utf-8'):
        if '|' not in line: continue
        name, yrs = line.rstrip('\n').split('|', 1)
        rows.append((clean(name), year_count(yrs)))
    qb[t] = rows

# QB fame: long-time starters anywhere are well known
qbfame = {}
for t, rows in qb.items():
    for n, s in rows:
        k = norm(n)
        r = 2 if s >= 8 else 3 if s >= 5 else 9
        qbfame[k] = min(qbfame.get(k, 9), r)

allpro = {}
for yr in ('2024', '2025'):
    rows = []
    for line in open(os.path.join(DATA, f'allpro_{yr}.txt'), encoding='utf-8'):
        line = line.strip()
        if not line: continue
        p = line.split('|')
        rows.append((clean(p[0]), int(p[1]) if len(p) > 1 else None))
        if len(p) == 1:
            k = norm(p[0]); qbfame[k] = min(qbfame.get(k, 9), 3)
    allpro[yr] = rows

def famous(n):
    k = norm(n)
    return min(fame.get(k, 9), qbfame.get(k, 9))

cats = []
def add(cid, title, items):
    seen = set(); out = []
    for n, r, al in items:
        k = norm(n)
        if not k or k in seen: continue
        seen.add(k)
        r = max(1, min(5, r))
        s = f'{n}|{r}' + (f'|{",".join(al)}' if al else '')
        out.append(s.replace('`', "'").replace(';', ','))
    if len(out) >= 6:
        cats.append({'id': cid, 't': title, 'a': ';'.join(out)})

# ---- team QB categories
for t, rows in qb.items():
    items = []
    for n, s in rows:
        team_r = 1 if s >= 8 else 2 if s >= 5 else 3 if s >= 3 else 4 if s == 2 else 5
        f = famous(n)
        r = min(team_r, max(f + 1, 2)) if f < 9 else team_r
        items.append((n, r, []))
    add(f'qb_{t}', f'Started a game at QB for the {TEAMS[t]}{CITY_NOTE.get(t, "")}', items)

# ---- journeyman QBs: started for 4+ franchises
teams_by_qb = {}
for t, rows in qb.items():
    for n, s in rows:
        teams_by_qb.setdefault(norm(n), (n, set()))[1].add(t)
jour = []
for k, (n, ts) in teams_by_qb.items():
    if len(ts) >= 4:
        r = 5 if len(ts) >= 7 else 4 if len(ts) >= 6 else 3
        f = famous(n)
        jour.append((n, min(r, max(f + 1, 2)) if f < 9 else r, []))
add('qb_journey', 'Started at QB for 4 or more different franchises', jour)

# ---- first-round picks
def era_r(y):
    # recent first-rounders are well known (draft coverage, current starters)
    return 2 if y >= 2022 else 3 if y >= 2010 else 4 if y >= 1995 else 5

r1all = []
for f in sorted(glob.glob(os.path.join(DATA, 'r1_*.txt'))):
    t = os.path.basename(f)[3:-4]
    items = []
    for line in open(f, encoding='utf-8'):
        p = line.rstrip('\n').split('|')
        if len(p) < 2 or not p[0].isdigit(): continue
        y = int(p[0]); n = clean(p[1]); al = [a.strip() for a in p[2].split(',')] if len(p) > 2 and p[2] else []
        f_ = famous(n)
        r = min(era_r(y), f_) if f_ < 9 else era_r(y)
        items.append((n, r, al))
        r1all.append((y, n, r, al))
    note = '' if t in ('BAL','CAR','JAX','HOU','SEA','TB') else ' since 1967'
    add(f'r1_{t}', f'First-round draft pick of the {TEAMS[t]}{note}', items)

for dec in (1970, 1980, 1990, 2000, 2010, 2020):
    items = [(n, r, al) for y, n, r, al in r1all if dec <= y < dec + 10]
    label = f"{dec}s" if dec < 2020 else "2020s (2020–2026)"
    add(f'r1_{dec}', f'First-round NFL draft pick in the {label}', items)

# ---- All-Pro
for yr, rows in allpro.items():
    items = []
    for n, rr in rows:
        f = famous(n)
        r = rr if rr else (min(3, f) if f < 9 else 3)
        if r < 9 and f < 9 and not rr: r = min(r, f)
        items.append((n, r, []))
    add(f'allpro{yr}', f'AP All-Pro (first or second team) for the {yr} season', items)


# ---- recent first-rounders count as known names for roster rarity
r1year = {}
for y, n, r, al in r1all:
    k = norm(n); r1year[k] = max(r1year.get(k, 0), y)

def known(n):
    k = norm(n); f = famous(n)
    if k in K2: f = min(f, 2)
    if k in K3: f = min(f, 3)
    if r1year.get(k, 0) >= 2015: f = min(f, 2)
    return f


K2={norm(x) for x in '''Nico Collins;Tyreek Hill;Travis Kelce;George Kittle;Fred Warner;Deebo Samuel Sr.;Brock Purdy;Kyren Williams;Jalen Hurts;Cooper Kupp;Puka Nacua;Amon-Ra St. Brown;Trey McBride;James Conner;Kenneth Walker III;DK Metcalf;Davante Adams;Terry McLaurin;Maxx Crosby;Trey Hendrickson;Tee Higgins;James Cook III;Derrick Henry;Mark Andrews;Alvin Kamara;Jonathan Taylor;Chris Jones;Khalil Mack;Derwin James Jr.;Danielle Hunter;Josh Jacobs;Rashee Rice;De'Von Achane;Jordan Love;Dak Prescott;Zack Baun;Cooper DeJean;Jalen Ramsey;T.J. Watt;Myles Garrett;Aaron Donald;Stefon Diggs;A.J. Brown;Keenan Allen;Mike Evans;Christian McCaffrey;Saquon Barkley;Micah Parsons;Sauce Gardner;Odell Beckham Jr.;Von Miller;Justin Tucker;Harrison Butker;Brandon Aubrey;Kirk Cousins;Geno Smith;Baker Mayfield;Sam Darnold;Daniel Jones;Jared Goff;Matthew Stafford;Joe Flacco'''.split(';')}
K3={norm(x) for x in '''Tank Dell;David Montgomery;Jalen Pitre;Azeez Al-Shaair;Dalton Schultz;Davis Mills;Jayden Higgins;Reed Blankenship;Kyle Juszczyk;Brian Robinson Jr.;Tucker Kraft;Jayden Reed;Xavier McKinney;Zaire Franklin;Breece Hall;George Pickens;Jake Ferguson;Javonte Williams;Courtland Sutton;Nik Bonitto;Chase Brown;Khalil Shakir;Dion Dawkins;Rhamondre Stevenson;Hunter Henry;Harold Landry III;Justice Hill;Tyler Huntley;Patrick Queen;Jaylen Warren;Alex Highsmith;Nick Herbig;Pat Freiermuth;Chuba Hubbard;Juwan Johnson;Michael Pittman Jr.;Alec Pierce;Josh Downs;Calvin Ridley;Tony Pollard;Tyjae Spears;Wan'Dale Robinson;Jakobi Meyers;Brenton Strange;Foyesade Oluokun;Jessie Bates III;Evan Engram;Kayshon Boutte;Ladd McConkey;Omarion Hampton;Alohi Gilman;Nick Bolton;Jordan Mason;Aaron Jones Sr.;Andrew Van Ginkel;Blake Cashman;Harrison Smith;Josh Metellus;Ivan Pace Jr.;Cole Kmet;D'Andre Swift;Kyler Gordon;Jaylon Johnson;DJ Moore;Luther Burden III;Grady Jarrett;Romeo Doubs;Christian Watson;Edgerrin Cooper;Alim McNeill;Dallas Goedert;Landon Dickerson;Jordan Mailata;Riq Woolen;Kenny Moore II;Za'Darius Smith;Tyler Allgeier;Rico Dowdle;Tyler Bass;Evan McPherson;Jake Elliott;Jason Myers;Cameron Dicker;Ka'imi Fairbairn;Chris Boswell;Will Reichard;Sam LaPorta;Kerby Joseph;Brian Branch;Isiah Pacheco;Bucky Irving;Chris Godwin;Cade Otton;Antoine Winfield Jr.;Budda Baker;Zach Charbonnet;Jaxon Smith-Njigba;Ernest Jones IV;Leonard Williams;DeMarcus Lawrence;Trevon Diggs;Julian Love;Joe Mixon;Drew Lock;Zach Ertz;Dontayvion Wicks;Tank Bigsby;Darnell Mooney;Cam Skattebo;Devin Singletary;Isaiah Likely;Dexter Lawrence II;Brian Burns;Tremaine Edmunds;Jevon Holland;Kayvon Thibodeaux;Andrew Thomas;Tyrone Tracy Jr.;Malik Nabers;Jaxson Dart;Jameis Winston;J.J. McCarthy;Kyler Murray;Carson Wentz;Justin Fields;Will Levis;Mitchell Trubisky;Shedeur Sanders;Dillon Gabriel;Quinshon Judkins;Jerry Jeudy;Denzel Ward;Carson Schwesinger;Deshaun Watson;Grant Delpit;Elgton Jenkins;Kenny Pickett;Chuba Hubbard;Robert Hunt;Darren Waller;Bobby Okereke;Andy Dalton;Tua Tagovailoa;Michael Penix Jr.;Bijan Robinson;Kyle Pitts;Darius Slay;Zach Sieler;Jordyn Brooks;Malik Willis;Jaylen Waddle;Evan Engram;Laremy Tunsil;Frankie Luvu;Bobby Wagner;Jayden Daniels;Marcus Mariota;Austin Ekeler;Brandon Aiyuk;Tyler Lockett;Tyler Higbee;Kobie Turner;Byron Young;Joe Burrow;Ja'Marr Chase;Dax Hill;B.J. Hill;Mike Gesicki;Orlando Brown Jr.;Samaje Perine;Joey Porter Jr.;DaRon Bland;Quinnen Williams;Kenny Clark;Rashan Gary;KaVontae Turpin;Brandon Aubrey;Garrett Wilson;Demario Davis;Breece Hall;Minkah Fitzpatrick;Will McDonald IV;Mason Taylor;Brock Bowers;Ashton Jeanty;Tre Tucker;Kolton Miller;Michael Mayer;Jermaine Johnson II;Calvin Ridley;Cam Ward;Tyler Shough;Spencer Rattler;Chris Olave;Cameron Jordan;Alontae Taylor;Justin Reid;Erik McCoy;Chase Young;Travis Etienne;Trevor Lawrence;Travis Hunter;Brian Thomas Jr.;Josh Hines-Allen;Travon Walker;Arik Armstead;Bryce Young;Tetairoa McMillan;Jaycee Horn;Derrick Brown;Xavier Legette;Ikem Ekwonu;Jaelan Phillips;Devin Lloyd;Trey Benson;Marvin Harrison Jr.;Paris Johnson Jr.;Josh Sweat;Isaac Seumalo;Jedrick Wills Jr.;Gardner Minshew II'''.split(';')}
# ---- current rosters (ESPN, December 2026)
for f in sorted(glob.glob(os.path.join(DATA, 'ro_*.txt'))):
    t = os.path.basename(f)[3:-4]
    names = [clean(x) for x in open(f, encoding='utf-8').read().split(',') if x.strip()]
    items = []
    for n in names:
        k = known(n)
        if norm(n) in K2: k = 1          # current stars are the first names anyone says
        items.append((n, k if k < 9 else 4, []))
    add(f'ro_{t}', f'On the {TEAMS[t]} roster right now (2026 season)', items)

# ---- Pro Bowl lists (teams with a full list available)
for f in sorted(glob.glob(os.path.join(DATA, 'pb_*.txt'))):
    t = os.path.basename(f)[3:-4]
    names = [clean(x) for x in open(f, encoding='utf-8').read().split(',') if x.strip()]
    items = [(n, (known(n) if known(n) < 9 else 4), []) for n in names]
    add(f'pb_{t}', f'Made a Pro Bowl as a member of the {TEAMS[t]}', items)

# ---- Hall of Fame (all players, plus linemen splits)
hof = [x.split('|') for x in open(os.path.join(DATA, 'hof_all.txt'), encoding='utf-8').read().strip().split(';')]
hof_items = [(clean(n), (known(n) if known(n) < 9 else 4), []) for n, pos in hof]
add('hof_all', 'Pro Football Hall of Fame player (any position)', hof_items)
ol = [(clean(n), (known(n) if known(n) < 9 else 4), []) for n, pos in hof if pos in ('OT','G','C')]
dl = [(clean(n), (known(n) if known(n) < 9 else 4), []) for n, pos in hof if pos in ('DE','DT')]
add('hof_ol', 'Hall of Fame offensive lineman', ol)
add('hof_dl', 'Hall of Fame defensive lineman', dl)

# ---- career stat leaders (Wikipedia leader tables, through the 2025 season or mid-2026)
STATS = [
 ('recyds', [(10000,'10,000+ career receiving yards'),(12000,'12,000+ career receiving yards'),(13000,'13,000+ career receiving yards'),(15000,'15,000+ career receiving yards')]),
 ('rushyds',[(10000,'10,000+ career rushing yards'),(12000,'12,000+ career rushing yards')]),
 ('passyds',[(35000,'35,000+ career passing yards'),(40000,'40,000+ career passing yards'),(50000,'50,000+ career passing yards'),(60000,'60,000+ career passing yards')]),
 ('sacks',  [(100,'100+ career sacks'),(125,'125+ career sacks')]),
 ('ints',   [(50,'50+ career interceptions'),(55,'55+ career interceptions')]),
 ('rec',    [(1000,'1,000+ career receptions')]),
 ('passtd', [(200,'200+ career touchdown passes'),(250,'250+ career touchdown passes'),(300,'300+ career touchdown passes')]),
 ('rushtd', [(75,'75+ career rushing touchdowns'),(100,'100+ career rushing touchdowns')]),
 ('rectd',  [(75,'75+ career receiving touchdowns'),(100,'100+ career receiving touchdowns')]),
]
for key, levels in STATS:
    rows = []
    for item in open(os.path.join(DATA, f'st_{key}.txt'), encoding='utf-8').read().strip().split(';'):
        n, v = item.split('|'); rows.append((clean(n), float(v)))
    rows.sort(key=lambda x: -x[1])
    for thr, title in levels:
        sel = [r for r in rows if r[1] >= thr]
        N = len(sel); items = []
        for i, (n, v) in enumerate(sel):
            q = i / max(N, 1)
            rr = 1 if q < .12 else 2 if q < .35 else 3 if q < .6 else 4 if q < .82 else 5
            k = known(n)
            if k < 9: rr = min(rr, max(k, 1)) if k <= 2 else rr
            items.append((n, rr, []))
        add(f'st_{key}_{thr}', title, items)

js = 'const GEN=' + json.dumps(cats, ensure_ascii=False, separators=(',', ':')) + ';\nCATS.push(...GEN);\n'
start = html.index('// ===== GENERATED') if '// ===== GENERATED' in html else None
marker_open, marker_close = '// ===== GENERATED CATEGORIES (build_cats.py)\n', '// ===== END GENERATED\n'
block = marker_open + js + marker_close
if start is not None:
    end = html.index(marker_close) + len(marker_close)
    html = html[:start] + block + html[end:]
else:
    anchor = 'const EXTRA='
    html = html.replace(anchor, block + anchor, 1)
open(HTML, 'w', encoding='utf-8').write(html)

total = sum(len(c['a'].split(';')) for c in cats)
names = {norm(x.split('|')[0]) for c in cats for x in c['a'].split(';')}
print(f'{len(cats)} generated categories, {total} answers, {len(names)} unique names')
for c in cats[:3] + cats[-4:]:
    print(c['id'], c['t'], '|', c['a'][:140])
