# Hoppy Tracker - Concept, Modules and Free Stack

**Hoppy Tracker** - a web and mobile app to track job-application
progress, built around the Candidacy Progress dashboard design
(see `Candidacy Progress Page - Design.md`).

Name decision (Dec 8, 2026): the app and project are officially named
**Hoppy Tracker**. Exact-name checks found no existing "Hoppy Tracker"
app on Google Play or the App Store; see `Name Check - Hoppy Tracker.md`.
Store listing name suggestion: "Hoppy Tracker: Job Search".

## 1. The idea, elaborated

### Problem
Job seekers juggle 20-30+ applications across emails, spreadsheets and
memory. They lose track of who replied, which stage each process is in,
and what the next step is. Spreadsheets show data but give no sense of
progress or motivation during a long search.

### Solution
A personal "candidacy progress" tracker where every application is a
visual journey through funnel stages (Prepared, Applied, Interview, Next
Round, Offer - plus Closed and Not Started), with a per-process stepper
chart, a kanban status board, and KPI summaries at a glance.

### Differentiator (from the current page design)
- **Visual progress**: funnel bars + per-process steppers turn a pile of
  applications into a readable story.
- **Bunny companion mascots**: each stage has a cute animated bunny
  (sleepy = not started, plane = applied, nervous suit = interview,
  party = offer, "dead" bunny + tombstone = closed). This adds warmth and
  light gamification that a plain spreadsheet or generic tracker lacks.
  Hover/celebration micro-animations make milestones feel rewarding.
- **Next-step focus**: every process card answers "what do I do next?"
  (date, next action, recruiter contact) - built for follow-ups, which is
  where applications are usually lost.

### Target users
- Primary: active job seekers (tech/QA first, since the design was built
  around a QA job search).
- Secondary: anyone managing 5+ simultaneous applications.

### Platforms
- Web app first (desktop + mobile browser), installable as a PWA.
- Native mobile packaging later (see section 6) once the web version is
  proven - no store fees up front.

## 2. Required modules

### Core (MVP)
1. **Authentication and profiles** - sign up / sign in (email, plus
   Google and GitHub OAuth), per-user data isolation, profile settings.
2. **Processes (applications) CRUD** - create/edit/delete an application:
   company, role, stage, step, status text, date, next step, note,
   recruiter. This is the heart of the app.
3. **Dashboard** - KPI cards (Total, Active, Interviews, Offers, Closed,
   Prepared, Not started) with bunny icons, exactly like the current page.
4. **Funnel view** - stage bars with counts (Prepared to Offer, plus
   Closed and Not started off-ramps).
5. **Status board (kanban)** - columns per stage; cards show company,
   role, status, date, next step. Drag-and-drop between columns updates
   the stage (nice-to-have in MVP; tap-to-move is enough at first).
6. **Per-process detail + stepper chart** - the 960x300 candidacy chart
   (avatar/logo, company, role, status chip, 5-node stepper, dates),
   plus full notes and history.
7. **Companies and contacts** - company profiles with logos; recruiter
   contacts per process (name, channel like WhatsApp/email/LinkedIn).
8. **Timeline / activity log** - dated events per process ("Applied",
   "Technical interview done", "Follow-up sent via WhatsApp") so the
   journey is reconstructable. The current `note` + `status` fields
   become timeline entries.
9. **Search, filter, sort** - by company, role, stage, date; filter by
   "needs attention" (stale processes with no update in X days).

### Important (V1)
10. **Reminders and next-step queue** - a "Today / this week" list of
    follow-ups; stale-application nudges (e.g. no reply in 14 days).
    Browser push notifications via PWA where supported.
11. **Documents** - attach or reference resume/cover-letter versions per
    application (links in MVP; file storage later).
12. **Backup / export / import** - export all data to JSON/CSV anytime
    (essential with any free tier), import from CSV/spreadsheet.
13. **Bunny companion layer** - the 7 stage bunnies from the page design,
    reused as-is (SVG, already built): idle animations on board views,
    static KPI icons, hover celebrations. Later: pick your companion,
    celebrate offers with the party bunny.

### Later (V2+)
14. **Calendar integration** - interview dates from processes.
15. **Email/LinkedIn helpers** - copy-paste follow-up templates (already
    have working examples in the templates module).
16. **Analytics/insights** - response rate, stage conversion, time-in-stage.
17. **Sharing** - public profile-style progress page (optional, opt-in).

### Platform modules (invisible but required)
- **Offline/local cache** on mobile (app must work without connection;
  sync when back online).
- **Settings**: theme (dark is the design default), date format,
  notification preferences, account deletion (store requirement later).
