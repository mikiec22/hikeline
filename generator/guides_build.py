"""Builds the static Football Guides pages (guides/*.html) from article data below.
Numbers come from nflverse player stats / play-by-play / draft data (see generator/stats_gen.py).
Run:  python3 generator/guides_build.py   (from the repo root)"""
import json, os, html, datetime

PUB = 'ca-pub-3082696040545426'
SITE = 'https://www.hikeline.io'
THROUGH = 'Week 16 of the 2026 season'
SRC = f'Stats from nflverse player stats and play-by-play data, through {THROUGH}. Regular season only unless noted.'

TEAM = {'ARI': 'Arizona Cardinals', 'ATL': 'Atlanta Falcons', 'BAL': 'Baltimore Ravens', 'BUF': 'Buffalo Bills',
        'CAR': 'Carolina Panthers', 'CHI': 'Chicago Bears', 'CIN': 'Cincinnati Bengals', 'CLE': 'Cleveland Browns',
        'DAL': 'Dallas Cowboys', 'DEN': 'Denver Broncos', 'DET': 'Detroit Lions', 'GB': 'Green Bay Packers',
        'HOU': 'Houston Texans', 'IND': 'Indianapolis Colts', 'JAX': 'Jacksonville Jaguars', 'KC': 'Kansas City Chiefs',
        'LA': 'Los Angeles Rams', 'LAC': 'Los Angeles Chargers', 'LV': 'Las Vegas Raiders', 'MIA': 'Miami Dolphins',
        'MIN': 'Minnesota Vikings', 'NE': 'New England Patriots', 'NO': 'New Orleans Saints', 'NYG': 'New York Giants',
        'NYJ': 'New York Jets', 'PHI': 'Philadelphia Eagles', 'PIT': 'Pittsburgh Steelers', 'SEA': 'Seattle Seahawks',
        'SF': 'San Francisco 49ers', 'TB': 'Tampa Bay Buccaneers', 'TEN': 'Tennessee Titans', 'WAS': 'Washington'}

def team(code, year):
    """Team name as it was in that season."""
    if code == 'LAC' and year < 2017: return 'San Diego Chargers'
    if code == 'LV' and year < 2020: return 'Oakland Raiders'
    if code == 'LA' and year < 2016: return 'St. Louis Rams'
    return TEAM.get(code, code)

E = html.escape

def table(head, rows):
    h = ''.join(f'<th>{E(x)}</th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<td>{E(str(c))}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="tw"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

def page(slug, title, desc, body, related):
    rel = ''.join(f'<li><a href="{s}.html">{E(t)}</a></li>' for s, t in related)
    canon = f'{SITE}/guides/{slug}.html' if slug != 'index' else f'{SITE}/guides/'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} · Hikeline</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{SITE}/og.png">
