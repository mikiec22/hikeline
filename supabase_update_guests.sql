-- Run this once in Supabase SQL Editor (adds guest players + game tracking). Also turn on Authentication > Sign In / Providers > Allow anonymous sign-ins.
-- 5) Guest players + game tracking (run once)
alter table public.profiles add column if not exists is_guest boolean not null default false;

-- Guests (anonymous sign-ins) get an automatic name like Guest_48213
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
declare uname text;
begin
  if new.is_anonymous then
    loop
      uname := 'Guest_' || lpad(floor(random() * 100000)::int::text, 5, '0');
      exit when not exists (select 1 from public.profiles where lower(username) = lower(uname));
    end loop;
    insert into public.profiles (id, username, is_guest) values (new.id, uname, true);
  else
    insert into public.profiles (id, username) values (new.id, new.raw_user_meta_data->>'username');
  end if;
  return new;
end; $$;

drop view if exists public.leaderboard_alltime;
create view public.leaderboard_alltime with (security_invoker = true) as
  select p.username, p.is_guest, s.mode, sum(s.points)::int as total_points, sum(s.yards)::int as total_yards,
         count(*)::int as games, sum(s.tds)::int as total_tds
  from public.scores s join public.profiles p on p.id = s.user_id
  group by p.username, p.is_guest, s.mode;
grant select on public.leaderboard_alltime to anon, authenticated;

-- Anonymous game events (no names or emails). Players can add rows but never read them.
create table if not exists public.plays (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  game_day date not null,
  mode text not null check (mode in ('daily','bk')),
  event text not null check (event in ('visit','start','finish')),
  points int check (points between 0 and 70),
  device text check (char_length(device) <= 12)
);
alter table public.plays enable row level security;
drop policy if exists "anyone can log a play" on public.plays;
create policy "anyone can log a play" on public.plays for insert with check (true);
grant insert on public.plays to anon, authenticated;

-- Your stats page: open Table Editor > daily_stats (only you can see it)
create or replace view public.daily_stats as
  select game_day,
         count(*) filter (where event = 'visit')                     as visits,
         count(*) filter (where event = 'start' and mode = 'daily')  as daily_started,
         count(*) filter (where event = 'finish' and mode = 'daily') as daily_finished,
         count(*) filter (where event = 'start' and mode = 'bk')     as bk_started,
         count(*) filter (where event = 'finish' and mode = 'bk')    as bk_finished,
         round(avg(points) filter (where event = 'finish' and mode = 'daily'), 1) as daily_avg_points,
         count(*) filter (where event = 'visit' and device = 'phone') as phone_visits
  from public.plays group by game_day order by game_day desc;
revoke all on public.daily_stats from anon, authenticated;