- **Admin/self-service**: data export, account erase (GDPR-friendly).

## 3. Data model (entities)

- `User` - id, email, display name, avatar, preferences.
- `Company` - id, user_id, name, domain (for logo), notes.
- `Process` (application) - id, user_id, company_id, role, stage enum
  (`prepared|applied|interview|next|offer|closed|notstarted`), step
  (0-4 or -1), status text, date, next_step, next_step_date, note,
  recruiter_name, recruiter_channel, created_at, updated_at.
- `Event` (timeline) - id, process_id, date, type, text. Auto-created on
  stage changes; manual entries allowed.
- `Contact` - id, process_id/company_id, name, role, channel, value
  (merges today's `recruiter` text field into structured data).
- `DocumentRef` - id, process_id, label, url (resume/cover letter links).
- `Reminder` - derived mainly from `next_step_date` + stale rules;
  explicit table only if custom reminders are added.

Every row carries `user_id`; access is enforced by database Row Level
Security so users can only ever see their own rows.

## 4. Free database - options and recommendation

| Option | Type | Free tier (verify current limits) | Best for |
|---|---|---|---|
| **Supabase** | Hosted PostgreSQL | ~500 MB database, auth included (email + OAuth incl. GitHub), storage for files, realtime; projects pause after inactivity on free tier | Recommended main backend |
| Firebase (Firestore) | Hosted NoSQL | Spark plan: ~1 GiB storage, auth included; can incur charges if limits exceeded unless alerts set | Fast start, but vendor lock-in and harder funnel queries |
| Appwrite Cloud | Hosted BaaS | Free tier with auth + database + storage | Friendly APIs, smaller community |
| Neon | Hosted PostgreSQL | Generous free Postgres, no auth built in | Pair with your own auth |
| PocketBase | Self-hosted SQLite | Free forever on your own machine/VPS | Full control, zero cost, you operate backups |
| Local-first (SQLite/IndexedDB) | On-device only | Free forever, no account | MVP phase 0 and offline mode |

### Recommended path (phased, $0 throughout)

**Phase 0 - Local-first MVP:** browser storage (IndexedDB) on web,
SQLite on mobile via the app framework. No server, no accounts. Data
export to JSON from day one. Proves the UX ask-free.

**Phase 1 - Cloud sync (free):** Supabase free project:
- Postgres tables as in section 3, with RLS per user.
- Supabase Auth: email magic link + GitHub/Google OAuth (ties into your
  GitHub profile).
- The web/PWA app talks to Supabase with the public anon key (safe
  because RLS restricts rows); the service-role key never ships to clients.
- Turn on weekly JSON export reminder + one-click export in-app, because
  free projects pause after inactivity - export keeps your data safe and
  portable even there. Moving to a paid micro-plan later (~small monthly)
  unpauses permanently if you ever choose to.

**Phase 2 (optional):** self-host PocketBase on a cheap VPS or home
server if you want zero lock-in, and migrate (data model is small).

Why not GitHub as the database? GitHub is code hosting, not a database:
Issues/Projects could fake it for a demo, but querying, auth and privacy
do not fit. Use GitHub for code, CI and hosting (next section), and a
real database above for data.

## 5. GitHub plan (your profile)

- **Repo**: `hoppy-tracker` (public when ready; private while
  prototyping). Structure: `/web` (PWA app), `/docs` (this folder's
  design docs), `/design` (bunny SVGs, charts), `.github/workflows`.
- **GitHub Pages**: deploy the web/PWA build for free at
  `<username>.github.io/hoppy-tracker/` - also serves as the live
  demo link for your profile/portfolio.
- **GitHub Actions** (free for public repos): lint/test/build on every
  push, deploy to Pages on merge to main. Store Supabase URL + anon key
  as repo variables (anon key is public-safe with RLS; never commit the
  service-role key).
- **GitHub OAuth**: let users sign in with GitHub through Supabase Auth -
  natural fit for your profile and a dev audience.
- **Issues + Projects board**: dogfood the concept - track the app's own
  development on a kanban board, visible proof of the product idea.
- **Profile README**: feature the live demo, screenshots, and the bunny
  mascots design story.
- **Releases**: tag versions (v0.1 local MVP, v0.2 cloud sync, v1.0 PWA).

## 6. Web + mobile strategy

1. **PWA first**: one codebase, installable on Android/iOS home screens,
   offline cache, push where supported. Cost: $0, no store review.
2. **Android later (free)**: wrap the PWA with Bubblewrap/TWA and publish
   to Google Play (one-time $25 developer fee, when you choose).
3. **Native packaging (when justified)**: Capacitor (reuse web code) for
   both stores, or rebuild in React Native/Expo/Flutter if native feel
   is needed. Apple Developer Program is $99/year - only pay this when
   iOS store presence matters; PWA on iOS covers personal use meanwhile.
4. Framework suggestion: React + Vite + TypeScript (largest ecosystem,
   easy PWA) or SvelteKit. Keep the bunny SVGs and chart components
   ported from the current page - the visual design carries over 1:1.

## 7. Other resources needed (checklist)

Accounts (all free tiers): GitHub (have it), Supabase, optionally
Cloudflare (DNS/hosting alternative), Sentry free tier for crash reports
(optional), a privacy-friendly analytics (optional, e.g. Plausible
self-host or skip).

Assets you already have: bunny mascot SVGs (7), chart design, dark theme
CSS, company-logo approach (Google favicon service sz=128), real sample
data (28 processes) perfect as seed/demo data.

Assets to create: app icon (bunny head in circle - reuse KPI badge),
store screenshots (from the PWA), a short demo GIF for the repo,
onboarding empty-state art (sleepy bunny works).

Hardware/testing: your own Android/iOS phone + desktop browser; no
device lab needed at this scale.

Optional spending (only when you choose): custom domain (~$10/year),
Google Play one-time $25, Apple Developer $99/year, Supabase paid micro
plan to unpause projects.

Legal/privacy basics: privacy policy page (required by stores and good
practice), terms of handling user data, account/data deletion flows,
export button (already a module above).

## 8. Suggested roadmap

- **Phase 0 (local MVP): DONE (Dec 8, 2026).** Port dashboard design into a
  PWA shell - KPI row, funnel, kanban, process CRUD in local storage,
  bunny mascots, JSON export. Seed with demo data. Ship to GitHub Pages.
  Live at https://cinna3.github.io/hoppy-tracker/ (app code in `app/`,
  vanilla JS + localStorage, seed = the 28 real processes; drag-and-drop
  stage changes, timeline events, import/export/reset included).
  Note: uses localStorage (simpler than IndexedDB for this size); the
  storage layer is isolated in `loadState`/`saveState` for the Phase 1
  Supabase swap.
