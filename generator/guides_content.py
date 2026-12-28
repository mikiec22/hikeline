"""Article text for the Football Guides. Facts come from guides_data.json (nflverse)."""
import json, os
from guides_build import table, team, E

D = json.load(open(os.path.join(os.path.dirname(__file__), 'guides_data.json')))
F = D['f']

def tm(codes, year):
    return ' / '.join(team(c, year) for c in str(codes).split('/'))

def seasons_table(rows, label):
    return table(['Player', 'Season', 'Team', label], [(n, y, tm(t, y), f'{v:,}' if isinstance(v, int) else v) for n, y, t, v in rows])

ARTICLES = []
def A(slug, title, desc, body): ARTICLES.append({'slug': slug, 'title': title, 'desc': desc, 'body': f'<h1>{E(title)}</h1>\n' + body})

# 1 ------------------------------------------------------------------
A('how-hikeline-works', 'How Hikeline Works: Yards, Rarity and Scoring',
  'A complete guide to playing Hikeline, the daily NFL trivia game: the play clock, how rarity turns answers into yards, field goals, streaks and all four game modes.',
  '''<p>Hikeline is a free daily NFL trivia game drawn like a classic 8-bit football game viewed from above the field. Instead of answering multiple-choice questions, you drive the ball down the field by naming real players. Every correct answer gains yards, and the harder the answer, the bigger the gain. This guide explains exactly how a drive works so you can score more often.</p>
<h2>One question per play</h2>
<p>Each play shows a single question, such as "Played wide receiver for the Seahawks" or "Ran for 1,000+ yards in a season since 1999." You have a 35-second play clock to type the name of one player who fits. As you type, Hikeline suggests matching names, so spelling is forgiving: last names, common nicknames and small typos are usually accepted. You get three guesses per play before it is ruled no gain.</p>
<h2>Rarity decides your yards</h2>
<p>Every possible answer has a rarity tier, and the tier sets how many yards the play gains:</p>
<ul>
<li><b>Common</b> (3 to 6 yards): the stars everyone names first.</li>
<li><b>Uncommon</b> (8 to 14 yards): solid starters and well-known role players.</li>
<li><b>Rare</b> (16 to 28 yards): players a casual fan has to think about.</li>
<li><b>Epic</b> (30 to 48 yards): deep cuts from a team's history.</li>
<li><b>Legendary</b> (50 to 75 yards): the answers only true ball knowers remember.</li>
</ul>
<p>Rarity is based on how famous a player is overall and how long they spent with the team or group in the question. A Hall of Famer who played one season somewhere is often worth more yards for that team than a longtime fan favorite. That is the core strategy of Hikeline: the obvious answer keeps your drive alive, but the forgotten answer wins the game.</p>
<h2>Scoring: touchdowns and field goals</h2>
<p>Every Daily drive starts at your own 25-yard line, 75 yards from the end zone. Reaching the end zone scores a touchdown worth 7 points, and the ball is placed back at the 25 for a new drive if you still have plays left. If your seven plays run out and the ball is at or past the opponent's 35, you kick a field goal for 3 points. A strong day is 14 points or more; most players score between 3 and 10.</p>
<h2>The four games</h2>
<ul>
<li><b>The Daily Drive:</b> seven plays: six broad questions about modern players, then one tougher "ball knower" play at the end. Scores post to the public leaderboard and build your streak.</li>
<li><b>Two-Minute Drill:</b> one big question and two minutes on the clock. Name as many players as you can; every correct answer adds its rarity yards. When time runs out you see everyone you missed.</li>
<li><b>Game Day Drive:</b> on NFL game days, a three-play bonus drive about a real matchup on the schedule, starting at the opponent's 40.</li>
<li><b>BALLKNOWER:</b> seven harder questions covering jersey numbers, colleges, draft history and deep-era rosters.</li>
</ul>
<h2>Tips for bigger drives</h2>
<p>Think about players who moved teams late in their careers, backups who started a handful of games, and stars from before the 2000s. When a question asks about two teams, start with players who were traded mid-season. And keep an eye on the Score to Beat on the kickoff screen: it shows the day's leader, so you know how aggressive you need to be.</p>
<p>A new Daily, Two-Minute Drill and BALLKNOWER game go live every night at midnight Eastern, and the questions are refreshed every week with the latest NFL data.</p>''')

