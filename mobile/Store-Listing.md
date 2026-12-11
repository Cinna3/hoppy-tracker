# Hoppy Tracker - store listing draft

For the future Google Play listing (TWA) and as App Store copy later.
Category: **Business** (alt: Productivity).

## Short description (80 chars max)

Track job applications from prepared to offer - one hop at a time. (59)

## Full description

Job hunting is a funnel: you prepare, apply, interview, get to the next
round... and somewhere in a spreadsheet cell, a follow-up dies.

Hoppy Tracker turns your whole search into one visual journey:

- **Progress dashboard** - KPI cards for total, active, interviews,
  offers, closed, prepared and not-started processes, each with its
  own animated bunny mascot.
- **Funnel view** - see at a glance how many applications sit at every
  stage, and where they stall.
- **Status board** - a kanban board with a bunny per column. Drag a
  card when a recruiter replies; the bunny celebrates with you.
- **Per-application detail** - a 5-step progress stepper (Prepared to
  Offer), dates, next step, recruiter contact and a timeline of every
  event - no more forgotten follow-ups.
- **Needs attention reminders** - Hoppy flags processes that have gone
  quiet for 14+ days so you follow up in time (local notifications now,
  scheduled push on the roadmap).
- **Private by design** - your data lives in your own free Supabase
  project with per-user security rules; export everything to JSON any
  time. Works offline; syncs when you're back.

Whether you're managing 5 applications or 50, Hoppy Tracker keeps every
role, status and next move in one hop.

## What's new (v0.2.0 - Phase 1/2)

- Cloud sync with accounts (email sign-in; GitHub/Google coming)
- Needs attention reminders panel + local notifications
- Offline sync queue with automatic retry
- Installable PWA with offline support

## Assets in this repo

- `app/icon-512.png` - store icon (also used as maskable)
- `store-assets/feature-graphic-1024x500.png` - Play feature graphic
- Screenshots: none shipped yet (the earlier placeholders pictured the
  owner's real board and were removed so no real data leaks in the public
  demo). Capture fresh ones from the live demo app (phone + desktop)
  before submitting, and re-add them to `app/manifest.webmanifest`.
- Privacy policy URL: required by both stores before release - draft
  one page stating data is stored in the user's own Supabase project,
  no analytics/trackers, export/delete on request.