- **Phase 1 (cloud): DONE (Dec 8, 2026).** Supabase auth (email/password
  live; GitHub/Google OAuth buttons wired, provider setup pending),
  Postgres + RLS (`supabase/schema.sql`, grants included), debounced
  full-state sync with local-first fallback, timeline events (already in
  Phase 0), "Needs attention" reminders list (14+ days quiet). Project
  configured in `app/config.js` with the publishable key; Site URL +
  redirect URLs set to the GitHub Pages URL; email confirmation turned
  off for frictionless sign-up. Setup steps: `supabase/README-Setup.md`.
- **Phase 2 (mobile polish): code-side DONE (Dec 8, 2026); two manual
  steps left.** Offline queue with exponential backoff + persisted
  pending flag + retry on reconnect/regain-focus; local reminder
  notifications on open; server-push scaffold (subscriptions table,
  `remind` Edge Function, VAPID setup in `supabase/PUSH-Setup.md`);
  manifest screenshots + store listing draft (`mobile/Store-Listing.md`,
  feature graphic in `store-assets/`); TWA guide (`mobile/TWA-Setup.md`);
  GitHub profile showcase live on Cinna3/Cinna3. Remaining manual steps:
  deploy the push function + set VAPID secrets, and the Bubblewrap TWA
  build + Play Console submission (needs JDK/Android SDK + US$25 Play
  account).
- **Phase 3 (growth): DONE in app (Dec 8, 2026), except iOS/Capacitor.**
  Documents per process (links, synced via `documents` JSONB column -
  run `supabase/documents-migration.sql` once; app syncs without
  documents until then), Insights panel (response/interview rates,
  stage conversions, applications by month), Calendar month view from
  process dates, message templates library (built-in follow-up /
  WhatsApp / thank-you templates, copy or copy-filled per process,
  custom templates stored locally), sharing (copy text summary +
  downloadable HTML share page). iOS via Capacitor remains deferred
  until justified (PWA install covers personal use).

## 9. Risks and mitigations

- Free-tier pauses/limits: in-app export + small data model (job tracking
  data is tiny; 500 MB lasts years). Document the PocketBase exit path.
- Privacy: RLS from day one, anon key only in clients, delete-account
  flow.
- Scope creep: freeze MVP to modules 1-9; bunnies/gamification stay
  light (reuse existing art, no new animation work for V1).
- Platform policy: PWA first avoids store fees/reviews until value is
  proven.