# 2 ------------------------------------------------------------------
r2k = F['rush2000']; r18 = F['rush1800']
A('2000-yard-rushers', 'The 2,000-Yard Rushing Club Since 1999',
  'Every 2,000-yard rushing season since 1999, plus the near misses in the 1,800-yard range: Adrian Peterson, Jamal Lewis, Derrick Henry, Chris Johnson and Saquon Barkley.',
  f'''<p>Running for 2,000 yards in a single regular season is one of the rarest feats in football. It takes durability, a heavy workload and a team willing to lean on the run game for an entire year. Since 1999, only <b>{len(r2k)}</b> players have done it, and no one has done it twice.</p>
{seasons_table(r2k, 'Rush yds')}
<h2>Adrian Peterson's 2012 season</h2>
<p>Peterson's {r2k[0][3]:,} yards for Minnesota in 2012 lead the group. What makes the season remarkable is the timing: it came the year after he tore his ACL and MCL, and he carried a passing offense that ranked near the bottom of the league. Defenses knew the ball was going to Peterson and still could not stop him.</p>
<h2>Two Titans in the club</h2>
<p>Tennessee is the only franchise with two different 2,000-yard rushers since 1999. Chris Johnson reached {r2k[3][3]:,} in 2009 with breakaway speed, while Derrick Henry got to {r2k[2][3]:,} in 2020 with sheer power, often getting stronger as games went on. Henry came close again in 2024 with Baltimore, finishing with {[x for x in r18 if x[0]=='Derrick Henry' and x[1]==2024][0][3]:,} yards.</p>
<h2>Saquon Barkley and the newest member</h2>
<p>Saquon Barkley joined the club in his first season in Philadelphia in 2024 with {r2k[4][3]:,} yards. Jamal Lewis' {r2k[1][3]:,} yards for Baltimore in 2003 remain one of the great workhorse seasons of the era.</p>
<h2>The 1,800-yard near misses</h2>
<p>Just below the club sits a group of seasons between 1,800 and 2,000 yards. These are the answers that separate casual fans from real ball knowers in Hikeline's season-feat questions.</p>
{seasons_table([x for x in r18 if x[3] < 2000], 'Rush yds')}
<p>LaDainian Tomlinson's 2006 season deserves a special mention: alongside his rushing yards he scored a then-record number of touchdowns and won MVP. Shaun Alexander (2005) and Tiki Barber (2005) both topped 1,850 in the same year.</p>''')

# 3 ------------------------------------------------------------------
p5k = F['pass5000']
from collections import Counter
pc = Counter(x[0] for x in p5k)
A('5000-yard-passers', 'Every 5,000-Yard Passing Season Since 1999',
  'The complete list of quarterbacks who threw for 5,000 yards in a season since 1999, led by Peyton Manning and Drew Brees, plus who did it most often.',
  f'''<p>Throwing for 5,000 yards used to be almost unthinkable. Since 1999 it has happened <b>{len(p5k)}</b> times, and one quarterback accounts for more than a third of those seasons. Here is every 5,000-yard passing season in the nflverse era.</p>
{seasons_table(p5k, 'Pass yds')}
<h2>Drew Brees owns this list</h2>
<p>Drew Brees reached 5,000 yards <b>{pc["Drew Brees"]}</b> times with New Orleans, more than twice as often as anyone else. His {[x for x in p5k if x[0]=="Drew Brees" and x[1]==2011][0][3]:,} yards in 2011 sit just one yard behind the top mark on this list. Brees thrived in a precise, short-passing system that let him complete passes at a historic rate year after year.</p>
<h2>Peyton Manning's 2013 record season</h2>
<p>Peyton Manning's {p5k[0][3]:,} yards for Denver in 2013 lead the list. That season he also threw 55 touchdown passes and opened the year with a seven-touchdown game against Baltimore.</p>
<h2>Brady at 44</h2>
<p>Tom Brady appears twice: {[x for x in p5k if x[0]=="Tom Brady" and x[1]==2011][0][3]:,} yards with New England in 2011, and {[x for x in p5k if x[0]=="Tom Brady" and x[1]==2021][0][3]:,} with Tampa Bay in 2021, a season he played at age 44.</p>
<h2>The surprises</h2>
<p>Not every name here is a Hall of Famer. Jameis Winston threw for {[x for x in p5k if x[0]=="Jameis Winston"][0][3]:,} yards in 2019, a season also famous for its interception total. Matthew Stafford reached 5,000 with Detroit in 2011, and Justin Herbert did it in only his second season. Patrick Mahomes has done it twice, including his first year as a starter in 2018.</p>
<p>Questions like "Threw for 5,000+ yards in a season" show up in Hikeline's Daily and Two-Minute Drill. Brees is the common answer; Winston, Stafford and Herbert gain far more yards.</p>''')

