# Hoppy Tracker - server push setup (optional, Phase 2)

Local notifications already work today: allow notifications in the app
("Notify me about quiet processes") and Hoppy Tracker nags you on open
about processes quiet for 14+ days. This guide adds **server-sent push**
so reminders also arrive when the app is closed. It needs about 10
minutes and three short steps in your Supabase dashboard. Skip it if
local notifications are enough.

## Step 1 - subscriptions table

In the Supabase **SQL Editor**, run `push-subscriptions.sql` from this
folder. Expect "Success. No rows returned." (Note: it contains
`drop policy` cleanup lines, so you may see the destructive-operation
warning again - confirm it, or delete those 8 lines first.)

## Step 2 - VAPID keys (your push identity)

In a terminal on this computer, generate keys (never share the private
one - it only lives in Supabase secrets):

    npx --yes web-push generate-vapid-keys

It prints a public key and a private key.

- Put the **public** key into `app/config.js` as `vapidPublicKey`
  (send it to the assistant and it will be committed for you).
- In Supabase: **Project Settings > Edge Functions > Secrets** (or
  "Secrets" under Edge Functions), add:
  - `VAPID_PUBLIC_KEY` = public key
  - `VAPID_PRIVATE_KEY` = private key
  - `VAPID_SUBJECT` = `mailto:your@email.com`

## Step 3 - deploy the remind function + daily schedule

Option A (dashboard): Edge Functions > New function, name it `remind`,
paste the contents of `functions/remind/index.ts`, deploy. Then in
**Database > Cron Jobs** (or SQL with pg_cron + pg_net) schedule a daily
HTTP POST to the function URL with the service role key as bearer -
the assistant can give you the exact snippet.

Option B (CLI): `supabase functions deploy remind` from a linked
project folder.

## Step 4 - subscribe

Open the app, sign in, click **Notify me about quiet processes** and
allow notifications. The app stores your device subscription; the daily
function then sends at most one reminder per day. Uninstalling the PWA
or blocking notifications removes it automatically server-side (410
cleanup in the function).

Notes: iOS Web Push requires the PWA to be installed to the Home Screen
(iOS 16.4+). Android push works from Chrome once the site is on HTTPS
(GitHub Pages is).
