-- Hoppy Tracker: Phase 3 columns (documents + follow-up sub-state)
-- Run once in the Supabase SQL Editor. Until this runs, the app keeps
-- documents/follow-ups in local storage only (it detects the missing
-- columns and excludes them from cloud sync instead of failing).
-- Supersedes documents-migration.sql (same documents statement included).
alter table public.processes
  add column if not exists documents jsonb not null default '[]'::jsonb;
alter table public.processes
  add column if not exists followup jsonb;
