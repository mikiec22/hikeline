-- Run this once in Supabase SQL Editor: saves each day's questions so they never change mid-day
-- and powers "Yesterday's game".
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