# 4 ------------------------------------------------------------------
by = F['rush1000_by_year']; most = F['rush1000_most']
peak = max(by, key=lambda x: x[1]); low = min([b for b in by if b[0] < 2026], key=lambda x: x[1])
A('1000-yard-rushing-seasons', '1,000-Yard Rushing Seasons: How Many Happen Each Year?',
  'How common is a 1,000-yard rushing season? Every year since 1999 counted, plus the running backs who did it most often, led by Frank Gore.',
  f'''<p>The 1,000-yard season is the classic benchmark for a running back. Since 1999 there have been <b>{F["rush1000_count"]}</b> of them, an average of roughly fifteen per season. But that number has moved a lot as the league has changed.</p>
<h2>1,000-yard rushers by season</h2>
{table(['Season', '1,000-yard rushers'], [(y, n) for y, n in by])}
<p>The peak years were {", ".join(str(y) for y, n in by if n == peak[1])}, with {peak[1]} players each. The low point came in {", ".join(str(y) for y, n in by if n == low[1] and y < 2026)}, with only {low[1]}. The dip in the late 2010s reflects the rise of running back committees, where two or three backs split carries and nobody piles up a full season of yards. The 2026 figure only counts the season so far.</p>
<h2>Most 1,000-yard seasons since 1999</h2>
{table(['Player', '1,000-yard seasons'], most)}
<p>Frank Gore leads with {most[0][1]}, a testament to one of the longest careers ever at a position known for short ones. Adrian Peterson, LaDainian Tomlinson and Steven Jackson each reached eight. Derrick Henry has seven and is still adding to his total.</p>
<p>Because there are so many 1,000-yard rushers, Hikeline usually asks about them by team ("Had a 1,000-yard rushing season for the Cowboys") or with higher thresholds. Team versions are a great place to score big with forgotten one-year starters.</p>''')

# 5 ------------------------------------------------------------------
te = F['te1000']; tem = F['te1000_most']
A('tight-ends-1000-yards', 'Tight Ends With 1,000-Yard Seasons',
  'Every big receiving season by a tight end since 1999: Travis Kelce leads with seven 1,000-yard years, ahead of Gronkowski, Gonzalez, Kittle and Witten.',
  f'''<p>A 1,000-yard receiving season is a big achievement for a wide receiver. For a tight end, who also has to block, it marks a true weapon. Since 1999, tight ends have reached 1,000 receiving yards <b>{len(te)}</b> times.</p>
<h2>The biggest tight end seasons</h2>
{seasons_table(te[:15], 'Rec yds')}
<h2>Who did it most often</h2>
{table(['Tight end', '1,000-yard seasons'], tem)}
<p>Travis Kelce stands alone with {tem[0][1]} seasons, including the top season on the list at {te[0][3]:,} yards in 2020. Kelce's run of consecutive 1,000-yard years with Kansas City redefined what teams expect from the position.</p>
<p>Rob Gronkowski's {[x for x in te if x[0]=="Rob Gronkowski" and x[1]==2011][0][3]:,} yards in 2011 came with a then-record 17 receiving touchdowns for a tight end. George Kittle broke out in 2018, and Mark Andrews' 2021 season made him Baltimore's top target by a wide margin. More recently, Trey McBride and Brock Bowers have added their names.</p>
<p>Tony Gonzalez and Jason Witten each have four 1,000-yard seasons, impressive given how long both played at a high level. Gonzalez retired as the all-time leader in receptions and yards for a tight end.</p>''')

