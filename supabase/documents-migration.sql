-- Hoppy Tracker: documents column migration (Phase 3)
-- Run once in the Supabase SQL Editor. Until this runs, the app keeps
-- documents in local storage only (it detects the missing column and
-- excludes it from cloud sync instead of failing).
alter table public.processes
  add column if not exists documents jsonb not null default '[]'::jsonb;