<meta name="google-adsense-account" content="{PUB}">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={PUB}" crossorigin="anonymous"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Barlow:wght@400;600;800&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--night:#0d1b2a;--gold:#ffd43b;--bg:light-dark(#eef1f5,#0a1420);--ink:light-dark(#0d1b2a,#e9eef5);--card:light-dark(#ffffff,#13263a);--muted:light-dark(#566375,#9aa9bb);--line:light-dark(#d6dde6,#22384f)}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.7 Barlow,system-ui,sans-serif}}
.wrap{{max-width:780px;margin:0 auto;padding:0 16px}}
header{{background:var(--night)}}header .wrap{{display:flex;align-items:center;justify-content:space-between;padding-block:14px;gap:12px;flex-wrap:wrap}}
.logo{{font:400 18px 'Press Start 2P',monospace;color:var(--gold);text-shadow:3px 3px 0 #a61e1e;text-decoration:none}}
.play{{font:400 10px 'Press Start 2P',monospace;color:#1a1300;background:var(--gold);padding:12px 14px;border-radius:4px;text-decoration:none}}
article{{background:var(--card);border:2px solid var(--line);border-radius:8px;padding:22px;margin:24px 0}}
h1{{font:800 30px/1.2 Barlow;margin:0 0 6px}}h2{{font-size:22px;margin:28px 0 6px}}
.muted{{color:var(--muted)}}.crumb{{font-size:14px;margin:0 0 10px}}a{{color:inherit}}
.tw{{overflow-x:auto;margin:12px 0}}table{{border-collapse:collapse;width:100%;font-size:15px}}th,td{{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line);white-space:nowrap}}th{{font-weight:800}}
.cta{{display:block;text-align:center;margin:26px 0 6px;padding:16px;background:var(--gold);color:#1a1300;border-radius:8px;text-decoration:none;font:400 12px/1.6 'Press Start 2P',monospace}}
.rel li{{margin:4px 0}}.src{{font-size:14px;color:var(--muted);border-top:1px solid var(--line);padding-top:10px;margin-top:24px}}
footer{{background:var(--night);color:#9fb3c8;font-size:14px}}footer .wrap{{padding-block:20px;display:flex;flex-wrap:wrap;gap:8px 20px;justify-content:space-between}}footer a{{color:var(--gold)}}
</style>
</head>
<body>
<header><div class="wrap"><a class="logo" href="../">HIKELINE</a><a class="play" href="../">PLAY TODAY'S GAME</a></div></header>
<main class="wrap"><article>
<p class="crumb muted"><a href="./">Football Guides</a></p>
{body}
<a class="cta" href="../">TEST YOURSELF: PLAY TODAY'S HIKELINE ›</a>
{f'<h2>More football guides</h2><ul class="rel">{rel}</ul>' if rel else ''}
<p class="src">{E(SRC)}</p>
</article></main>
<footer><div class="wrap"><span>Not affiliated with the NFL or any team.</span><span><a href="./">Guides</a> · <a href="../about.html">About</a> · <a href="../privacy.html">Privacy</a> · <a href="../contact.html">Contact</a></span></div></footer>
</body>
</html>
'''

def build(articles):
    os.makedirs('guides', exist_ok=True)
    for i, a in enumerate(articles):
        rel = [(b['slug'], b['title']) for j, b in enumerate(articles) if j != i][:4] if len(articles) > 1 else []
        rel = [(b['slug'], b['title']) for b in (articles[i + 1:] + articles[:i])][:4]
        open(f"guides/{a['slug']}.html", 'w', encoding='utf-8').write(page(a['slug'], a['title'], a['desc'], a['body'], rel))
    items = ''.join(f'<li><a href="{a["slug"]}.html"><b>{E(a["title"])}</b></a><br><span class="muted">{E(a["desc"])}</span></li>' for a in articles)
    idx = f'''<h1>Football Guides</h1>
<p>Deep dives into NFL history and records from the Hikeline team: the 2,000-yard rushers, 5,000-yard passers, rivalry crossovers, draft classes and more. Every number is pulled from nflverse play-by-play and player data, the same source behind Hikeline's daily trivia questions. Read up, then see how many answers you can name in today's game.</p>
<ul class="rel" style="list-style:none;padding:0;display:grid;gap:14px">{items}</ul>'''
    open('guides/index.html', 'w', encoding='utf-8').write(page('index', 'Football Guides: NFL records, history and trivia', 'NFL records and history explained: 2,000-yard rushers, 5,000-yard passers, rivalry crossovers, draft classes and how Hikeline works.', idx, []))
    # sitemap
    urls = [SITE + '/', SITE + '/guides/', SITE + '/about.html'] + [f"{SITE}/guides/{a['slug']}.html" for a in articles]
    today = datetime.date.today().isoformat()
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls) + '</urlset>\n'
    open('sitemap.xml', 'w').write(sm)
    open('robots.txt', 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    print(f'built {len(articles)} guides + index + sitemap')

if __name__ == '__main__':
    from guides_content import ARTICLES
    build(ARTICLES)