# 6 ------------------------------------------------------------------
g2 = F['rush200_games']; g2m = F['rush200_most']
A('200-yard-rushing-games', '200-Yard Rushing Games: The Biggest Days Since 1999',
  'There have been just over 100 200-yard rushing games since 1999. See the biggest ones, led by Adrian Peterson\'s 296 yards, and who has the most.',
  f'''<p>A 100-yard game is a good day for a running back. A 200-yard game is a historic one. Since 1999 there have been <b>{F["rush200_count"]}</b> games where a player ran for 200 or more yards, counting the playoffs.</p>
<h2>The top 20 rushing games</h2>
{table(['Player', 'Season', 'Week', 'Team', 'Opponent', 'Rush yds'], [(n, y, w, team(t, y), team(o, y), v) for n, y, w, st, t, o, v in g2[:20]])}
<h2>Adrian Peterson's 296</h2>
<p>Peterson set the NFL single-game record with {g2[0][6]} yards as a rookie in 2007, against the Chargers. It came only weeks after he had already run for over 200 yards against Chicago, making him one of the few players with two 200-yard games in his first season.</p>
<h2>Most 200-yard games since 1999</h2>
{table(['Player', '200-yard games'], g2m)}
<p>Derrick Henry leads with {g2m[0][1]}. His size and the way he wore defenses down made him especially dangerous late in games, and several of his biggest days came in December. Adrian Peterson has six and Tiki Barber has five, including {[x for x in g2 if x[0]=="Tiki Barber" and x[1]==2006][0][6]} yards in a must-win 2006 finale against Washington.</p>
<p>Jerome Harrison's {[x for x in g2 if x[0]=="Jerome Harrison"][0][6]} yards for Cleveland in 2009 is a great example of a legendary Hikeline answer: a backup who had one unforgettable afternoon.</p>''')

# 7 ------------------------------------------------------------------
p5 = F['pass6td']; p5m = F['pass5td_most']
A('five-touchdown-passing-games', 'Five-Touchdown Passing Games: Who Has the Most?',
  'Quarterbacks have thrown five or more touchdown passes in a game 142 times since 1999. Here are the leaders and every six- and seven-touchdown game.',
  f'''<p>Five touchdown passes in one game is a performance most quarterbacks never reach. Since 1999, it has happened <b>{F["pass5td_count"]}</b> times, counting the playoffs.</p>
<h2>Most five-touchdown games</h2>
{table(['Quarterback', '5+ TD games'], p5m)}
<p>Drew Brees leads with {p5m[0][1]}, with Peyton Manning and Tom Brady close behind. Patrick Mahomes is climbing quickly, and Lamar Jackson's six show how dangerous he is as a passer, not only as a runner.</p>
<h2>Every six- and seven-touchdown game</h2>
{table(['Quarterback', 'Season', 'Week', 'Team', 'Opponent', 'TD', 'Yds'], [(n, y, w if st == 'REG' else 'Playoffs', team(t, y), team(o, y), td, yd) for n, y, w, st, t, o, td, yd in p5])}
<p>Three quarterbacks reached seven touchdowns: Drew Brees against the Giants in 2015, Peyton Manning in the 2013 season opener against Baltimore, and Nick Foles against Oakland in 2013. Foles is the ultimate deep-cut answer, a backup at the time who later won Super Bowl MVP.</p>
<p>Some of the six-touchdown games came from unexpected names. Matt Flynn threw six for Green Bay in a 2011 finale while Aaron Rodgers rested, and Mitchell Trubisky threw six against Tampa Bay in 2018. Tom Brady's six against Denver came in the playoffs, a postseason performance few quarterbacks have matched.</p>''')

# 8 ------------------------------------------------------------------
sk = F['sacks16']
A('16-sack-seasons', '16-Sack Seasons: The Best Pass Rushing Years Since 1999',
  'Every 16-sack season since 1999, from Myles Garrett and T.J. Watt to Michael Strahan, Jared Allen and J.J. Watt.',
  f'''<p>Sixteen sacks in a season puts a pass rusher among the very best of his era. Since 1999, edge rushers and defensive tackles have reached that mark <b>{len(sk)}</b> times.</p>
{table(['Player', 'Season', 'Team', 'Sacks'], [(n, y, tm(t, y), s) for n, y, t, s in sk])}
<h2>The top of the list</h2>
<p>Myles Garrett's {sk[0][3]} sacks for Cleveland in 2025 top the list. Michael Strahan's 22.5 in 2001 stood as the official single-season record for two decades before T.J. Watt matched it in 2021. Jared Allen and Justin Houston each came within half a sack with 22.</p>
<h2>J.J. Watt and Aaron Donald</h2>
<p>J.J. Watt appears three times, including two 20.5-sack seasons in 2012 and 2014, both of which earned him Defensive Player of the Year. Aaron Donald's 20.5 sacks in 2018 are remarkable for an interior defensive lineman, who usually has to beat double teams to reach the quarterback.</p>
<h2>Repeat performers</h2>
<p>DeMarcus Ware, Robert Quinn, Chandler Jones, Trey Hendrickson and T.J. Watt all reached 16 sacks more than once. Quinn's two seasons came eight years apart with two different teams, a great Hikeline answer for "Had 16+ sacks in a season."</p>
<p>Note that sacks are counted from nflverse player statistics, which record half sacks when two players share a takedown.</p>''')

