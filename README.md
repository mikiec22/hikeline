# Hikeline: project files

- `index.html`: the whole game. Upload this one file to your website.
- `generator/hikeline_gen.py`: builds thousands of questions and writes them into index.html.
- `build_cats.py`: rebuilds the hand-collected team/roster/stat questions from `data/`.
- `data/`: the collected lists (QB starters, first-round picks, rosters, Hall of Fame, career leaders).

## Thousands of questions (nflverse) — already built in
The current index.html already contains 5,384 generated questions from nflverse (rosters 1920–2026, draft 1980–2026).
To refresh them (e.g. weekly in season):
1. From the nflverse-data releases on GitHub, download `draft_picks.csv` and the `roster_YYYY.csv` files
   (every season you want) into one folder, e.g. `nflverse/`. Check the nflverse license before commercial use.
2. For stat questions (season/game feats, "caught a pass from", draft classes, combine), also download into a folder `stats/`:
   `stats_player_week_YYYY.csv` → `stats/week/w_YYYY.csv`, `play_by_play_YYYY.csv.gz` → `stats/pbp/pbp_YYYY.csv.gz` (1999 to now), and `combine.csv` (see `generator/stats_gen.py`).
3. Run:  `python3 generator/hikeline_gen.py --nflverse nflverse --boost data --stats stats --html index.html`
3. Upload the new `index.html`. The daily rotation adjusts itself to the new question count.

Useful options: `--min 5 --max 400` (answer-count limits), `--dry` (preview counts only), `--out questions.json`.

## Refresh with the current lists only
`python3 build_cats.py` then `python3 generator/hikeline_gen.py --local data --html index.html`

## Modes
- DAILY: 5 easy + 2 medium questions (easy first). BALLKNOWER: 7 hard questions. Link straight to it with `#ballknower`.
- Difficulty is decided in index.html by `difficulty()` (question type, era, position, number of well-known answers).
  Edit the `EASYC` list there to move hand-made questions between easy and medium.

## Accounts + leaderboard (Supabase, free tier)
1. Create a free project at supabase.com.
2. Dashboard > SQL Editor > New query: paste `supabase_setup.sql`, Run.
3. Project Settings > API: copy the Project URL and the anon public key into the two lines near
   "ACCOUNTS + LEADERBOARD" in index.html (`SUPABASE_URL`, `SUPABASE_ANON_KEY`).
4. Authentication > URL Configuration: set Site URL to your website address.
5. Upload index.html. Players can now create accounts; scores post automatically after each game.
Until step 3 is done, the game shows "coming soon" and keeps stats on the device.
Note: scores are submitted by the browser, so a determined cheater could fake one; a server-side check
(Supabase Edge Function) can be added later.


## Game Day schedule
Game Day mode reads the upcoming NFL schedule. Refresh it with nflverse `schedules/games.csv`:
`python3 generator/schedule.py games.csv index.html`

## Football Guides
Static articles in guides/ are built by `python3 -c "import sys;sys.path.insert(0,'generator');import guides_build,guides_content;guides_build.build(guides_content.ARTICLES)"` from generator/guides_content.py + guides_data.json. Also writes sitemap.xml and robots.txt.
