-- Hoppy Tracker - Supabase schema (Phase 1)
-- Run this once in the Supabase SQL Editor (Dashboard > SQL Editor > New query).
-- Safe to re-run: tables use IF NOT EXISTS, policies are dropped first.

create table if not exists public.processes (
  id text primary key,
  user_id uuid not null references auth.users (id) on delete cascade,
  company text not null,
  role text not null default '',
  stage text not null default 'prepared'
    check (stage in ('prepared','applied','interview','next','offer','closed','notstarted')),
  step integer not null default 0,
  status text not null default '',
  date text not null default '',
  next text not null default '',
  note text not null default '',
  recruiter text not null default '',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.events (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  process_id text not null references public.processes (id) on delete cascade,
  date text not null default '',
  text text not null default '',
  position integer not null default 0,
  created_at timestamptz not null default now()
);

create index if not exists processes_user_idx on public.processes (user_id);
create index if not exists events_user_idx on public.events (user_id);
create index if not exists events_process_idx on public.events (process_id, position);

alter table public.processes enable row level security;
alter table public.events enable row level security;

drop policy if exists "own processes select" on public.processes;
drop policy if exists "own processes insert" on public.processes;
drop policy if exists "own processes update" on public.processes;
drop policy if exists "own processes delete" on public.processes;
create policy "own processes select" on public.processes
  for select using (auth.uid() = user_id);
create policy "own processes insert" on public.processes
  for insert with check (auth.uid() = user_id);
create policy "own processes update" on public.processes
  for update using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own processes delete" on public.processes
  for delete using (auth.uid() = user_id);

drop policy if exists "own events select" on public.events;
drop policy if exists "own events insert" on public.events;
drop policy if exists "own events update" on public.events;
drop policy if exists "own events delete" on public.events;
create policy "own events select" on public.events
  for select using (auth.uid() = user_id);
create policy "own events insert" on public.events
  for insert with check (auth.uid() = user_id);
create policy "own events update" on public.events
  for update using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own events delete" on public.events
  for delete using (auth.uid() = user_id);

-- Table privileges (RLS above limits rows per user; these grants let the
-- anon/authenticated roles use the tables at all)
grant select, insert, update, delete on public.processes to anon, authenticated;
grant select, insert, update, delete on public.events to anon, authenticated;