# 9 ------------------------------------------------------------------
tdq = D['td']
A('quarterbacks-most-touchdown-targets', 'Which Quarterbacks Threw TDs to the Most Different Players?',
  'Tom Brady threw touchdown passes to 98 different players since 1999. See which other quarterbacks spread the ball around the most.',
  f'''<p>Great quarterbacks make everyone around them better, and one way to see that is to count how many different players caught a touchdown pass from them. Since 1999, counting the playoffs, Tom Brady leads by a wide margin.</p>
{table(['Quarterback', 'Different TD receivers', 'Total TD passes'], [(n, a, b) for n, a, b in tdq])}
<h2>Brady's 98</h2>
<p>Brady threw touchdown passes to <b>{tdq[0][1]}</b> different players over a career that spanned two franchises and more than two decades. That list includes Hall of Famers like Randy Moss and Rob Gronkowski, but also backup tight ends, fullbacks and even linebacker Mike Vrabel, who caught goal-line touchdowns as a part-time tight end.</p>
<h2>Joe Flacco and the journeymen</h2>
<p>Joe Flacco ties Drew Brees at {tdq[1][1]} different receivers despite far fewer total touchdown passes. Playing for several teams late in his career gave him many new targets. Ryan Fitzpatrick, who started for nine franchises, ranks high for the same reason.</p>
<h2>Why it makes great trivia</h2>
<p>Questions like "Caught a touchdown pass from Patrick Mahomes" are favorites in Hikeline because everyone knows the stars, but the list always includes surprises: backup tight ends, short-yardage running backs and one-year receivers. Naming those players is how you gain 50 yards on a single play.</p>''')

# 10 -----------------------------------------------------------------
rk = D['rook']
A('rookie-1000-yard-rushers', 'Rookies Who Ran for 1,000 Yards',
  'Every rookie running back with a 1,000-yard season since 1999, led by Ezekiel Elliott, Alfred Morris and Edgerrin James.',
  f'''<p>Most rookies need time to adjust to NFL speed. A few running backs arrive ready to carry an offense. Since 1999, <b>{len(rk)}</b> rookies have run for 1,000 or more yards in the regular season.</p>
{seasons_table(rk, 'Rush yds')}
<h2>Ezekiel Elliott's rookie year</h2>
<p>Ezekiel Elliott's {rk[0][3]:,} yards for Dallas in 2016 lead the list. Running behind one of the best offensive lines of the era, he led the entire league in rushing as a rookie.</p>
<h2>The late-round surprises</h2>
<p>Not every rookie star was a first-round pick. Alfred Morris was a sixth-round pick when he ran for {rk[1][3]:,} yards in 2012, and Phillip Lindsay went undrafted before topping 1,000 yards for Denver in 2018. Mike Anderson, a sixth-round pick, ran for 1,500 yards for Denver in 2000. Denver and Tampa Bay appear on this list four times each, more than any other teams.</p>
<h2>The Hall of Fame names</h2>
<p>Hall of Famers Edgerrin James and LaDainian Tomlinson both started their careers with 1,000-yard rookie seasons, and so did Adrian Peterson, who finished his career among the top rushers in NFL history. Saquon Barkley, Jonathan Taylor and Josh Jacobs did it more recently.</p>''')

