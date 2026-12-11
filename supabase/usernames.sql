-- Hoppy Tracker: app username -> email lookup (for the standalone login page)
-- Run once in the Supabase SQL Editor. Lets users sign in with their app
-- username instead of their email. The app keeps the username itself in
-- auth user_metadata (header display) and mirrors it here (login lookup).
-- SECURITY NOTE: this table is readable with the public anon key by design
-- (lookup must work before login), so username-to-email pairs are
-- enumerable by anyone holding the anon key. Only run this if you accept
-- that tradeoff for your usernames; emails on their own stay protected
-- by Row Level Security on all other tables.

create table if not exists public.profiles (
  username text primary key,
  email text not null,
  user_id uuid not null unique references auth.users (id) on delete cascade,
  updated_at timestamptz not null default now()
);

alter table public.profiles enable row level security;

grant select on public.profiles to anon, authenticated;
grant insert, update, delete on public.profiles to authenticated;

drop policy if exists "profiles public read" on public.profiles;
drop policy if exists "own profile insert" on public.profiles;
drop policy if exists "own profile update" on public.profiles;
drop policy if exists "own profile delete" on public.profiles;
create policy "profiles public read" on public.profiles
  for select using (true);
create policy "own profile insert" on public.profiles
  for insert with check (auth.uid() = user_id);
create policy "own profile update" on public.profiles
  for update using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own profile delete" on public.profiles
  for delete using (auth.uid() = user_id);

-- Backfill from existing users who already picked a username.
insert into public.profiles (username, email, user_id, updated_at)
select lower(u.raw_user_meta_data ->> 'username'), u.email, u.id, now()
from auth.users u
where u.raw_user_meta_data ->> 'username' is not null
on conflict (username) do update
  set email = excluded.email, user_id = excluded.user_id, updated_at = now();
