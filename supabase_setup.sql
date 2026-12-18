-- Hikeline accounts + leaderboard (Supabase)
-- Run this once in your Supabase project: Dashboard > SQL Editor > New query > paste > Run.

-- 1) Public profile (username) for every account
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  username text not null unique check (username ~ '^[A-Za-z0-9_]{3,20}$'),
  created_at timestamptz not null default now()
);
alter table public.profiles enable row level security;
drop policy if exists "profiles are public" on public.profiles;
create policy "profiles are public" on public.profiles for select using (true);
drop policy if exists "users edit own profile" on public.profiles;
create policy "users edit own profile" on public.profiles for update using (auth.uid() = id);

-- Create the profile automatically when someone signs up (username comes from sign-up metadata)
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (id, username) values (new.id, new.raw_user_meta_data->>'username');
  return new;
end; $$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- 2) One score per player, per mode, per day
create table if not exists public.scores (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  mode text not null check (mode in ('daily','bk')),
  game_day date not null,
  points int not null check (points between 0 and 70),
  yards int not null check (yards between 0 and 700),
  tds int not null check (tds between 0 and 7),
  grid text check (char_length(grid) <= 40),
  created_at timestamptz not null default now(),
  unique (user_id, mode, game_day)
);
alter table public.scores enable row level security;
drop policy if exists "scores are public" on public.scores;
create policy "scores are public" on public.scores for select using (true);
drop policy if exists "post own score for today" on public.scores;
create policy "post own score for today" on public.scores for insert
  with check (auth.uid() = user_id and game_day = (now() at time zone 'America/New_York')::date);
-- no update/delete policies: a posted score can't be changed

-- 3) All-time totals per player and mode
create or replace view public.leaderboard_alltime with (security_invoker = true) as
  select p.username, s.mode, sum(s.points)::int as total_points, sum(s.yards)::int as total_yards,
         count(*)::int as games, sum(s.tds)::int as total_tds
  from public.scores s join public.profiles p on p.id = s.user_id
  group by p.username, s.mode;

-- 4) Table permissions (newer Supabase projects don't grant these automatically)
grant usage on schema public to anon, authenticated;
grant select on public.profiles, public.scores, public.leaderboard_alltime to anon, authenticated;
grant update (username) on public.profiles to authenticated;
grant insert on public.scores to authenticated;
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
create table if not exists public.daily_games (
  game_day date not null,
  mode text not null check (mode in ('daily','bk')),
  ids text[] not null check (array_length(ids, 1) between 1 and 10),
  created_at timestamptz not null default now(),
  primary key (game_day, mode)
);
alter table public.daily_games enable row level security;
drop policy if exists "games are public" on public.daily_games;
create policy "games are public" on public.daily_games for select using (true);
drop policy if exists "first visitor saves today's game" on public.daily_games;
create policy "first visitor saves today's game" on public.daily_games for insert
  with check (game_day = (now() at time zone 'America/New_York')::date);
-- no update/delete: once a day's game is saved it can't be changed
grant select, insert on public.daily_games to anon, authenticated;
create or replace view public.leaderboard_week with (security_invoker = true) as
  select p.username, p.is_guest, s.mode, sum(s.points)::int as total_points, sum(s.yards)::int as total_yards,
         count(*)::int as games, sum(s.tds)::int as total_tds
  from public.scores s join public.profiles p on p.id = s.user_id
  where s.game_day >= date_trunc('week', now() at time zone 'America/New_York')::date
  group by p.username, p.is_guest, s.mode;
grant select on public.leaderboard_week to anon, authenticated;