# 11 -----------------------------------------------------------------
P = D['pairs']
def pc_(k): return P[k]['n']
A('rivalry-crossovers', 'Players Who Played for Both Sides of NFL Rivalries',
  'How many players have played for both teams in the NFL\'s biggest rivalries? Bears–Packers, Cowboys–Eagles, Ravens–Steelers and more, with famous examples.',
  f'''<p>Rivalries are built on loyalty, but plenty of players have worn both uniforms. Using full franchise rosters, here is how many players have played for both teams in some of the NFL's best-known rivalries.</p>
{table(['Rivalry', 'Players on both teams'], [('Bears and Packers', pc_('GB-CHI')), ('Patriots and Jets', pc_('NE-NYJ')), ('Bills and Patriots', pc_('BUF-NE')), ('Chiefs and Raiders', pc_('KC-LV')), ('49ers and Seahawks', pc_('SF-SEA')), ('Broncos and Chiefs', pc_('DEN-KC')), ('Bears and Vikings', pc_('CHI-MIN')), ('Cowboys and Giants', pc_('DAL-NYG')), ('Cowboys and Eagles', pc_('DAL-PHI')), ('Packers and Vikings', pc_('GB-MIN')), ('Ravens and Steelers', pc_('PIT-BAL'))])}
<h2>Bears and Packers</h2>
<p>The NFL's oldest rivalry is tied with Patriots–Jets for the most crossovers on this list, partly because both franchises date back to the league's early years. Recent examples include Julius Peppers, Jimmy Graham, Josh Sitton, Ha Ha Clinton-Dix and Marcedes Lewis, and Jim McMahon won Super Bowls with both teams.</p>
<h2>Packers and Vikings</h2>
<p>No crossover caused more drama than Brett Favre leaving Green Bay and eventually leading Minnesota to the NFC Championship Game in 2009. Darren Sharper, Greg Jennings, Za'Darius Smith and Aaron Jones also played for both.</p>
<h2>Cowboys and Eagles</h2>
<p>Terrell Owens, DeMarco Murray, Randall Cunningham and Herschel Walker all played for both sides of this NFC East rivalry. Murray's move came right after he led the league in rushing for Dallas in 2014.</p>
<h2>Ravens and Steelers</h2>
<p>With only {pc_('PIT-BAL')} crossovers, the Ravens and Steelers have the fewest on this list, which fits one of the league's most bitter rivalries. Rod Woodson, Kordell Stewart, Mike Wallace and Patrick Queen are among those who switched sides.</p>
<h2>Patriots and Jets</h2>
<p>Curtis Martin, Darrelle Revis, Ty Law and Vinny Testaverde all played for both, and Revis even went from the Jets to the Patriots and back again.</p>
<p>"Played for both" questions appear in Hikeline's Daily and in every Game Day Drive. The famous names keep your drive moving, but forgotten backups and special teamers gain the most yards.</p>''')

