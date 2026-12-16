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
