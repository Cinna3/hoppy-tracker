# Candidacy Progress Page - Design Reference

Everything needed to rebuild or redesign the Candidacy Progress page in the
Job Search Dashboard. Saved copies of the live sources are in `source/` in
this folder.

- Page title: "Candidacy Progress" (browser title: "Job Search Dashboard -
  Candidacy Progress")
- Canonical live location: the owner's private Job Search Dashboard
  folder (not in this public repo). The copy in `source/` here carries
  fictional demo data only.
- Generator: `build_dashboard.py` (single source of truth, Python 3 stdlib
  only). It writes `index.html`, 28 chart SVGs in `charts/`, chart PNGs in
  `charts/png/`, and 7 standalone mascots in `bunnies/`.
- NOTE: in this repo copy `OUT` resolves to the folder containing the
  script (`source/`), so running it regenerates the demo snapshot here.
  The owner's private generator points at the private dashboard instead.
- Build command:

      python3 build_dashboard.py

  Expected last line:

      Counts -> total 28, prepared 0, applied 21, interview 2, next 1,
      offer 0, closed 1, notstarted 3, active 24

- Current snapshot (Dec 8, 2026): `index.html` about 290KB, 35 inline SVGs
  valid XML, print PDF export exists as `Job_Search_Dashboard.pdf`.
- Note: prepared processes are counted under Applied in the totals
  (prepared = 0, applied = 21), because the prepared entries are
  unconfirmed applications already sent.

## Page structure (top to bottom)

1. Hero: gradient H1 "Candidacy Progress", subtitle line, and a date stamp
   pill on the right ("Updated Dec 8, 2026 - 28 processes").
2. KPI row: 7 cards (see KPI table below). Each card has a circular bunny
   icon in the top-right corner.
3. Funnel: horizontal stage bars (label, track with count fill) in stage
   order, then Closed, then Not started.
4. Status board: kanban grid with 7 columns in this order:
   Not Started, Prepared / Unconfirmed, Applied, Interview, Next Round,
   Offer, Closed. Each column header shows that stage's bunny mascot.
   Cards show company, role, status, date, and next step.
5. Legend chips for stage colors.
6. Gallery: one card per process containing its 960x300 candidacy chart.
7. Footer note + print stylesheet (white background, ink title).

## Theme

Dark theme, CSS variables in the page `<style>`:

| Variable | Value |
|---|---|
| --bg | #070b16 |
| --panel | #0f172a |
| --panel2 | #131d34 |
| --line | #1e293b |
| --text | #e2e8f0 |
| --sub | #94a3b8 |
| --violet | #a78bfa |
| --sky | #38bdf8 |
| --amber | #fbbf24 |
| --cyan | #22d3ee |
| --green | #34d399 |
| --red | #f87171 |
| --slate | #64748b |

- Body font: "Noto Sans", "DejaVu Sans", system-ui, sans-serif.
- Background: --bg plus two soft radial glows (violet top-left, cyan
  top-right).
- H1: clamp(30px, 4.5vw, 52px), weight 900, gradient text
  #a78bfa to #22d3ee to #34d399.
- Body padding: 40px vertical, clamp(16px, 4vw, 56px) horizontal.
- Stage colors: prepared #a78bfa, applied #38bdf8, interview #fbbf24,
  next #22d3ee, offer #34d399, closed #f87171, notstarted #64748b.
  Done-node green #34d399, muted #64748b.

## Stage model and data

- Funnel stages in order: prepared, applied, interview, next, offer.
- Extra states: closed (not selected), notstarted (empty folder).
- Each process record has: slug, company, role, folder, stage, step
  (0-4 = current funnel node, -1 = not started, closed uses the step it
  reached), status line, date, next step, note, recruiter, and optional
  followup block (in the public demo: only the fictional Example Hotels
  Group entry, WhatsApp follow-up to a demo recruiter).
- Demo counts: total 28, prepared 0, applied 21, interview 2, next 1,
  offer 0, closed 1, notstarted 3, active 24. All companies, people and
  notes in this public repo are fictional demo data - real applications
  live only in the owner's private dashboard (not in this repo).
- Company logos: none in the public demo bundle (charts use initials
  avatars). The owner's private dashboard optionally embeds favicons
  fetched from `https://www.google.com/s2/favicons?domain=<domain>&sz=128`
  as base64 (Clearbit logo API DNS is dead - do not use it).

## KPI cards (top of page)

Circular icon badges: 72px circle, dark #070d19 fill, 2px stage-color
border, positioned top 14px / right 8px of each card. Bunny SVG inside is
50x70px. Label has margin-top 30px so text clears the icon.

| KPI card | Value meaning | Color | Icon bunny |
|---|---|---|---|
| Total processes | all tracked folders | #a78bfa | next |
| Active | applied or beyond | #38bdf8 | applied |
| Interviews in play | interview + next | #fbbf24 | interview |
| Offers | offer count | #34d399 | offer |
| Closed | not selected | #f87171 | closed |
| Prepared | unconfirmed | #818cf8 | prepared |
| Not started | empty folders | #64748b | notstarted |

## Per-process chart (gallery cards)

- Canvas 960x300 (`make_svg(p)`).
- Avatar circle at (70, 66) r34 with the company logo inside (white disc,
  logo clipped to circle).
- Company name at x120 y58 (bold ~24px), role below at y86 (muted ~16px).
- Status chip top-right showing stage + status text.
- Stepper at y175: 5 nodes (Prepared, Applied, Interview, Next Round,
  Offer) connected by a line; completed nodes green with check, current
  node stage-colored, upcoming muted. Closed processes show a red X on the
  step they reached.
- Footer at y262: date on the left, next step on the right.
- Hover tooltips on chart elements (title elements in SVG).
- The demo follow-up chart (Example Hotels Group) additionally contains a
  mini follow-up bunny holding an envelope (WhatsApp follow-up note),
  generated by `mini_followup_inner()`.

## Bunny mascots (status board headers + KPI icons + standalone files)

- Canvas: viewBox `0 0 100 140`. Chubby head: center y73, rx35, ry33,
  chin at y102. Eyes at x38.6 / 61.4, y70. Geek glasses radius 9.6,
  bridge from x48.2 to 51.8 at y70, temples angling out-down.
- Poses: standing for prepared/applied/interview/next/offer; sitting for
  notstarted and closed (closed bunny also rotated -10 degrees around
  (50,80), next to its tombstone).
- Display sizes: status board `.bunny` 46x64, `.bunny-offer` 54x76,
  `.bunny-next` 50x70, `.bunny-notstarted` 42x58, `.bunny-closed` 46x64
  (slight grayscale + opacity .92). KPI icons: SVG 50x70 inside the 72px
  circle.
- Per-stage art (`ART` palettes: body / inner / accent / line, eyes,
  mouth, extras, idle bounce):

  | Stage | Body | Accent | Eyes | Mouth | Extras |
  |---|---|---|---|---|---|
  | notstarted | #ece7ff | #c4b5fd | sleepy | small | zzz (floating z letters) |
  | prepared | #dcfaee | #6ee7b7 | open | smile | sprout on head |
  | applied | #dcefff | #7dd3fc | determined | openbig | paper plane + small sword |
  | interview | #fff1d6 | #fcd34d | nervous | m | suit + tie, sweat drop |
  | next | #d6f8fc | #67e8f9 | happy | open | raised arms, stars, heart |
  | offer | #ffe1f1 | #f9a8d4 | happy | openbig | party hat, trophy, confetti |
  | closed | #eceef5 | #c3cad8 | x (dead) | tongue | halo, wings, tombstone with RIP |

- Applied sword (small and chubby, in front of the bunny):
  group `translate(15 108) rotate(-22)`, blade path
  `M0 -15 C3.2 -14 4 -11.5 4 -8.5 L4 4 L-4 4 L-4 -8.5 C-4 -11.5 -3.2 -14 0 -15 Z`,
  guard rect x-7 y4 w14 h4, handle x-2.4 y8 w4.8 h8, pommel circle cy18 r2.8.
- Closed bunny details:
  - Broken glasses float up-right of the face: wrapper
    `translate(16 -46) rotate(18 50 72)` containing two cracked lenses
    (left lens at 38,69 rotated -30; right lens at 63,73 rotated 24) plus
    a bridge shard. Six small glass shards trail to the right of the head
    (paths around x72-97, y15-66).
  - Tombstone at `translate(84 104)`: rounded rect x71-97 y102-134 with
    "RIP" text at y122, ground ellipse (84,138).
  - Hover skull (see animations): white skull at
    `translate(52 124) scale(1.6)` over a translucent purple glow
    (r10.5 #a855f7 at .18, r7.5 #c084fc at .22), dark purple sockets/nose,
    tooth lines. Appended after the ground so it draws on top of the
    tombstone.
  - Small normal tongue mouth at rest (smile path at y79 plus tiny tongue).

## Animation behavior

Two different rules by location - this is intentional:

### KPI icons (top of page): static at rest

- At rest the KPI bunnies show NO animation. Their SVG `<style>` is
  stripped (`static_bunny()`), and page CSS kills anything leaking in:
  `.kbunny:not(:hover) svg *{animation:none!important}`.
  (Status-board inline styles are global in CSS and would otherwise
  animate the KPI copies too, since class names are shared.)
- On hover: the whole 72px icon zooms to scale(1.1) over .22s
  (cubic-bezier(.2,.8,.2,1)) with a stronger shadow, starting immediately.
  The bunny's stage hover animation starts .12s later
  (`.kbunny:hover svg *{animation-delay:.12s!important}` plus matching
  transition-delay on mouth/eye overlays), so the zoom leads slightly.

### Status board bunnies: idle animation + hover animation

Idle (always running): gentle bounce/party-bounce/wobble per stage, ear
twitches (2.4s, right ear delayed .25s), eye blinks (4.3s), arm swings,
star/sparkle twinkles, sword float, confetti fall, floating z letters,
plane drift, interview shake + sweat drops, and for closed the broken
glasses bobbing 12px right (`brokenFloat`) with shards drifting 10px right.

Hover effects per stage (page CSS, `:is(.bunny-<stage>,.kbunny-<stage>):hover`):

| Stage | Hover effect |
|---|---|
| prepared | Fast ear wiggles: earLFast/earRFast .22s, right ear delayed .07s |
| notstarted | Yawn: normal mouth hides, big yawn mouth opens (2.8s loop), whole bunny stretches |
| applied | War cry: normal mouth hides, open shouting mouth; sword slashes (.62s loop) |
| interview | Eyes squeeze shut (nervous squeezed lines replace normal eyes) |
| next | Happy jump (.68s loop with squash before/after) |
| offer | Pink/gold glow pulses around the bunny; money bill pops in (.85s loop) |
| closed | Skull appears over tombstone with pulsing purple glow and float (2.6s); broken glasses float further away to the right (24px, -8px, tilt 16deg, 2.4s loop); head/ears/halo drift LEFT in the opposite direction (-12px, +4px, tilt -3deg, same 2.4s sync); mouth opens into a big O (hidden tongue smile replaced by tall oval, pulsing 2.4s loop) |

Technical CSS notes (hard-won, do not relearn):
- CSS `transform` animations override the SVG `transform` presentation
  attribute, so animated elements must be nested: static wrapper group
  (positioning transform) > animated inner group (CSS animation).
- Animated SVG groups need `transform-box:fill-box` with an explicit
  `transform-origin` (bottom-center for whole-bunny groups, 50% 88% for
  ears, center for glasses/skull/bill, 50% 0 for mouths). Without
  fill-box the origin is relative to the whole 100x140 viewBox and motion
  pivots wrong. KPI copies need these origins in page CSS because their
  inline `<style>` is stripped.
- `@keyframes twinkle` is opacity-only (transforms would empty star paths).
- `prefers-reduced-motion`: all bunny animations disabled, KPI zoom
  disabled; opacity crossfades still allowed.
- Standalone files in `bunnies/<stage>.svg` keep the idle animations;
  hover overlays (yawn, warcry, bill, skull, O mouth) stay hidden there
  via `opacity="0"` attributes because page hover CSS does not exist in
  standalone files.

## Files in this saved project folder

- `Candidacy Progress Page - Design.md` - this document.
- `source/build_dashboard.py` - generator (canonical source; note the
  hardcoded `OUT` path warning above).
- `source/index.html` - generated dashboard snapshot.
- `source/Job_Search_Dashboard.pdf` - print/PDF export snapshot.
- `source/charts/` - 28 per-process chart SVGs + `charts/png/` previews.
- `source/bunnies/` - 7 standalone mascot SVGs.
- `source/logos/` - 19 company logo PNGs.

## Build / verify commands

    python3 -m py_compile build_dashboard.py
    python3 build_dashboard.py

Verification used during development (no browser available in the dev
environment - hover cannot be visually tested there):
- Parse every generated SVG with Python `xml.etree` (all must be valid).
- Count KPI icon spans and check per-stage hover selectors exist.
- Check KPI spans contain no `<style>` and overlays carry `opacity="0"`.
- Check CSS brace balance in the main page `<style>`.
- PDF/PNG preview via LibreOffice headless (note: its HTML-to-PDF output
  is grayscale/limited and does not reflect SVG hover/animation changes -
  not useful for visual QA of animations).
- Available tools: soffice, PIL, pdftoppm/pdftocairo. Not available:
  chromium/browser, numpy, matplotlib, cairosvg.

## Related source material (private, not in this repo)

- The owner's real application folders, session notes and recruiter
  contacts live in a private "Job Hunting" folder on the owner's machine.
  They are intentionally NOT copied into this public repo: everything here
  uses the fictional demo dataset described above.
