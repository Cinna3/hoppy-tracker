-- Hoppy Tracker: run this once in the SQL Editor if the app reports
-- "permission denied for table processes/events".
-- It grants the app roles permission to use the tables; the Row Level
-- Security policies from schema.sql still restrict each user to their
-- own rows only.
grant select, insert, update, delete on public.processes to anon, authenticated;
grant select, insert, update, delete on public.events to anon, authenticated;
