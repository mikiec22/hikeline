-- Run this once in Supabase SQL Editor: adds the THIS WEEK leaderboard (Monday-Sunday, Eastern time).
create or replace view public.leaderboard_week with (security_invoker = true) as
  select p.username, p.is_guest, s.mode, sum(s.points)::int as total_points, sum(s.yards)::int as total_yards,
         count(*)::int as games, sum(s.tds)::int as total_tds
  from public.scores s join public.profiles p on p.id = s.user_id
  where s.game_day >= date_trunc('week', now() at time zone 'America/New_York')::date
  group by p.username, p.is_guest, s.mode;
grant select on public.leaderboard_week to anon, authenticated;