# 12 -----------------------------------------------------------------
QB = [("2010", "1", "STL", "Sam Bradford", "Oklahoma"), ("2010", "25", "DEN", "Tim Tebow", "Florida"), ("2011", "1", "CAR", "Cam Newton", "Auburn"), ("2011", "8", "TEN", "Jake Locker", "Washington"), ("2011", "10", "JAX", "Blaine Gabbert", "Missouri"), ("2011", "12", "MIN", "Christian Ponder", "Florida St."), ("2012", "1", "IND", "Andrew Luck", "Stanford"), ("2012", "2", "WAS", "Robert Griffin III", "Baylor"), ("2012", "8", "MIA", "Ryan Tannehill", "Texas A&M"), ("2012", "22", "CLE", "Brandon Weeden", "Oklahoma St."), ("2013", "16", "BUF", "EJ Manuel", "Florida St."), ("2014", "3", "JAX", "Blake Bortles", "Central Florida"), ("2014", "22", "CLE", "Johnny Manziel", "Texas A&M"), ("2014", "32", "MIN", "Teddy Bridgewater", "Louisville"), ("2015", "1", "TAM", "Jameis Winston", "Florida St."), ("2015", "2", "TEN", "Marcus Mariota", "Oregon"), ("2016", "1", "LAR", "Jared Goff", "California"), ("2016", "2", "PHI", "Carson Wentz", "North Dakota St."), ("2016", "26", "DEN", "Paxton Lynch", "Memphis"), ("2017", "2", "CHI", "Mitchell Trubisky", "North Carolina"), ("2017", "10", "KAN", "Patrick Mahomes", "Texas Tech"), ("2017", "12", "HOU", "Deshaun Watson", "Clemson"), ("2018", "1", "CLE", "Baker Mayfield", "Oklahoma"), ("2018", "3", "NYJ", "Sam Darnold", "USC"), ("2018", "7", "BUF", "Josh Allen", "Wyoming"), ("2018", "10", "ARI", "Josh Rosen", "UCLA"), ("2018", "32", "BAL", "Lamar Jackson", "Louisville"), ("2019", "1", "ARI", "Kyler Murray", "Oklahoma"), ("2019", "6", "NYG", "Daniel Jones", "Duke"), ("2019", "15", "WAS", "Dwayne Haskins", "Ohio St."), ("2020", "1", "CIN", "Joe Burrow", "LSU"), ("2020", "5", "MIA", "Tua Tagovailoa", "Alabama"), ("2020", "6", "LAC", "Justin Herbert", "Oregon"), ("2020", "26", "GNB", "Jordan Love", "Utah St."), ("2021", "1", "JAX", "Trevor Lawrence", "Clemson"), ("2021", "2", "NYJ", "Zach Wilson", "BYU"), ("2021", "3", "SFO", "Trey Lance", "North Dakota St."), ("2021", "11", "CHI", "Justin Fields", "Ohio St."), ("2021", "15", "NWE", "Mac Jones", "Alabama"), ("2022", "20", "PIT", "Kenny Pickett", "Pittsburgh"), ("2023", "1", "CAR", "Bryce Young", "Alabama"), ("2023", "2", "HOU", "C.J. Stroud", "Ohio St."), ("2023", "4", "IND", "Anthony Richardson", "Florida"), ("2024", "1", "CHI", "Caleb Williams", "USC"), ("2024", "2", "WAS", "Jayden Daniels", "LSU"), ("2024", "3", "NWE", "Drake Maye", "North Carolina"), ("2024", "8", "ATL", "Michael Penix", "Washington"), ("2024", "10", "MIN", "J.J. McCarthy", "Michigan"), ("2024", "12", "DEN", "Bo Nix", "Oregon"), ("2025", "1", "TEN", "Cam Ward", "Miami (FL)"), ("2025", "25", "NYG", "Jaxson Dart", "Mississippi"), ("2026", "1", "LVR", "Fernando Mendoza", "Indiana"), ("2026", "13", "LAR", "Ty Simpson", "Alabama")]
DC = {'STL': 'LA', 'TAM': 'TB', 'KAN': 'KC', 'GNB': 'GB', 'SFO': 'SF', 'NWE': 'NE', 'LVR': 'LV', 'LAR': 'LA', 'NOR': 'NO'}
n1 = sum(1 for q in QB if q[1] == '1')
A('first-round-quarterbacks', 'Every First-Round Quarterback Since 2010',
  'All 53 quarterbacks taken in the first round of the NFL Draft from 2010 to 2026, from Sam Bradford to Fernando Mendoza, and what the list says about drafting QBs.',
  f'''<p>No position gets more attention on draft night than quarterback. From 2010 through 2026, NFL teams used <b>{len(QB)}</b> first-round picks on quarterbacks, and <b>{n1}</b> of them went first overall.</p>
{table(['Draft', 'Pick', 'Team', 'Quarterback', 'College'], [(y, p, team(DC.get(t, t), int(y)), n, c) for y, p, t, n, c in QB])}
<h2>Number one picks</h2>
<p>The first overall picks on this list include Cam Newton, Andrew Luck, Joe Burrow, Trevor Lawrence, Caleb Williams and, in 2026, Indiana's Fernando Mendoza, who went to the Raiders. The results vary widely: Newton and Burrow led teams to the Super Bowl, while others struggled to hold on to the starting job.</p>
<h2>Value outside the top ten</h2>
<p>Some of the best quarterbacks of the era were not top-five picks. Patrick Mahomes went 10th in 2017 and Josh Allen 7th in 2018. Lamar Jackson was the 32nd and final pick of the first round in 2018 and went on to win multiple MVP awards. Jordan Love, taken 26th in 2020, became Green Bay's starter after sitting behind Aaron Rodgers.</p>
<h2>The 2018 and 2024 classes</h2>
<p>Five quarterbacks went in the first round in 2018, and several became long-term starters. The 2024 class had six first-round quarterbacks, the most in this period, with Caleb Williams, Jayden Daniels and Drake Maye going in the first three picks.</p>
<h2>Colleges that produce first-round QBs</h2>
<p>Alabama has produced the most first-round quarterbacks in this span, including Tua Tagovailoa, Mac Jones, Bryce Young and Ty Simpson. Oklahoma had three first overall picks: Sam Bradford, Baker Mayfield and Kyler Murray.</p>''')
