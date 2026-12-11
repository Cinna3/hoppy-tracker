# Hoppy Tracker - Supabase setup (free tier, ~5 minutes)

This connects the app to your own free Supabase project so data syncs
across devices behind a login. Until it is configured, the app runs in
local-only mode (browser storage) exactly as before.

## Steps

1. Go to https://supabase.com and sign up / sign in
   (the "Continue with GitHub" button works with your Cinna3 account).
2. Click **New project**: name it `hoppy-tracker`, pick a region near
   you, set a database password (save it in your password manager).
   Wait ~1 minute for provisioning.
3. Open **SQL Editor** (left sidebar), paste the whole contents of
   `schema-simple.sql` from this folder, and click **Run**.
   Expected: "Success. No rows returned."
   Note: `schema.sql` is the same script with policy-cleanup lines
   added. Those `drop policy` lines make Supabase show a "destructive
   operations" safety warning (not an error) - the simple version
   avoids it entirely on a fresh project.
4. Go to **Settings > API** (or Project Settings > API Keys).
   Copy these two values:
   - **Project URL** (e.g. `https://abcdefgh.supabase.co`)
   - **anon / publishable key** (the long public key starting with
     `eyJ...` or `sb_publishable_...`)
5. Send those two values to the assistant (or edit `app/config.js`
   yourself with them). The anon key is designed to be public: Row
   Level Security in `schema.sql` means it can only ever access the
   signed-in user's own rows. **Never** share the `service_role` key -
   it bypasses security and does not belong in the app.
6. Optional but recommended: **Authentication > Providers** -
   - Email: pre-enabled. For less friction during testing, turn OFF
     "Confirm email" (Authentication > Providers > Email) so sign-up
     logs you in immediately. Turn it back on later if you open the
     app to the public.
   - GitHub: enable with your GitHub OAuth app (one-time GitHub-side
     setup). The app's "Continue with GitHub" button uses it.
   - Google: optional; requires a Google Cloud OAuth client - skip
     unless you want it.

## First sign-in behavior

- If your cloud tables are empty, the app uploads your current local
  data on first sign-in (including the demo seed if you have not
  changed it - use **Reset demo data** or delete rows to start clean).
- After that, cloud is canonical: signing in on another device loads
  the same data, and every edit syncs within a second.
- Export JSON before first sign-in if you have local-only changes you
  care about (toolbar > Export JSON).

## Free-tier notes

- Project pauses after periods of inactivity - your data persists;
  unpause from the dashboard when you return.
- Keep weekly exports (toolbar > Export JSON) as your backup. The
  data model is tiny, so the free database allowance lasts years.

## Optional but needed for username sign-in: `usernames.sql`

The standalone login page accepts your app username as well as your email.
For that lookup to work, run `usernames.sql` once in the SQL Editor (it
creates the `profiles` table and backfills usernames already saved in
account metadata). Until it runs, the app shows "Username sign-in isn't
enabled yet" on the login page and explains itself when you save a
username; email sign-in always works. SECURITY NOTE: that table is
readable with the public anon key by design, so username-to-email pairs
are enumerable by anyone holding the key - see the header of the SQL
file before running it.
