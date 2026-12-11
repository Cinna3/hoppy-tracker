-- Hoppy Tracker: Web Push subscriptions (Phase 2)
-- Run once in the SQL Editor after schema.sql / schema-simple.sql.
-- Each row is one browser/device subscription belonging to one user.
-- Row Level Security: users can only see/manage their own subscriptions;
-- the remind Edge Function uses the service role to read/send to all.

create table if not exists public.subscriptions (
  id text primary key,
  user_id uuid not null references auth.users (id) on delete cascade,
  endpoint text not null,
  p256dh text not null,
  auth text not null,
  updated_at timestamptz not null default now()
);

create index if not exists subscriptions_user_idx on public.subscriptions (user_id);

alter table public.subscriptions enable row level security;

grant select, insert, update, delete on public.subscriptions to anon, authenticated;

drop policy if exists "own subscriptions select" on public.subscriptions;
drop policy if exists "own subscriptions insert" on public.subscriptions;
drop policy if exists "own subscriptions update" on public.subscriptions;
drop policy if exists "own subscriptions delete" on public.subscriptions;
create policy "own subscriptions select" on public.subscriptions
  for select using (auth.uid() = user_id);
create policy "own subscriptions insert" on public.subscriptions
  for insert with check (auth.uid() = user_id);
create policy "own subscriptions update" on public.subscriptions
  for update using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own subscriptions delete" on public.subscriptions
  for delete using (auth.uid() = user_id);
