#!/usr/bin/env python3
"""Generate a candidacy-progress dashboard + per-process SVG charts for Job Hunting."""
import html
import os
from pathlib import Path

OUT = Path(__file__).resolve().parent
CHARTS = OUT / "charts"
OUT.mkdir(parents=True, exist_ok=True)
CHARTS.mkdir(parents=True, exist_ok=True)

# ---- Stage model -----------------------------------------------------------
STAGES = [
    ("prepared", "Prepared"),
    ("applied", "Applied"),
    ("interview", "Interview"),
    ("next", "Next Round"),
    ("offer", "Offer"),
]
STAGE_LABEL = dict(STAGES)
STAGE_INDEX = {k: i for i, (k, _) in enumerate(STAGES)}

COLORS = {
    "prepared": "#a78bfa",
    "applied": "#38bdf8",
    "interview": "#fbbf24",
    "next": "#22d3ee",
    "offer": "#34d399",
    "closed": "#f87171",
    "notstarted": "#64748b",
}
DONE = "#34d399"
MUTED = "#64748b"
TEXT = "#e2e8f0"
SUBTEXT = "#94a3b8"

# step = index of current stage node (0..4). -1 = not started. closed uses reached step.
PROCESSES = [
    {'slug': 'demo-northwind-health', 'company': 'Northwind Health', 'role': 'Senior QA Engineer', 'folder': 'Demo - Northwind Health', 'stage': 'next', 'step': 3, 'status': 'Next round scheduled', 'date': '2026-12-08', 'next': 'Team meeting Thu Dec 10 or Fri Dec 11 (demo)', 'note': 'Technical interview passed with very positive feedback (demo data).', 'recruiter': 'Jordan Demo (Northwind Talent)'},
    {'slug': 'demo-example-hotels', 'company': 'Example Hotels Group', 'role': 'Manual QA Engineer', 'folder': 'Demo - Example Hotels Group', 'stage': 'interview', 'step': 2, 'status': 'Follow-up sent via WhatsApp - awaiting reply', 'date': '2026-12-08', 'next': 'Awaiting recruiter reply after WhatsApp follow-up (sent today, demo)', 'note': 'First interview went very well. Sent a follow-up message to the recruiter via WhatsApp today (demo data).', 'recruiter': 'Sam Demo (Example Staffing)', 'followup': {'channel': 'WhatsApp', 'date': '2026-12-08', 'to': 'Sam Demo (Example Staffing)'}},
    {'slug': 'demo-sampletech', 'company': 'SampleTech Labs', 'role': 'QA Analyst', 'folder': 'Demo - SampleTech Labs', 'stage': 'interview', 'step': 2, 'status': 'Technical interview done - awaiting feedback', 'date': '2026-12-08', 'next': 'Awaiting feedback and next steps', 'note': 'First interview passed; technical interview went well (demo data).', 'recruiter': 'Riley Demo (SampleTech Talent)'},
    {'slug': 'demo-contoso-financial', 'company': 'Contoso Financial', 'role': 'Intermediate QE Engineer', 'folder': 'Demo - Contoso Financial', 'stage': 'applied', 'step': 1, 'status': 'Applied - no reply', 'date': '2026-12-08', 'next': 'Awaiting recruiter reply', 'note': 'Application sent; no reply yet (demo data).'},
    {'slug': 'demo-fabrikam-retail', 'company': 'Fabrikam Retail', 'role': 'QA Functional Engineer', 'folder': 'Demo - Fabrikam Retail', 'stage': 'closed', 'step': 2, 'status': 'Not selected', 'date': '2026-12-08', 'next': 'Closed - no further action', 'note': 'Interview completed; not selected (demo data).', 'recruiter': 'Pat Demo (Fabrikam Talent)'},
    {'slug': 'demo-logistics', 'company': 'Demo Logistics', 'role': 'Role TBD', 'folder': 'Demo - Demo Logistics', 'stage': 'notstarted', 'step': -1, 'status': 'Not started', 'date': '-', 'next': 'No action yet', 'note': 'Not started yet - no process defined (demo data).'},
    {'slug': 'demo-sample-media', 'company': 'Sample Media Group', 'role': 'Role TBD', 'folder': 'Demo - Sample Media Group', 'stage': 'notstarted', 'step': -1, 'status': 'Not started', 'date': '-', 'next': 'No action yet', 'note': 'Not started yet - no process defined (demo data).'},
    {'slug': 'demo-example-pharma', 'company': 'Example Pharma', 'role': 'Role TBD', 'folder': 'Demo - Example Pharma', 'stage': 'notstarted', 'step': -1, 'status': 'Not started', 'date': '-', 'next': 'No action yet', 'note': 'Not started yet - no process defined (demo data).'},
    {'slug': 'demo-acme-cloud', 'company': 'Acme Cloud Systems', 'role': 'Senior QA Engineer', 'folder': 'Demo - Acme Cloud Systems', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-10-21', 'next': 'Confirm if application was sent', 'note': 'Tailored resume prepared (demo data).'},
    {'slug': 'demo-bluepeak', 'company': 'Bluepeak Analytics', 'role': 'AI Evaluation Technical QA', 'folder': 'Demo - Bluepeak Analytics', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-10-14', 'next': 'Confirm if application was sent', 'note': 'Tailored resume prepared (demo data).'},
    {'slug': 'demo-cloudhaven', 'company': 'Cloudhaven Software', 'role': 'Senior Software QA Verification Engineer', 'folder': 'Demo - Cloudhaven Software', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-09-30', 'next': 'Confirm if application was sent', 'note': 'Resume + cover letter prepared (demo data).'},
    {'slug': 'demo-datanest', 'company': 'DataNest', 'role': 'QA Specialist', 'folder': 'Demo - DataNest', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-10-13', 'next': 'Confirm if application was sent', 'note': 'Resume + cover letter prepared (demo data).'},
    {'slug': 'demo-evergreen-health', 'company': 'Evergreen Health IT', 'role': 'Manual QA Tester', 'folder': 'Demo - Evergreen Health IT', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-10-21', 'next': 'Confirm if application was sent', 'note': 'Tailored resume prepared (demo data).'},
    {'slug': 'demo-finlytics', 'company': 'Finlytics', 'role': 'QA Specialist', 'folder': 'Demo - Finlytics', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-11-11', 'next': 'Confirm if application was sent', 'note': 'Resume + cover letter prepared (demo data).'},
    {'slug': 'demo-greenfield-energy', 'company': 'Greenfield Energy', 'role': 'Quality Assurance Engineer', 'folder': 'Demo - Greenfield Energy', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-10-14', 'next': 'Confirm if application was sent', 'note': 'Tailored resume prepared (demo data).'},
    {'slug': 'demo-harbor-health', 'company': 'Harbor Health', 'role': 'QA Automation Engineer', 'folder': 'Demo - Harbor Health', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-10-08', 'next': 'Confirm if application was sent', 'note': 'Tailored resume prepared (demo data).'},
    {'slug': 'demo-accessfirst', 'company': 'AccessFirst Labs', 'role': 'Accessibility Engineer', 'folder': 'Demo - AccessFirst Labs', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-10-21', 'next': 'Confirm if application was sent', 'note': 'Stretch role (demo data).'},
    {'slug': 'demo-journey-labs', 'company': 'Journey Labs', 'role': 'Mid-Level QA Manual Test Engineer', 'folder': 'Demo - Journey Labs', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-10-24', 'next': 'Confirm if application was sent', 'note': 'Tailored resume prepared (demo data).'},
    {'slug': 'demo-keystone-medtech', 'company': 'Keystone MedTech', 'role': 'QA Manager', 'folder': 'Demo - Keystone MedTech', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-11-11', 'next': 'Confirm if application was sent', 'note': 'Tailored resume prepared (demo data).'},
    {'slug': 'demo-lumen-learning', 'company': 'Lumen Learning', 'role': 'Senior QA Engineer', 'folder': 'Demo - Lumen Learning', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-11-15', 'next': 'Confirm if application was sent', 'note': 'Resumes prepared (demo data).'},
    {'slug': 'demo-meridian', 'company': 'Meridian Group', 'role': 'Senior QA Manager', 'folder': 'Demo - Meridian Group', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-09-30', 'next': 'Confirm if application was sent', 'note': 'Resume + cover letter prepared (demo data).'},
    {'slug': 'demo-nimbus-hr', 'company': 'Nimbus HR Tech', 'role': 'QA roles (demo set)', 'folder': 'Demo - Nimbus HR Tech', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-11-12', 'next': 'Confirm if application was sent', 'note': 'Several tailored resumes prepared (demo data).'},
    {'slug': 'demo-oakline', 'company': 'Oakline Systems', 'role': 'QA Automation', 'folder': 'Demo - Oakline Systems', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-11-12', 'next': 'Confirm if application was sent', 'note': 'Resumes prepared (demo data).'},
    {'slug': 'demo-pioneer-cloud', 'company': 'Pioneer Cloud', 'role': 'Senior Quality Engineer', 'folder': 'Demo - Pioneer Cloud', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-09-30', 'next': 'Confirm if application was sent', 'note': 'Tailored resume prepared (demo data).'},
    {'slug': 'demo-quantumleaf', 'company': 'QuantumLeaf', 'role': 'CRM QA Tester', 'folder': 'Demo - QuantumLeaf', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-10-21', 'next': 'Confirm if application was sent', 'note': 'Tailored resume prepared (demo data).'},
    {'slug': 'demo-riverstone', 'company': 'Riverstone Software', 'role': 'Senior QA Engineer', 'folder': 'Demo - Riverstone Software', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-10-21', 'next': 'Confirm if application was sent', 'note': 'Resume + cover letter prepared (demo data).'},
    {'slug': 'demo-silverline-travel', 'company': 'Silverline Travel', 'role': 'Senior Desktop QA Engineer', 'folder': 'Demo - Silverline Travel', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-10-21', 'next': 'Confirm if application was sent', 'note': 'Tailored resume prepared (demo data).'},
    {'slug': 'demo-terrasoft', 'company': 'TerraSoft', 'role': 'Senior Manual QA Tester', 'folder': 'Demo - TerraSoft', 'stage': 'prepared', 'step': 0, 'status': 'Prepared - unconfirmed', 'date': '2026-10-13', 'next': 'Confirm if application was sent', 'note': 'Resume + cover letter prepared (demo data).'},
]

# User confirmed every opportunity had a tailored resume and a submitted application.
for _p in PROCESSES:
    if _p["stage"] == "prepared":
        _p["stage"] = "applied"
        _p["step"] = 1
        _p["status"] = "Applied - awaiting response"
        _p["next"] = "Awaiting response"

# ---- helpers ---------------------------------------------------------------
def esc(s):
    return html.escape(str(s), quote=True)

def initials(company):
    import re
    parts = re.findall(r"[A-Za-z0-9]+", company)
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[1][0]).upper()

def wrap(text, width):
    words, lines, cur = str(text).split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > width:
            if cur:
                lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines

def status_color(p):
    return COLORS.get(p["stage"], MUTED)

# ---- company logos (favicons fetched into logos/) --------------------------
LOGOS_DIR = OUT / "logos"
def load_logo(slug):
    f = LOGOS_DIR / f"{slug}.png"
    if not f.exists() or f.stat().st_size < 120:
        return None
    import base64
    try:
        return "data:image/png;base64," + base64.b64encode(f.read_bytes()).decode()
    except Exception:
        return None
LOGO_B64 = {p["slug"]: load_logo(p["slug"]) for p in PROCESSES}

# ---- mini follow-up bunny + envelope ---------------------------------------
def mini_followup_inner():
    # same chubby-head silhouette as the main bunnies, scaled down, white with geek glasses
    head = ('M50 40 C78 40 85 58.15 85 71.35 C94 86.86 74.5 102 50 102 '
            'C25.5 102 6 86.86 15 71.35 C15 58.15 22 40 50 40 Z')
    return (
        '<style>'
        '.envf{transform-box:fill-box;transform-origin:center;animation:envFloat 2.4s ease-in-out infinite}'
        '.minif{animation:miniFloat 2.6s ease-in-out infinite}'
        '.meyes{transform-box:fill-box;transform-origin:center;animation:mblink 4.2s infinite}'
        '@keyframes envFloat{0%,100%{transform:translateY(0) rotate(-12deg)}50%{transform:translateY(-3px) rotate(-5deg)}}'
        '@keyframes miniFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-2.5px)}}'
        '@keyframes mblink{0%,92%,99%,100%{transform:scaleY(1)}95%{transform:scaleY(.12)}}'
        '</style>'
        '<g class="minif"><g transform="translate(1 0) scale(0.5)">'
        # ears
        '<g transform="rotate(-8 39 34)">'
        '<ellipse cx="39" cy="34" rx="8.5" ry="15" fill="#ffffff" stroke="#9fb3cc" stroke-width="2"/>'
        '<ellipse cx="39" cy="36" rx="4" ry="8" fill="#ffd3e2"/></g>'
        '<g transform="rotate(8 61 34)">'
        '<ellipse cx="61" cy="34" rx="8.5" ry="15" fill="#ffffff" stroke="#9fb3cc" stroke-width="2"/>'
        '<ellipse cx="61" cy="36" rx="4" ry="8" fill="#ffd3e2"/></g>'
        # chubby head
        f'<path d="{head}" fill="#ffffff" stroke="#9fb3cc" stroke-width="2.2"/>'
        # blush
        '<ellipse cx="28" cy="83" rx="7.5" ry="4" fill="#ffb3c9" opacity="0.9"/>'
        '<ellipse cx="72" cy="83" rx="7.5" ry="4" fill="#ffb3c9" opacity="0.9"/>'
        # blinking eyes
        '<g class="meyes">'
        '<ellipse cx="38.6" cy="70" rx="4" ry="5.8" fill="#463a57"/>'
        '<ellipse cx="61.4" cy="70" rx="4" ry="5.8" fill="#463a57"/>'
        '<circle cx="37.0" cy="67.4" r="1.6" fill="#ffffff"/>'
        '<circle cx="59.8" cy="67.4" r="1.6" fill="#ffffff"/>'
        '</g>'
        # smile
        '<path d="M45 79 q5 4.6 10 0" stroke="#463a57" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
        # round geek glasses
        '<g fill="#bfe3ef" fill-opacity="0.10" stroke="#3b4a63" stroke-width="2.4">'
        '<circle cx="38.6" cy="70" r="9.6"/><circle cx="61.4" cy="70" r="9.6"/>'
        '<path d="M48.2 70 L51.8 70" fill="none"/>'
        '<path d="M29.0 69 L21.0 65" fill="none"/>'
        '<path d="M71.0 69 L79.0 65" fill="none"/>'
        '</g>'
        '<circle cx="35.4" cy="66.8" r="1.5" fill="#ffffff" opacity="0.85"/>'
        '<circle cx="58.2" cy="66.8" r="1.5" fill="#ffffff" opacity="0.85"/>'
        '</g></g>'
        # floating envelope
        '<g class="envf">'
        '<rect x="52" y="19" width="25" height="17" rx="2.4" fill="#ffffff" stroke="#56c2ec" stroke-width="1.4"/>'
        '<path d="M52.6 20.4 L64.5 29 L76.4 20.4" fill="none" stroke="#56c2ec" stroke-width="1.4" stroke-linejoin="round"/>'
        '<path d="M64.5 27.6 l1.5 -2.6 1.5 2.6 -1.5 1.6 Z" fill="#f78fb3"/>'
        '</g>'
        '<g fill="#fde68a">'
        '<path d="M9 47 l1.1 2.4 2.6 .3 -1.9 1.8 .5 2.6 -2.3 -1.3 -2.3 1.3 .5 -2.6 -1.9 -1.8 2.6 -.3 Z"/>'
        '<path d="M49 8 l0.9 2 2.2 .2 -1.6 1.5 .4 2.2 -1.9 -1.1 -1.9 1.1 .4 -2.2 -1.6 -1.5 2.2 -.2 Z"/>'
        '</g>'
    )

def mini_followup_svg(w=92, h=58):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 92 58" '
            f'role="img" aria-label="Follow-up message sent">{mini_followup_inner()}</svg>')

# ---- per-process SVG -------------------------------------------------------
def make_svg(p):
    W, H = 960, 300
    accent = status_color(p)
    step = p["step"]
    closed = p["stage"] == "closed"
    notstarted = p["stage"] == "notstarted"
    uid = p["slug"].replace("-", "")

    parts = []
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" class="proc-chart proc-{uid}" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Candidacy progress for {esc(p["company"])}">')
    parts.append(f'<style>.tip-{uid}{{opacity:0;transition:opacity .15s ease;pointer-events:none}}'
                 f'.proc-{uid}:hover .tip-{uid}{{opacity:1}}</style>')
    parts.append(f'''<defs>
<linearGradient id="bg{uid}" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="#141d38"/></linearGradient>
<linearGradient id="av{uid}" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{accent}"/><stop offset="1" stop-color="#7c3aed"/></linearGradient>
<clipPath id="clip{uid}"><circle cx="70" cy="66" r="34"/></clipPath>
</defs>''')
    parts.append(f'<rect x="0" y="0" width="{W}" height="{H}" rx="22" fill="url(#bg{uid})"/>')
    parts.append(f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="21" fill="none" stroke="{accent}" stroke-opacity="0.35" stroke-width="1.5"/>')

    # avatar: company logo if available, else initials monogram
    logo = LOGO_B64.get(p["slug"])
    if logo:
        parts.append('<circle cx="70" cy="66" r="34" fill="#ffffff"/>')
        parts.append(f'<image x="42" y="38" width="56" height="56" href="{logo}" preserveAspectRatio="xMidYMid meet" clip-path="url(#clip{uid})"/>')
        parts.append(f'<circle cx="70" cy="66" r="34" fill="none" stroke="{accent}" stroke-width="2.5"/>')
    else:
        parts.append(f'<circle cx="70" cy="66" r="34" fill="url(#av{uid})"/>')
        parts.append(f'<text x="70" y="74" text-anchor="middle" font-family="Noto Sans, DejaVu Sans, sans-serif" font-size="24" font-weight="700" fill="#0b1020">{esc(initials(p["company"]))}</text>')

    # company + role
    parts.append(f'<text x="120" y="58" font-family="Noto Sans, DejaVu Sans, sans-serif" font-size="24" font-weight="800" fill="{TEXT}">{esc(p["company"])}</text>')
    role = p["role"]
    if len(role) > 58:
        role = role[:55] + "..."
    parts.append(f'<text x="120" y="86" font-family="Noto Sans, DejaVu Sans, sans-serif" font-size="15" fill="{SUBTEXT}">{esc(role)}</text>')

    # status chip (top right)
    label = p["status"]
    chipw = max(120, 16 + len(label) * 8.2)
    cx = W - 28 - chipw
    parts.append(f'<rect x="{cx:.1f}" y="30" width="{chipw:.1f}" height="34" rx="17" fill="{accent}" fill-opacity="0.18" stroke="{accent}" stroke-width="1.4"/>')
    parts.append(f'<circle cx="{cx+19:.1f}" cy="47" r="5" fill="{accent}"/>')
    parts.append(f'<text x="{cx+32:.1f}" y="52" font-family="Noto Sans, DejaVu Sans, sans-serif" font-size="14" font-weight="700" fill="{accent}">{esc(label)}</text>')

    # follow-up sub-stage badge (mini happy bunny + envelope)
    fu = p.get("followup")
    if fu:
        parts.append(f'<text x="{W-156}" y="102" text-anchor="end" font-family="Noto Sans, DejaVu Sans, sans-serif" '
                     f'font-size="12.5" font-weight="700" fill="{accent}">Follow-up sent · {esc(fu["channel"])}</text>')
        parts.append(f'<svg x="{W-150}" y="72" width="86" height="54" viewBox="0 0 92 58">{mini_followup_inner()}</svg>')

    # stepper geometry
    n = len(STAGES)
    x0, x1 = 90, W - 90
    spacing = (x1 - x0) / (n - 1)
    ny = 175
    nodepos = [x0 + i * spacing for i in range(n)]

    # base line
    parts.append(f'<line x1="{x0}" y1="{ny}" x2="{x1}" y2="{ny}" stroke="#334155" stroke-width="4"/>')
    # progress line up to current
    if step >= 0:
        progx = nodepos[min(step, n - 1)]
        linecol = COLORS["closed"] if closed else DONE
        parts.append(f'<line x1="{x0}" y1="{ny}" x2="{progx:.1f}" y2="{ny}" stroke="{linecol}" stroke-width="4"/>')

    for i, (key, lbl) in enumerate(STAGES):
        x = nodepos[i]
        if notstarted:
            fill, stroke, mark, tcol = "#0b1020", MUTED, "", MUTED
        elif i < step or (i <= step and not closed and i != step):
            fill, stroke, mark, tcol = DONE, DONE, "\u2713", TEXT
        elif i < step and closed:
            fill, stroke, mark, tcol = COLORS["closed"], COLORS["closed"], "\u2713", TEXT
        elif i == step and closed:
            fill, stroke, mark, tcol = COLORS["closed"], COLORS["closed"], "\u2715", TEXT
        elif i == step:
            fill, stroke, mark, tcol = accent, accent, "\u25CF", TEXT
        else:
            fill, stroke, mark, tcol = "#0b1020", MUTED, "", MUTED

        if i < step:
            fill = COLORS["closed"] if closed else DONE
            stroke = fill
            mark = "\u2713"
        parts.append(f'<circle cx="{x:.1f}" cy="{ny}" r="17" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>')
        if mark:
            mc = "#0b1020" if fill != "#0b1020" else tcol
            parts.append(f'<text x="{x:.1f}" y="{ny+6}" text-anchor="middle" font-family="Noto Sans, DejaVu Sans, sans-serif" font-size="16" font-weight="800" fill="{mc}">{mark}</text>')
        parts.append(f'<text x="{x:.1f}" y="{ny+44}" text-anchor="middle" font-family="Noto Sans, DejaVu Sans, sans-serif" font-size="12.5" font-weight="600" fill="{tcol}">{esc(lbl)}</text>')

    # footer: next action + folder
    na = "Next: " + p["next"]
    for j, line in enumerate(wrap(na, 74)[:1]):
        parts.append(f'<text x="40" y="262" font-family="Noto Sans, DejaVu Sans, sans-serif" font-size="13.5" fill="{SUBTEXT}">{esc(line)}</text>')
    parts.append(f'<text x="{W-40}" y="262" text-anchor="end" font-family="Noto Sans, DejaVu Sans, sans-serif" font-size="12" fill="#64748b">Updated {esc(p["date"])}</text>')
    parts.append(f'<text x="40" y="288" font-family="Noto Sans, DejaVu Sans, sans-serif" font-size="10.5" fill="#475569">Hover for session intel</text>')

    # hover tooltip: mini summary from our sessions
    intel = p["note"]
    if fu:
        intel += f' Follow-up via {fu["channel"]} sent {fu["date"]}.'
    recruiter = p.get("recruiter")
    rlines = wrap("Recruiter: " + recruiter, 66) if recruiter else []
    note_lines = wrap(intel, 66)
    next_lines = wrap("Next: " + p["next"], 66)
    extra = (20 * len(rlines) if rlines else 0) + (20 * len(next_lines) if next_lines else 0)
    box_h = 48 + 17 * len(note_lines) + extra
    parts.append(f'<g class="tip-{uid}">'
                 f'<rect x="36" y="104" width="566" height="{box_h}" rx="12" fill="#0b1224" '
                 f'fill-opacity="0.97" stroke="{accent}" stroke-opacity="0.6" stroke-width="1.3"/>'
                 f'<rect x="36" y="104" width="566" height="5" rx="2.5" fill="{accent}"/>'
                 f'<text x="52" y="130" font-family="Noto Sans, DejaVu Sans, sans-serif" font-size="13" '
                 f'font-weight="800" fill="{accent}">Session intel · {esc(p["company"])}</text>')
    yy = 152
    for line in note_lines:
        parts.append(f'<text x="52" y="{yy}" font-family="Noto Sans, DejaVu Sans, sans-serif" font-size="12.5" '
                     f'fill="#c7d2e3">{esc(line)}</text>')
        yy += 17
    if rlines:
        yy += 4
        for line in rlines:
            parts.append(f'<text x="52" y="{yy}" font-family="Noto Sans, DejaVu Sans, sans-serif" font-size="12" '
                         f'font-weight="700" fill="#b9c6da">{esc(line)}</text>')
            yy += 16
    if next_lines:
        yy += 4
        for line in next_lines:
            parts.append(f'<text x="52" y="{yy}" font-family="Noto Sans, DejaVu Sans, sans-serif" font-size="12" '
                         f'font-weight="700" fill="#9fb0c9">{esc(line)}</text>')
            yy += 16
    parts.append('</g>')

    parts.append('</svg>')
    return "".join(parts)

# ---- write SVs -------------------------------------------------------------
for p in PROCESSES:
    (CHARTS / f'{p["slug"]}.svg').write_text(make_svg(p), encoding="utf-8")

# ---- aggregate stats -------------------------------------------------------
def count_stage(s):
    return sum(1 for p in PROCESSES if p["stage"] == s)

total = len(PROCESSES)
prepared = count_stage("prepared")
applied = count_stage("applied")
interview = count_stage("interview")
nextr = count_stage("next")
offer = count_stage("offer")
closed = count_stage("closed")
notstarted = count_stage("notstarted")
active = applied + interview + nextr + offer
interviews_play = interview + nextr

# ---- combined dashboard HTML ----------------------------------------------
def kpi(label, value, color, sub, stage=None):
    bunny = f'<span class="kbunny kbunny-{stage}">{static_bunny(stage)}</span>' if stage else ""
    return f'''<div class="kpi" style="--c:{color}">
      {bunny}
      <div class="kpi-val">{value}</div>
      <div class="kpi-label">{esc(label)}</div>
      <div class="kpi-sub">{esc(sub)}</div>
    </div>'''

def funnel_row(label, count, color):
    pct = 0 if total == 0 else max(4, round(count / total * 100))
    return f'''<div class="frow">
      <div class="flabel"><span class="dot" style="background:{color}"></span>{esc(label)}</div>
      <div class="ftrack"><div class="ffill" style="width:{pct}%;background:{color}">{count}</div></div>
    </div>'''

# ---- kawaii chibi bunny mascots (original animated SVG art) ----------------
# Each stage gets its own palette, expression, pose, size and motion.
ART = {
    "notstarted": dict(body="#ece7ff", inner="#f7f4ff", accent="#c4b5fd", line="#b3a2ec",
                       eyes="sleepy", mouth="small", extras="zzz", bounce="none"),
    "prepared":   dict(body="#dcfaee", inner="#f0fdf9", accent="#6ee7b7", line="#4fd1a5",
                       eyes="open", mouth="smile", extras="sprout", bounce="bounce"),
    "applied":    dict(body="#dcefff", inner="#eef9ff", accent="#7dd3fc", line="#56c2ec",
                       eyes="determined", mouth="openbig", extras="plane", bounce="bounce"),
    "interview":  dict(body="#fff1d6", inner="#fff9e9", accent="#fcd34d", line="#f0b429",
                       eyes="nervous", mouth="m", extras="suit", bounce="bounce"),
    "next":       dict(body="#d6f8fc", inner="#ecfeff", accent="#67e8f9", line="#3fd4e8",
                       eyes="happy", mouth="open", extras="cheer", bounce="bounce"),
    "offer":      dict(body="#ffe1f1", inner="#fff2fa", accent="#f9a8d4", line="#f472b6",
                       eyes="happy", mouth="openbig", extras="party", bounce="party"),
    "closed":     dict(body="#eceef5", inner="#f7f8fc", accent="#c3cad8", line="#aab2c4",
                       eyes="x", mouth="tongue", extras="halo", bounce="wobble"),
}

STATIC_STYLE = """
.earL___K__,.earR___K__{transform-box:fill-box;transform-origin:50% 88%}
.earL___K__{animation:earL___K__ 2.4s ease-in-out infinite}
.earR___K__{animation:earR___K__ 2.4s ease-in-out infinite .25s}
@keyframes earL___K__{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(5deg)}}
@keyframes earR___K__{0%,100%{transform:rotate(5deg)}50%{transform:rotate(-5deg)}}
@keyframes bounce{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
@keyframes partyBounce{0%,100%{transform:translateY(0) rotate(-2deg)}50%{transform:translateY(-7px) rotate(2deg)}}
@keyframes wobble{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}
@keyframes blink{0%,92%,99%,100%{transform:scaleY(1)}95%{transform:scaleY(.12)}}
@keyframes swing{0%,100%{transform:rotate(-6deg)}50%{transform:rotate(16deg)}}
@keyframes swingL{0%,100%{transform:rotate(6deg)}50%{transform:rotate(-16deg)}}
@keyframes twinkle{0%,100%{opacity:.35}50%{opacity:1}}
@keyframes floatSword{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-3px) rotate(-4deg)}}
@keyframes brokenFloat{0%,100%{transform:translate(0,0) rotate(-1.5deg)}50%{transform:translate(12px,-4px) rotate(8deg)}}
@keyframes shardFloat{0%,100%{transform:translate(0,0) rotate(0);opacity:.65}50%{transform:translate(10px,-4px) rotate(14deg);opacity:1}}
@keyframes confettiFall{0%{transform:translateY(-6px) rotate(0);opacity:0}20%{opacity:1}100%{transform:translateY(48px) rotate(220deg);opacity:0}}
@keyframes floatZ{0%,100%{transform:translateY(0);opacity:.5}50%{transform:translateY(-6px);opacity:1}}
@keyframes planeDrift{0%,100%{transform:translate(0,0)}50%{transform:translate(3px,-4px)}}
@keyframes sweatDrop{0%,100%{transform:translateY(0) scale(1);opacity:.9}50%{transform:translateY(3px) scale(1.12);opacity:1}}
@keyframes shakeWorry{0%,100%{transform:translateX(0) rotate(-1deg)}25%{transform:translateX(-1.6px) rotate(-2.6deg)}75%{transform:translateX(1.6px) rotate(1deg)}}
"""

def _star(x, y, s, color, cls):
    return (f'<path class="{cls}" transform="translate({x},{y}) scale({s})" '
            f'd="M0,-6 L1.6,-1.6 L6,0 L1.6,1.6 L0,6 L-1.6,1.6 L-6,0 L-1.6,-1.6 Z" '
            f'fill="{color}"/>')

def _heart(x, y, s, color):
    return (f'<path transform="translate({x},{y}) scale({s})" '
            f'd="M0,5 C-6,0 -7,-5 -3,-6 C-1,-6.5 0,-5 0,-4 C0,-5 1,-6.5 3,-6 C7,-5 6,0 0,5 Z" '
            f'fill="{color}"/>')

def make_bunny(stage):
    a = ART[stage]
    k = stage
    body, inner, accent, line = a["body"], a["inner"], a["accent"], a["line"]
    e = "#463a57"
    raised = a["extras"] in ("cheer", "party")
    ea = 34 if stage == "closed" else 13

    ears = (
        f'<g transform="rotate(-{ea} 47 34)"><g class="earL_{k}">'
        f'<ellipse cx="47" cy="34" rx="9" ry="21" fill="{body}" stroke="{line}" stroke-width="1.4"/>'
        f'<ellipse cx="47" cy="36" rx="4.3" ry="13" fill="{inner}"/></g></g>'
        f'<g transform="rotate({ea} 73 34)"><g class="earR_{k}">'
        f'<ellipse cx="73" cy="34" rx="9" ry="21" fill="{body}" stroke="{line}" stroke-width="1.4"/>'
        f'<ellipse cx="73" cy="36" rx="4.3" ry="13" fill="{inner}"/></g></g>'
    )
    body_el = (f'<ellipse cx="60" cy="104" rx="20" ry="14" fill="{body}" stroke="{line}" stroke-width="1.5"/>'
               f'<ellipse cx="60" cy="101" rx="11" ry="9" fill="{inner}" opacity="0.95"/>'
               f'<ellipse cx="51" cy="117" rx="7.5" ry="4.6" fill="{body}" stroke="{line}" stroke-width="1.3"/>'
               f'<ellipse cx="69" cy="117" rx="7.5" ry="4.6" fill="{body}" stroke="{line}" stroke-width="1.3"/>'
               f'<ellipse cx="51" cy="117" rx="3.4" ry="2.1" fill="#ffb3c9" opacity="0.7"/>'
               f'<ellipse cx="69" cy="117" rx="3.4" ry="2.1" fill="#ffb3c9" opacity="0.7"/>')
    if raised:
        arms = (f'<g transform="translate(37 90)"><g class="armL_{k}">'
                f'<ellipse cx="0" cy="-8" rx="5.5" ry="9" fill="{body}" stroke="{line}" stroke-width="1.3"/></g></g>'
                f'<g transform="translate(83 90)"><g class="armR_{k}">'
                f'<ellipse cx="0" cy="-8" rx="5.5" ry="9" fill="{body}" stroke="{line}" stroke-width="1.3"/></g></g>')
    else:
        arms = (f'<ellipse cx="40" cy="100" rx="6" ry="8" fill="{body}" stroke="{line}" stroke-width="1.3"/>'
                f'<g transform="translate(80 100) rotate(-18)"><g class="arm_{k}">'
                f'<ellipse cx="0" cy="0" rx="6" ry="8" fill="{body}" stroke="{line}" stroke-width="1.3"/></g></g>')
    head = f'<circle cx="60" cy="61" r="30" fill="{body}" stroke="{line}" stroke-width="1.7"/>'

    eyes = a["eyes"]
    if eyes == "open":
        eyes_g = (f'<ellipse cx="49" cy="60" rx="4" ry="6" fill="{e}"/><ellipse cx="71" cy="60" rx="4" ry="6" fill="{e}"/>'
                  f'<circle cx="47.6" cy="57.6" r="1.5" fill="#fff"/><circle cx="69.6" cy="57.6" r="1.5" fill="#fff"/>')
    elif eyes == "lookup":
        eyes_g = (f'<ellipse cx="49" cy="58" rx="4.2" ry="6.2" fill="{e}"/><ellipse cx="71" cy="58" rx="4.2" ry="6.2" fill="{e}"/>'
                  f'<circle cx="49" cy="55.4" r="1.7" fill="#fff"/><circle cx="71" cy="55.4" r="1.7" fill="#fff"/>')
    elif eyes == "sparkle":
        eyes_g = (f'<ellipse cx="49" cy="60" rx="4.4" ry="6.4" fill="{e}"/><ellipse cx="71" cy="60" rx="4.4" ry="6.4" fill="{e}"/>'
                  + _star(49, 59, 0.55, "#fff", "") + _star(71, 59, 0.55, "#fff", ""))
    elif eyes == "happy":
        eyes_g = (f'<path d="M43 62 q6 -9 12 0" stroke="{e}" stroke-width="2.8" fill="none" stroke-linecap="round"/>'
                  f'<path d="M65 62 q6 -9 12 0" stroke="{e}" stroke-width="2.8" fill="none" stroke-linecap="round"/>')
    elif eyes == "sleepy":
        eyes_g = (f'<path d="M44 60 q5 5 10 0" stroke="{e}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
                  f'<path d="M66 60 q5 5 10 0" stroke="{e}" stroke-width="2.6" fill="none" stroke-linecap="round"/>')
    else:  # x  (closed - funny "dead" bunny)
        eyes_g = (f'<g stroke="{e}" stroke-width="2.8" stroke-linecap="round">'
                  f'<path d="M45 56 l8 8 M53 56 l-8 8"/><path d="M67 56 l8 8 M75 56 l-8 8"/></g>')
    eyes_wrap = f'<g class="eyes_{k}">{eyes_g}</g>'

    mouth = a["mouth"]
    if mouth == "smile":
        mouth_s = f'<path d="M55.5 69 q4.5 4.6 9 0" stroke="{e}" stroke-width="2" fill="none" stroke-linecap="round"/>'
    elif mouth == "small":
        mouth_s = f'<path d="M57 69.5 q3 2 6 0" stroke="{e}" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
    elif mouth == "open":
        mouth_s = '<ellipse cx="60" cy="70.5" rx="4.5" ry="3.8" fill="#c2456b"/><ellipse cx="60" cy="72.4" rx="2.6" ry="1.6" fill="#ff9dbb"/>'
    elif mouth == "openbig":
        mouth_s = '<ellipse cx="60" cy="70" rx="6" ry="5.2" fill="#bd3f66"/><ellipse cx="60" cy="72.8" rx="3.4" ry="2.2" fill="#ff9dbb"/>'
    elif mouth == "wavy":
        mouth_s = f'<path d="M55 70 q2.5 -2.6 5 0 q2.5 2.6 5 0" stroke="{e}" stroke-width="1.9" fill="none" stroke-linecap="round"/>'
    else:  # tongue
        mouth_s = (f'<path d="M56 68.5 q4 3 8 0" stroke="{e}" stroke-width="1.9" fill="none" stroke-linecap="round"/>'
                   '<path d="M57.5 71 q2.5 7 5 0 Z" fill="#ff8fb0"/>')

    extras = a["extras"]
    acc = ""
    stars = ""
    conf = ""
    trophy = ""
    ground = ""
    if extras == "zzz":
        acc = (f'<g class="zz_{k}" font-family="Noto Sans, DejaVu Sans, sans-serif" font-weight="800" fill="{accent}">'
               '<text x="94" y="43" font-size="13">z</text><text x="102" y="32" font-size="9">z</text></g>')
    elif extras == "sprout":
        acc = ('<g transform="translate(60 30)"><path d="M0,0 C-7,-6 -13,-5 -12,1 C-11,6 -4,5 0,2 Z" fill="#34d399"/>'
               '<path d="M0,0 C7,-6 13,-5 12,1 C11,6 4,5 0,2 Z" fill="#22c55e"/><circle cx="0" cy="2" r="1.6" fill="#166534"/></g>')
    elif extras == "plane":
        acc = ('<path d="M84 42 q6 -3 11 -8" stroke="#56c2ec" stroke-width="1.3" stroke-dasharray="2 3" fill="none"/>'
               '<g class="plane_{k}"><path d="M94 30 l16 -7 -7 16 -3.5 -6.5 z" fill="#ffffff" stroke="#56c2ec" stroke-width="1.1"/>'
               '<path d="M110 23 l-7 16" stroke="#56c2ec" stroke-width="1"/></g>')
    elif extras == "tie":
        acc = ('<path d="M60 89 l-4.5 4 4.5 13 4.5 -13 z" fill="#ef6f6f"/>'
               '<path d="M60 89 l-3 2.5 3 2 3 -2 z" fill="#d9534f"/>')
    elif extras == "cheer":
        stars = (_star(24, 44, 0.9, accent, f"sp_{k}") + _star(98, 40, 0.8, accent, f"sp_{k} sp2_{k}")
                 + _star(102, 84, 0.7, accent, f"sp_{k} sp3_{k}"))
    elif extras == "party":
        acc = ('<g transform="translate(60 9) rotate(-10)"><path d="M-12 24 L0 0 L12 24 Z" fill="#f9a8d4" stroke="#f472b6" stroke-width="1.2"/>'
               '<path d="M-6 24 L0 8 L6 24 Z" fill="#fbcfe8"/><circle cx="0" cy="0" r="3.2" fill="#fde68a"/></g>')
        stars = (_star(22, 38, 0.9, "#fde68a", f"sp_{k}") + _star(99, 34, 0.8, "#f9a8d4", f"sp_{k} sp2_{k}")
                 + _star(103, 80, 0.7, "#67e8f9", f"sp_{k} sp3_{k}") + _heart(28, 86, 1.0, "#f78fb3"))
        conf = "".join(
            f'<g class="conf_{k}" style="transform-box:fill-box;transform-origin:center">'
            f'<rect x="{x}" y="{y}" width="4.5" height="6.5" rx="1" fill="{col}" opacity="0.95"/></g>'
            for x, y, col in [(30, 20, "#f9a8d4"), (44, 12, "#fde68a"), (76, 10, "#67e8f9"), (92, 22, "#f472b6")])
        trophy = ('<g class="trophy_' + k + '" transform="translate(94 60)">'
                  '<path d="M-7,-9 H7 V-2 A7 7 0 0 1 -7 -2 Z" fill="#fcd34d" stroke="#f59e0b" stroke-width="1.3"/>'
                  '<path d="M-7,-7 q-6 0 -6 3.5 q0 3.5 6 3.5" fill="none" stroke="#f59e0b" stroke-width="1.3"/>'
                  '<path d="M7,-7 q6 0 6 3.5 q0 3.5 -6 3.5" fill="none" stroke="#f59e0b" stroke-width="1.3"/>'
                  '<rect x="-1.6" y="5" width="3.2" height="5" fill="#f59e0b"/>'
                  '<rect x="-5.5" y="10" width="11" height="3.4" rx="1" fill="#f59e0b"/>'
                  '<path d="M0,-6 l1.2,2.4 2.6,.2 -2,1.8 .6,2.6 -2.4,-1.4 -2.4,1.4 .6,-2.6 -2,-1.8 2.6,-.2 Z" fill="#fff7d6"/>'
                  '</g>')
    elif extras == "halo":
        acc = ('<ellipse cx="60" cy="18" rx="14" ry="5" fill="none" stroke="#fcd34d" stroke-width="3"/>'
               '<ellipse cx="60" cy="18" rx="14" ry="5" fill="none" stroke="#fde68a" stroke-width="1"/>'
               '<ellipse cx="33" cy="104" rx="10" ry="6" fill="#ffffff" opacity="0.9" transform="rotate(-22 33 104)"/>'
               '<ellipse cx="87" cy="104" rx="10" ry="6" fill="#ffffff" opacity="0.9" transform="rotate(22 87 104)"/>')
        ground = ('<ellipse cx="92" cy="110" rx="20" ry="4" fill="#c3cad8" opacity="0.45"/>'
                  '<g transform="translate(92 74)">'
                  '<rect x="-13" y="-2" width="26" height="30" rx="9" fill="#d7dce6" stroke="#aab2c4" stroke-width="1.5"/>'
                  '<rect x="-13" y="20" width="26" height="9" rx="3" fill="#c3cad8"/>'
                  '<text x="0" y="17" text-anchor="middle" font-family="Noto Sans, DejaVu Sans, sans-serif" '
                  'font-size="9" font-weight="800" fill="#5b6472">RIP</text></g>')

    blush = ('<ellipse cx="42" cy="69" rx="6" ry="3.2" fill="#ffb3c9" opacity="0.85"/>'
             '<ellipse cx="78" cy="69" rx="6" ry="3.2" fill="#ffb3c9" opacity="0.85"/>')

    inner_svg = (f'<g class="g_{k}">{ears}{body_el}{arms}{head}{eyes_wrap}{blush}'
                 f'{mouth_s}{acc}{conf}{stars}{trophy}</g>')
    if stage == "closed":
        inner_svg = f'<g transform="rotate(-13 60 76)">{inner_svg}</g>'
    inner_svg = inner_svg + ground

    bounce_anim = {"bounce": "bounce 1.9s ease-in-out infinite",
                   "party": "partyBounce 1.15s ease-in-out infinite",
                   "wobble": "wobble 2.8s ease-in-out infinite",
                   "none": "none"}[a["bounce"]]
    st = STATIC_STYLE.replace("__K__", k)
    st += f".g_{k}{{transform-box:fill-box;transform-origin:50% 100%;animation:{bounce_anim}}}"
    st += f".g_{k} *{{stroke-linejoin:round}}"
    if eyes in ("open", "lookup", "sparkle"):
        st += f".eyes_{k}{{transform-box:fill-box;transform-origin:center;animation:blink 4.3s infinite}}"
    if raised:
        st += (f".armL_{k},.armR_{k}{{transform-box:fill-box;transform-origin:50% 100%;animation:swing 1.1s ease-in-out infinite}}"
               f".armR_{k}{{animation:swingL 1.1s ease-in-out infinite}}")
    else:
        st += f".arm_{k}{{transform-box:fill-box;transform-origin:30% 10%;animation:swing 1.1s ease-in-out infinite}}"
    if stars:
        st += (f".sp_{k}{{transform-box:fill-box;transform-origin:center;animation:twinkle 1.7s ease-in-out infinite}}"
               f".sp2_{k}{{animation-delay:.5s}}.sp3_{k}{{animation-delay:1s}}")
    if conf:
        st += f".conf_{k}{{animation:confettiFall 2.2s linear infinite}}"
    if extras == "zzz":
        st += f".zz_{k}{{transform-box:fill-box;transform-origin:center;animation:floatZ 2.6s ease-in-out infinite}}"
    if extras == "plane":
        st += f".plane_{k}{{transform-box:fill-box;transform-origin:center;animation:planeDrift 3s ease-in-out infinite}}"

    label = STAGE_LABEL.get(stage, stage)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="120" height="120" '
            f'class="bunny-svg" role="img" aria-label="{esc(label)} stage bunny mascot">'
            f'<style>{st}</style>{inner_svg}</svg>')

def _plush_bunny(stage):
    """Plush full-body bunny in a 100x140 portrait canvas (standing or sitting)."""
    a = ART[stage]
    k = stage
    body, inner, accent, line = a["body"], a["inner"], a["accent"], a["line"]
    e = "#463a57"
    pose = "sit" if stage in ("notstarted", "closed") else "stand"
    raised = a["extras"] in ("cheer", "party")
    head_cy, head_rx, head_ry = 73, 35, 33

    if pose == "stand":
        ear_dx, ear_ry, ear_cy, ear_rot = 11, 15, 34, 8
        body_cy, body_rx, body_ry = 112, 11, 9
        feet = [(45, 124), (55, 124)]
        feet_rx, feet_ry = 3.8, 2.3
    else:
        ear_dx, ear_ry, ear_cy, ear_rot = 13, 14, 34, 14
        body_cy, body_rx, body_ry = 113, 12, 8
        feet = [(44, 122), (56, 122)]
        feet_rx, feet_ry = 4.5, 2.7

    lx, rx = 50 - ear_dx, 50 + ear_dx
    ears = (
        f'<g transform="rotate(-{ear_rot} {lx} {ear_cy})"><g class="earL_{k}">'
        f'<ellipse cx="{lx}" cy="{ear_cy}" rx="8.5" ry="{ear_ry}" fill="{body}" stroke="{line}" stroke-width="1.5"/>'
        f'<ellipse cx="{lx}" cy="{ear_cy+2}" rx="4" ry="{ear_ry-7}" fill="{inner}"/></g></g>'
        f'<g transform="rotate({ear_rot} {rx} {ear_cy})"><g class="earR_{k}">'
        f'<ellipse cx="{rx}" cy="{ear_cy}" rx="8.5" ry="{ear_ry}" fill="{body}" stroke="{line}" stroke-width="1.5"/>'
        f'<ellipse cx="{rx}" cy="{ear_cy+2}" rx="4" ry="{ear_ry-7}" fill="{inner}"/></g></g>'
    )
    _brx, _bry = max(2, body_rx - 9), max(2, body_ry - 8)
    belly = (f'<ellipse cx="50" cy="{body_cy+2}" rx="{_brx}" ry="{_bry}" fill="{inner}" opacity="0.95"/>')
    feet_svg = "".join(
        f'<ellipse cx="{fx}" cy="{fy}" rx="{feet_rx}" ry="{feet_ry}" fill="{body}" stroke="{line}" stroke-width="1.4"/>'
        f'<ellipse cx="{fx}" cy="{fy+0.5}" rx="{feet_rx-3.6}" ry="{feet_ry-2}" fill="#ffb3c9" opacity="0.7"/>'
        for fx, fy in feet)
    body_el = (f'<ellipse cx="50" cy="{body_cy}" rx="{body_rx}" ry="{body_ry}" fill="{body}" stroke="{line}" stroke-width="1.6"/>'
               f'{belly}{feet_svg}')

    if raised:
        arms = (f'<g transform="translate({50-body_rx+1} {body_cy-7}) rotate(28)"><g class="armL_{k}">'
                f'<ellipse cx="0" cy="-5.5" rx="2.8" ry="5.5" fill="{body}" stroke="{line}" stroke-width="1.2"/></g></g>'
                f'<g transform="translate({50+body_rx-1} {body_cy-7}) rotate(-28)"><g class="armR_{k}">'
                f'<ellipse cx="0" cy="-5.5" rx="2.8" ry="5.5" fill="{body}" stroke="{line}" stroke-width="1.2"/></g></g>')
    else:
        arms = (f'<ellipse cx="{50-body_rx+1}" cy="{body_cy-1}" rx="2.8" ry="4.2" fill="{body}" stroke="{line}" stroke-width="1.2"/>'
                f'<g transform="translate({50+body_rx-1} {body_cy-2}) rotate(-18)"><g class="arm_{k}">'
                f'<ellipse cx="0" cy="0" rx="2.8" ry="4.2" fill="{body}" stroke="{line}" stroke-width="1.2"/></g></g>')

    _top, _bot = head_cy - head_ry, head_cy + head_ry - 4
    _hxr, _hxl = 50 + head_rx, 50 - head_rx
    _hxr2, _hxl2 = 50 + head_rx + 9, 50 - head_rx - 9
    _chy = head_cy + head_ry*0.42
    head = (f'<path d="M50 {_top} '
            f'C{50 + head_rx*0.8:.1f} {_top} {_hxr} {head_cy - head_ry*0.45:.1f} {_hxr} {head_cy - head_ry*0.05:.1f} '
            f'C{_hxr2} {_chy:.1f} {50 + head_rx*0.7:.1f} {_bot} 50 {_bot} '
            f'C{50 - head_rx*0.7:.1f} {_bot} {_hxl2} {_chy:.1f} {_hxl} {head_cy - head_ry*0.05:.1f} '
            f'C{_hxl} {head_cy - head_ry*0.45:.1f} {50 - head_rx*0.8:.1f} {_top} 50 {_top} Z" '
            f'fill="{body}" stroke="{line}" stroke-width="1.8"/>')

    eyes = a["eyes"]
    ex1, ex2, ey = 38.6, 61.4, head_cy - 3
    if eyes == "open":
        eyes_g = (f'<ellipse cx="{ex1}" cy="{ey}" rx="4" ry="5.8" fill="{e}"/><ellipse cx="{ex2}" cy="{ey}" rx="4" ry="5.8" fill="{e}"/>'
                  f'<circle cx="{ex1-1.6}" cy="{ey-2.6}" r="1.6" fill="#fff"/><circle cx="{ex2-1.6}" cy="{ey-2.6}" r="1.6" fill="#fff"/>')
    elif eyes == "lookup":
        eyes_g = (f'<ellipse cx="{ex1}" cy="{ey-2}" rx="4.2" ry="6" fill="{e}"/><ellipse cx="{ex2}" cy="{ey-2}" rx="4.2" ry="6" fill="{e}"/>'
                  f'<circle cx="{ex1}" cy="{ey-4.6}" r="1.8" fill="#fff"/><circle cx="{ex2}" cy="{ey-4.6}" r="1.8" fill="#fff"/>')
    elif eyes == "sparkle":
        eyes_g = (f'<ellipse cx="{ex1}" cy="{ey}" rx="4.4" ry="6.2" fill="{e}"/><ellipse cx="{ex2}" cy="{ey}" rx="4.4" ry="6.2" fill="{e}"/>'
                  + _star(ex1, ey-1, 0.55, "#fff", "") + _star(ex2, ey-1, 0.55, "#fff", ""))
    elif eyes == "determined":
        eyes_g = (f'<path d="M{ex1-7} {ey-7} L{ex1+4} {ey-3}" stroke="{e}" stroke-width="2.8" stroke-linecap="round"/>'
                  f'<path d="M{ex2+7} {ey-7} L{ex2-4} {ey-3}" stroke="{e}" stroke-width="2.8" stroke-linecap="round"/>'
                  f'<ellipse cx="{ex1}" cy="{ey+1}" rx="3.6" ry="4.2" fill="{e}"/>'
                  f'<ellipse cx="{ex2}" cy="{ey+1}" rx="3.6" ry="4.2" fill="{e}"/>'
                  f'<circle cx="{ex1+1}" cy="{ey-0.5}" r="1.2" fill="#fff"/>'
                  f'<circle cx="{ex2-1}" cy="{ey-0.5}" r="1.2" fill="#fff"/>')
    elif eyes == "worried":
        eyes_g = (f'<ellipse cx="{ex1}" cy="{ey}" rx="5.5" ry="6.5" fill="#ffffff" stroke="{e}" stroke-width="1.2"/>'
                  f'<ellipse cx="{ex2}" cy="{ey}" rx="5.5" ry="6.5" fill="#ffffff" stroke="{e}" stroke-width="1.2"/>'
                  f'<circle cx="{ex1+1}" cy="{ey+1}" r="2.1" fill="{e}"/>'
                  f'<circle cx="{ex2-1}" cy="{ey+1}" r="2.1" fill="{e}"/>'
                  f'<path d="M{ex1-6} {ey-8} L{ex1+5} {ey-11}" stroke="{e}" stroke-width="1.8" stroke-linecap="round"/>'
                  f'<path d="M{ex2+6} {ey-8} L{ex2-5} {ey-11}" stroke="{e}" stroke-width="1.8" stroke-linecap="round"/>')
    elif eyes == "nervous":
        eyes_g = (f'<ellipse cx="{ex1}" cy="{ey}" rx="4" ry="5.8" fill="{e}"/>'
                  f'<ellipse cx="{ex2}" cy="{ey}" rx="4" ry="5.8" fill="{e}"/>'
                  f'<circle cx="{ex1-1.6}" cy="{ey-2.6}" r="1.6" fill="#fff"/>'
                  f'<circle cx="{ex2-1.6}" cy="{ey-2.6}" r="1.6" fill="#fff"/>'
                  f'<path d="M{ex1-6} {ey-8} L{ex1+5} {ey-11}" stroke="{e}" stroke-width="1.8" stroke-linecap="round"/>'
                  f'<path d="M{ex2+6} {ey-8} L{ex2-5} {ey-11}" stroke="{e}" stroke-width="1.8" stroke-linecap="round"/>')
    elif eyes == "happy":
        eyes_g = (f'<path d="M{ex1-6} {ey+1} q6 -8 12 0" stroke="{e}" stroke-width="2.8" fill="none" stroke-linecap="round"/>'
                  f'<path d="M{ex2-6} {ey+1} q6 -8 12 0" stroke="{e}" stroke-width="2.8" fill="none" stroke-linecap="round"/>')
    elif eyes == "sleepy":
        eyes_g = (f'<path d="M{ex1-5} {ey-1} q5 5 10 0" stroke="{e}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
                  f'<path d="M{ex2-5} {ey-1} q5 5 10 0" stroke="{e}" stroke-width="2.6" fill="none" stroke-linecap="round"/>')
    else:  # x
        eyes_g = (f'<g stroke="{e}" stroke-width="2.8" stroke-linecap="round">'
                  f'<path d="M{ex1-4} {ey-4} l8 8 M{ex1+4} {ey-4} l-8 8"/>'
                  f'<path d="M{ex2-4} {ey-4} l8 8 M{ex2+4} {ey-4} l-8 8"/></g>')
    eyes_wrap = f'<g class="eyes_{k}">{eyes_g}</g>'
    eyes_extra = ""
    if stage == "interview":
        eyes_extra = (f'<g class="squeeze_{k}" opacity="0" stroke="{e}" stroke-width="2.8" stroke-linecap="round">'
                      f'<path d="M{ex1-4} {ey-3} L{ex1+4} {ey+3}"/>'
                      f'<path d="M{ex2+4} {ey-3} L{ex2-4} {ey+3}"/></g>')

    mouth = a["mouth"]
    my = head_cy + 8
    if mouth == "smile":
        mouth_s = f'<path d="M45 {my-2} q5 4.6 10 0" stroke="{e}" stroke-width="2" fill="none" stroke-linecap="round"/>'
    elif mouth == "small":
        mouth_s = f'<path d="M47 {my-1} q3 2 6 0" stroke="{e}" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
    elif mouth == "open":
        mouth_s = f'<ellipse cx="50" cy="{my}" rx="4.2" ry="3.4" fill="#c2456b"/><ellipse cx="50" cy="{my+1.8}" rx="2.4" ry="1.5" fill="#ff9dbb"/>'
    elif mouth == "openbig":
        mouth_s = f'<ellipse cx="50" cy="{my-0.5}" rx="5.6" ry="4.8" fill="#bd3f66"/><ellipse cx="50" cy="{my+2}" rx="3.2" ry="2" fill="#ff9dbb"/>'
    elif mouth == "firm":
        mouth_s = (f'<path d="M45 {my-1} q5 1 10 0" stroke="{e}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
                   f'<path d="M45 {my-3.5} l10 0" stroke="{e}" stroke-width="1" opacity="0"/>')
    elif mouth == "m":
        mouth_s = (f'<path d="M45 {my} L48 {my-4} L50 {my-1} L52 {my-4} L55 {my}" '
                   f'stroke="{e}" stroke-width="1.9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    elif mouth == "wavy":
        mouth_s = f'<path d="M44 {my} q3 -2.4 6 0 q3 2.4 6 0" stroke="{e}" stroke-width="1.9" fill="none" stroke-linecap="round"/>'
    else:  # tongue
        mouth_s = (f'<path d="M46 {my-2} q4 3 8 0" stroke="{e}" stroke-width="1.9" fill="none" stroke-linecap="round"/>'
                   f'<path d="M47.5 {my+0.5} q2.5 7 5 0 Z" fill="#ff8fb0"/>')

    mouth_s = f'<g class="mouth_{k}">{mouth_s}</g>'
    mouth_extra = ""
    if stage == "notstarted":
        mouth_extra = (f'<g class="yawn_{k}" opacity="0">'
                       f'<ellipse cx="50" cy="{my}" rx="6.2" ry="7" fill="#bd3f66"/>'
                       f'<ellipse cx="50" cy="{my+2.8}" rx="3.3" ry="2.2" fill="#ff9dbb"/></g>')
    elif stage == "applied":
        mouth_extra = (f'<g class="warcry_{k}" opacity="0">'
                       f'<ellipse cx="50" cy="{my-0.5}" rx="7.4" ry="6.6" fill="#a83255"/>'
                       f'<ellipse cx="50" cy="{my+2.4}" rx="4.2" ry="2.6" fill="#ff8fb0"/></g>')
    elif stage == "closed":
        mouth_extra = (f'<g class="o_{k}" opacity="0">'
                       f'<ellipse cx="50" cy="{my}" rx="5" ry="6.4" fill="#bd3f66" stroke="{e}" stroke-width="1.1"/>'
                       f'<ellipse cx="50" cy="{my+3.6}" rx="2.8" ry="1.9" fill="#ff9dbb"/></g>')

    extras = a["extras"]
    acc = ""
    stars = ""
    conf = ""
    trophy = ""
    bill = ""
    skull = ""
    ground = ""
    if extras == "zzz":
        acc = (f'<g class="zz_{k}" font-family="Noto Sans, DejaVu Sans, sans-serif" font-weight="800" fill="{accent}">'
               '<text x="78" y="46" font-size="14">z</text><text x="86" y="34" font-size="10">z</text></g>')
    elif extras == "sprout":
        acc = ('<g transform="translate(50 41)"><path d="M0,0 C-7,-6 -13,-5 -12,1 C-11,6 -4,5 0,2 Z" fill="#34d399"/>'
               '<path d="M0,0 C7,-6 13,-5 12,1 C11,6 4,5 0,2 Z" fill="#22c55e"/><circle cx="0" cy="2" r="1.6" fill="#166534"/></g>')
    elif extras == "plane":
        acc = ('<path d="M68 54 q6 -3 11 -9" stroke="#56c2ec" stroke-width="1.3" stroke-dasharray="2 3" fill="none"/>'
               '<g class="plane_{k}"><path d="M80 40 l15 -6.5 -6.5 15 -3.2 -6 z" fill="#ffffff" stroke="#56c2ec" stroke-width="1.1"/>'
               '<path d="M95 33.5 l-6.5 15" stroke="#56c2ec" stroke-width="1"/></g>')
    elif extras == "tie":
        acc = ('<path d="M50 90 l-4 3.5 4 11 4 -11 z" fill="#ef6f6f"/>'
               '<path d="M50 90 l-2.6 2.2 2.6 1.8 2.6 -1.8 z" fill="#d9534f"/>')
    elif extras == "suit":
        top = _bot - 2
        acc = (f'<path d="M43 {top+2} q-5 0.6 -7.5 5.5 q3.5 -1.2 7.5 -1 Z" fill="#ffffff" stroke="#7f95af" stroke-width="1"/>'
               f'<path d="M57 {top+2} q5 0.6 7.5 5.5 q-3.5 -1.2 -7.5 -1 Z" fill="#ffffff" stroke="#7f95af" stroke-width="1"/>'
               f'<path d="M50 {top} L40 {top+3} L45 {top+12} Q50 {top+16} 55 {top+12} L60 {top+3} Z" fill="#ffffff" stroke="#cbd5e1" stroke-width="0.7"/>'
               f'<path d="M50 {top} L{50-9} {top+2.5} L{50-5} {top+11} L50 {top+6} Z" fill="#ffffff" stroke="#7f95af" stroke-width="1"/>'
               f'<path d="M50 {top} L{50+9} {top+2.5} L{50+5} {top+11} L50 {top+6} Z" fill="#ffffff" stroke="#7f95af" stroke-width="1"/>'
               f'<path d="M50 {top+2.4} l-2.4 2.2 2.4 2.2 2.4 -2.2 Z" fill="#4a9fe0" stroke="#2f7bb4" stroke-width="0.7"/>'
               f'<path d="M{50-2.4} {top+6.4} L50 {top+14} L{50+2.4} {top+6.4} Z" fill="#4a9fe0" stroke="#2f7bb4" stroke-width="0.7"/>')
    elif extras == "cheer":
        stars = (_star(17, 56, 0.9, accent, f"sp_{k}") + _star(84, 48, 0.8, accent, f"sp_{k} sp2_{k}")
                 + _star(86, 100, 0.7, accent, f"sp_{k} sp3_{k}"))
    elif extras == "party":
        acc = ('<g transform="translate(50 21) rotate(-10) scale(0.72)"><path d="M-12 26 L0 0 L12 26 Z" fill="#f9a8d4" stroke="#f472b6" stroke-width="1.2"/>'
               '<path d="M-6 26 L0 10 L6 26 Z" fill="#fbcfe8"/><circle cx="0" cy="0" r="3.2" fill="#fde68a"/></g>')
        stars = (_star(16, 58, 0.9, "#fde68a", f"sp_{k}") + _star(85, 50, 0.8, "#f9a8d4", f"sp_{k} sp2_{k}")
                 + _star(87, 102, 0.7, "#67e8f9", f"sp_{k} sp3_{k}") + _heart(20, 104, 1.0, "#f78fb3"))
        conf = "".join(
            f'<g class="conf_{k}" style="transform-box:fill-box;transform-origin:center">'
            f'<rect x="{x}" y="{y}" width="4.5" height="6.5" rx="1" fill="{col}" opacity="0.95"/></g>'
            for x, y, col in [(22, 16, "#f9a8d4"), (40, 10, "#fde68a"), (62, 8, "#67e8f9"), (80, 16, "#f472b6")])
        trophy = ('<g class="trophy_' + k + '" transform="translate(84 112)">'
                  '<path d="M-7,-9 H7 V-2 A7 7 0 0 1 -7 -2 Z" fill="#fcd34d" stroke="#f59e0b" stroke-width="1.3"/>'
                  '<path d="M-7,-7 q-6 0 -6 3.5 q0 3.5 6 3.5" fill="none" stroke="#f59e0b" stroke-width="1.3"/>'
                  '<path d="M7,-7 q6 0 6 3.5 q0 3.5 -6 3.5" fill="none" stroke="#f59e0b" stroke-width="1.3"/>'
                  '<rect x="-1.6" y="5" width="3.2" height="5" fill="#f59e0b"/>'
                  '<rect x="-5.5" y="10" width="11" height="3.4" rx="1" fill="#f59e0b"/>'
                  '<path d="M0,-6 l1.2,2.4 2.6,.2 -2,1.8 .6,2.6 -2.4,-1.4 -2.4,1.4 .6,-2.6 -2,-1.8 2.6,-.2 Z" fill="#fff7d6"/>'
                  '</g>')
        bill = (f'<g class="bill_{k}" opacity="0"><g transform="translate(14 40) rotate(-12)">'
                '<rect x="-11" y="-7" width="22" height="14" rx="2" fill="#86efac" stroke="#16a34a" stroke-width="1.2"/>'
                '<rect x="-8" y="-4" width="16" height="8" rx="1" fill="none" stroke="#22c55e" stroke-width="0.7" opacity="0.8"/>'
                '<circle cx="0" cy="0" r="4.2" fill="#dcfce7" stroke="#16a34a" stroke-width="0.8"/>'
                '<text x="0" y="2.6" text-anchor="middle" font-family="Noto Sans, DejaVu Sans, sans-serif" '
                'font-size="6.5" font-weight="900" fill="#15803d">$</text>'
                '</g></g>')
    elif extras == "halo":
        wy = head_cy - 16
        wing = "M0 0 C-3.5 -3.8 -9 -4.6 -12 -1 C-8.1 -1.4 -7.1 0 -8.1 2.9 C-5.6 0.9 -4.1 2.2 -4.6 4.6 C-2.1 2.9 -0.8 2.9 0 1.5 Z"
        acc = ('<ellipse cx="50" cy="32" rx="13" ry="4.8" fill="none" stroke="#fcd34d" stroke-width="3"/>'
               '<ellipse cx="50" cy="32" rx="13" ry="4.8" fill="none" stroke="#fde68a" stroke-width="1"/>'
               f'<path d="{wing}" transform="translate(13 {wy})" fill="#eef2f8" stroke="#9aa6ba" stroke-width="1.3"/>'
               f'<path d="{wing}" transform="translate(87 {wy}) scale(-1 1)" fill="#eef2f8" stroke="#9aa6ba" stroke-width="1.3"/>')
        ground = ('<ellipse cx="84" cy="138" rx="18" ry="3.6" fill="#c3cad8" opacity="0.45"/>'
                  '<g transform="translate(84 104)">'
                  '<rect x="-13" y="-2" width="26" height="32" rx="10" fill="#d7dce6" stroke="#aab2c4" stroke-width="1.5"/>'
                  '<rect x="-13" y="21" width="26" height="9" rx="3" fill="#c3cad8"/>'
                  '<text x="0" y="18" text-anchor="middle" font-family="Noto Sans, DejaVu Sans, sans-serif" '
                  'font-size="9.5" font-weight="800" fill="#5b6472">RIP</text></g>')
        skull = (f'<g class="skull_{k}" opacity="0"><g transform="translate(52 124) scale(1.6)">'
                 '<circle cx="0" cy="0" r="10.5" fill="#a855f7" opacity="0.18"/>'
                 '<circle cx="0" cy="0" r="7.5" fill="#c084fc" opacity="0.22"/>'
                 '<path d="M0 -6.4 C4.4 -6.4 6.8 -3.6 6.8 0 C6.8 2.5 5.4 3.9 4.4 4.9 L4.4 7.2 L-4.4 7.2 L-4.4 4.9 C-5.4 3.9 -6.8 2.5 -6.8 0 C-6.8 -3.6 -4.4 -6.4 0 -6.4 Z" fill="#f8fbff" stroke="#c7d2fe" stroke-width="0.9"/>'
                 '<ellipse cx="-2.4" cy="-0.6" rx="1.6" ry="2" fill="#4c1d95"/>'
                 '<ellipse cx="2.4" cy="-0.6" rx="1.6" ry="2" fill="#4c1d95"/>'
                 '<path d="M0 2.2 L-0.8 3.5 L0.8 3.5 Z" fill="#4c1d95"/>'
                 '<path d="M-3 5.2 L-3 7.2 M-1 5.2 L-1 7.2 M1 5.2 L1 7.2 M3 5.2 L3 7.2" stroke="#a5b4d4" stroke-width="0.5"/>'
                 '</g></g>')

    blush = (f'<ellipse cx="28" cy="{head_cy+10}" rx="7.5" ry="4" fill="#ffb3c9" opacity="0.85"/>'
             f'<ellipse cx="72" cy="{head_cy+10}" rx="7.5" ry="4" fill="#ffb3c9" opacity="0.85"/>')

    sweat = ""
    if stage == "interview":
        sweat = (f'<g transform="translate(71 49) scale(1.6)"><g class="sweat_{k}">'
                 '<path d="M0 -8 C4 -3 5.5 3 0 5.5 C-5.5 3 -4 -3 0 -8 Z" fill="#8fd8f6" stroke="#38aede" stroke-width="1"/>'
                 '<ellipse cx="-1.3" cy="-1" rx="1.2" ry="1.8" fill="#eafaff"/></g></g>')

    # tiny floating sword for Applied
    sword = ""
    if stage == "applied":
        sword = (f'<g transform="translate(15 108) rotate(-22)"><g class="sword_{k}">'
                 '<path d="M0 -15 C3.2 -14 4 -11.5 4 -8.5 L4 4 L-4 4 L-4 -8.5 C-4 -11.5 -3.2 -14 0 -15 Z" fill="#e2ebf7" stroke="#8fa3bd" stroke-width="1"/>'
                 '<path d="M0 -12.5 C1.8 -11.8 2.3 -9.8 2.3 -7.5 L2.3 2.5 L-2.3 2.5 L-2.3 -7.5 C-2.3 -9.8 -1.8 -11.8 0 -12.5 Z" fill="#f6fafe" opacity="0.9"/>'
                 '<path d="M0 -9 L0 4" stroke="#c3d3e6" stroke-width="0.7"/>'
                 '<rect x="-7" y="4" width="14" height="4" rx="2" fill="#f5c542" stroke="#d6a52f" stroke-width="1"/>'
                 '<rect x="-2.4" y="8" width="4.8" height="8" rx="2" fill="#8b5a2b"/>'
                 '<circle cx="0" cy="18" r="2.8" fill="#f5c542" stroke="#d6a52f" stroke-width="1"/>'
                 '</g></g>')

    # geek glasses: broken and floating for Closed, round and intact for everyone else
    gr = 9.6
    if stage == "closed":
        shard_fill = ('fill="#e6f6fd" fill-opacity="0.9" stroke="#6b8aa8" stroke-width="0.9"')
        glasses = (
            f'<g transform="translate(16 -46) rotate(18 50 72)"><g class="broken_{k}">'
            '<g transform="translate(38 69) rotate(-30)" fill="#bfe3ef" fill-opacity="0.08" '
            'stroke="#3b4a63" stroke-width="2.4">'
            '<circle r="9.6"/>'
            '<path d="M-7 -4 l3.5 3.5 -2.5 2.5 4 3" fill="none" stroke-width="1.6"/>'
            '<path d="M-9.6 0 l-5 -2" fill="none"/>'
            '<circle cx="-3" cy="-3.5" r="1.4" fill="#ffffff" fill-opacity="0.8" stroke="none"/>'
            '</g>'
            '<g transform="translate(63 73) rotate(24)" fill="#bfe3ef" fill-opacity="0.08" '
            'stroke="#3b4a63" stroke-width="2.4">'
            '<circle r="9.6"/>'
            '<path d="M5 -5 l-3 4 2.5 2 -3.5 3" fill="none" stroke-width="1.6"/>'
            '<path d="M9.6 0 l5 -2" fill="none"/>'
            '<circle cx="3" cy="-3.5" r="1.4" fill="#ffffff" fill-opacity="0.8" stroke="none"/>'
            '</g>'
            '<path d="M47 62 l5 -1.5 1.5 3 -4 2 Z" fill="#bfe3ef" fill-opacity="0.25" '
            'stroke="#3b4a63" stroke-width="1.3"/>'
            '</g></g>'
            # broken glass bits projecting out to the right of the glasses
            f'<g class="shard_{k}"><path d="M72 15 l5.4 -1.2 1.2 3.6 -5.4 1.2 Z" {shard_fill}/></g>'
            f'<g class="shard_{k} shard2_{k}"><path d="M84 22 l5 -2 1.8 3.6 -4.6 1.6 Z" {shard_fill}/></g>'
            f'<g class="shard_{k} shard3_{k}"><path d="M92 34 l3.6 1 .8 3.8 -3.8 -.8 Z" {shard_fill}/></g>'
            f'<g class="shard_{k} shard2_{k}"><path d="M80 48 l5 .8 -.8 3.8 -4.2 -1.4 Z" {shard_fill}/></g>'
            f'<g class="shard_{k} shard3_{k}"><path d="M90 52 l3.6 1.6 -1.6 3.6 -3.4 -2 Z" {shard_fill}/></g>'
            f'<g class="shard_{k}"><path d="M86 60 l4.4 1.2 -1 3.8 -3.6 -2.4 Z" {shard_fill}/></g>')
    else:
        glasses = (f'<g class="glasses_{k}" fill="#bfe3ef" fill-opacity="0.10" stroke="#3b4a63" stroke-width="2.4">'
                   f'<circle cx="{ex1}" cy="{ey}" r="{gr}"/>'
                   f'<circle cx="{ex2}" cy="{ey}" r="{gr}"/>'
                   f'<path d="M{ex1+gr} {ey} L{ex2-gr} {ey}" fill="none"/>'
                   f'<path d="M{ex1-gr} {ey-1} L{ex1-gr-8} {ey-5}" fill="none"/>'
                   f'<path d="M{ex2+gr} {ey-1} L{ex2+gr+8} {ey-5}" fill="none"/>'
                   f'</g>'
                   f'<circle cx="{ex1-3.2}" cy="{ey-3.2}" r="1.5" fill="#ffffff" opacity="0.75"/>'
                   f'<circle cx="{ex2-3.2}" cy="{ey-3.2}" r="1.5" fill="#ffffff" opacity="0.75"/>')

    # extra light sparks around every bunny
    sparks = "".join([
        _star(12, 52, 0.6, accent, f"spk_{k}"),
        _star(88, 50, 0.55, "#eaf2ff", f"spk_{k}"),
        _star(9, 88, 0.5, "#eaf2ff", f"spk_{k}"),
        _star(91, 88, 0.6, accent, f"spk_{k}"),
        _star(28, 28, 0.5, accent, f"spk_{k}"),
        _star(72, 27, 0.45, "#eaf2ff", f"spk_{k}"),
        _star(50, 21, 0.4, accent, f"spk_{k}"),
        _star(15, 114, 0.5, "#eaf2ff", f"spk_{k}"),
        _star(85, 114, 0.55, accent, f"spk_{k}"),
    ])

    glasses_back = "" if stage == "closed" else glasses
    glasses_front = glasses if stage == "closed" else ""
    if stage == "closed":
        # head + face + halo/wings drift left on hover, opposite the rightward broken glasses
        face = f'{ears}{head}{eyes_wrap}{eyes_extra}{blush}{mouth_s}{mouth_extra}{sweat}{acc}'
        inner_svg = (f'<g class="g_{k}"><g class="head_{k}">{face}</g>'
                     f'{conf}{stars}{sword}{trophy}{bill}{sparks}{glasses_front}</g>')
    else:
        inner_svg = (f'<g class="g_{k}">{ears}{head}{eyes_wrap}{eyes_extra}{blush}{glasses_back}'
                     f'{mouth_s}{mouth_extra}{sweat}{acc}{conf}{stars}{sword}{trophy}{bill}{sparks}{glasses_front}</g>')
    if stage == "closed":
        inner_svg = f'<g transform="rotate(-10 50 80)">{inner_svg}</g>'
    inner_svg = inner_svg + ground + skull

    bounce_anim = {"bounce": "bounce 1.9s ease-in-out infinite",
                   "party": "partyBounce 1.15s ease-in-out infinite",
                   "wobble": "wobble 2.8s ease-in-out infinite",
                   "none": "none"}[a["bounce"]]
    if stage == "interview":
        bounce_anim = "shakeWorry .5s ease-in-out infinite"
    st = STATIC_STYLE.replace("__K__", k)
    st += f".g_{k}{{transform-box:fill-box;transform-origin:50% 100%;animation:{bounce_anim}}}"
    st += f".g_{k} *{{stroke-linejoin:round}}"
    if eyes in ("open", "lookup", "sparkle", "nervous"):
        st += f".eyes_{k}{{transform-box:fill-box;transform-origin:center;animation:blink 4.3s infinite}}"
    if raised:
        st += (f".armL_{k},.armR_{k}{{transform-box:fill-box;transform-origin:50% 100%;animation:swing 1.1s ease-in-out infinite}}"
               f".armR_{k}{{animation:swingL 1.1s ease-in-out infinite}}")
    else:
        st += f".arm_{k}{{transform-box:fill-box;transform-origin:30% 10%;animation:swing 1.1s ease-in-out infinite}}"
    if stars:
        st += (f".sp_{k}{{transform-box:fill-box;transform-origin:center;animation:twinkle 1.7s ease-in-out infinite}}"
               f".sp2_{k}{{animation-delay:.5s}}.sp3_{k}{{animation-delay:1s}}")
    if sparks:
        st += f".spk_{k}{{animation:twinkle 2.1s ease-in-out infinite}}"
    if sword:
        st += f".sword_{k}{{transform-box:fill-box;transform-origin:50% 50%;animation:floatSword 2.6s ease-in-out infinite}}"
    if stage == "closed":
        st += f".broken_{k}{{transform-box:fill-box;transform-origin:center;animation:brokenFloat 3s ease-in-out infinite}}"
        st += f".shard_{k}{{transform-box:fill-box;transform-origin:center;animation:shardFloat 3.2s ease-in-out infinite}}"
        st += f".shard2_{k}{{animation-delay:.8s}}.shard3_{k}{{animation-delay:1.5s}}"
    if conf:
        st += f".conf_{k}{{animation:confettiFall 2.2s linear infinite}}"
    if extras == "zzz":
        st += f".zz_{k}{{transform-box:fill-box;transform-origin:center;animation:floatZ 2.6s ease-in-out infinite}}"
    if extras == "plane":
        st += f".plane_{k}{{transform-box:fill-box;transform-origin:center;animation:planeDrift 3s ease-in-out infinite}}"
    if stage == "interview":
        st += f".sweat_{k}{{transform-box:fill-box;transform-origin:50% 30%;animation:sweatDrop 2.4s ease-in-out infinite}}"

    label = STAGE_LABEL.get(stage, stage)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 140" width="100" height="140" '
            f'class="bunny-svg" role="img" aria-label="{esc(label)} stage plush bunny mascot">'
            f'<style>{st}</style>{inner_svg}</svg>')

make_bunny = _plush_bunny

def static_bunny(stage):
    import re
    return re.sub(r"<style>.*?</style>", "", make_bunny(stage), count=1, flags=re.S)

BUNNIES_DIR = OUT / "bunnies"
BUNNIES_DIR.mkdir(parents=True, exist_ok=True)
for _bk in ART:
    (BUNNIES_DIR / f"{_bk}.svg").write_text(make_bunny(_bk), encoding="utf-8")

KANBAN_COLS = [
    ("notstarted", "Not Started"),
    ("prepared", "Prepared / Unconfirmed"),
    ("applied", "Applied"),
    ("interview", "Interview"),
    ("next", "Next Round"),
    ("offer", "Offer"),
    ("closed", "Closed"),
]

def kanban_card(p):
    color = status_color(p)
    fu = p.get("followup")
    follow = ""
    if fu:
        follow = (f'<div class="kfollow">{mini_followup_svg(46, 30)}'
                  f'<span>Follow-up sent · {esc(fu["channel"])}</span></div>')
    return f'''<a class="kcard" href="charts/{p["slug"]}.svg" target="_blank" style="--c:{color}">
      <div class="kcomp">{esc(p["company"])}</div>
      <div class="krole">{esc(p["role"])}</div>
      <div class="kstat">{esc(p["status"])}</div>
      {follow}
    </a>'''

def kanban_col(key, label):
    items = [p for p in PROCESSES if p["stage"] == key]
    color = COLORS.get(key, MUTED)
    cards = "".join(kanban_card(p) for p in items) or '<div class="kempty">-</div>'
    bunny = make_bunny(key)
    return f'''<div class="kcol" style="--c:{color}">
      <div class="khead"><span class="dot" style="background:{color}"></span>{esc(label)} <span class="kcount">{len(items)}</span><span class="bunny bunny-{key}">{bunny}</span></div>
      {cards}
    </div>'''

def gallery_card(p):
    color = status_color(p)
    return f'''<figure class="gcard" style="--c:{color}">
      <div class="ginline">{make_svg(p)}</div>
      <figcaption><a href="charts/{p["slug"]}.svg" target="_blank">{esc(p["folder"])}</a></figcaption>
    </figure>'''

next_actions = [p for p in PROCESSES if p["stage"] in ("applied", "interview", "next", "offer")]
na_rows = "".join(
    f'''<li><span class="dot" style="background:{status_color(p)}"></span><b>{esc(p["company"])}</b> - {esc(p["next"])}</li>'''
    for p in next_actions
)

CSS = """
:root{
  --bg:#070b16; --panel:#0f172a; --panel2:#131d34; --line:#1e293b;
  --text:#e2e8f0; --sub:#94a3b8; --violet:#a78bfa; --sky:#38bdf8;
  --amber:#fbbf24; --cyan:#22d3ee; --green:#34d399; --red:#f87171; --slate:#64748b;
}
*{box-sizing:border-box}
body{
  margin:0; padding:40px clamp(16px,4vw,56px) 64px;
  font-family:"Noto Sans","DejaVu Sans",system-ui,sans-serif;
  color:var(--text);
  background:
    radial-gradient(1200px 600px at 12% -10%, rgba(124,58,237,.28), transparent 60%),
    radial-gradient(1000px 500px at 100% 0%, rgba(34,211,238,.16), transparent 55%),
    var(--bg);
  min-height:100vh;
}
h1,h2,h3{margin:0}
.hero{display:flex;flex-wrap:wrap;gap:20px;align-items:flex-end;justify-content:space-between;margin-bottom:34px}
.hero h1{font-size:clamp(30px,4.5vw,52px);font-weight:900;letter-spacing:-1px;
  background:linear-gradient(100deg,#a78bfa,#22d3ee 55%,#34d399);-webkit-background-clip:text;background-clip:text;color:transparent}
.hero p{color:var(--sub);margin:8px 0 0;font-size:15px}
.stamp{font-size:13px;color:var(--sub);border:1px solid var(--line);padding:10px 16px;border-radius:999px;background:rgba(15,23,42,.6)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:16px;margin-bottom:34px}
.kpi{background:linear-gradient(160deg,var(--panel),var(--panel2));border:1px solid var(--line);border-radius:18px;padding:20px;
  position:relative;overflow:hidden}
.kpi:before{content:"";position:absolute;inset:0 auto auto 0;width:100%;height:4px;background:var(--c)}
.kpi-val{font-size:38px;font-weight:900;color:var(--c);line-height:1}
.kpi-label{margin-top:30px;font-weight:700;font-size:14px}
.kpi-sub{color:var(--sub);font-size:12px;margin-top:3px}
.section{margin:40px 0}
.section h2{font-size:22px;font-weight:800;margin-bottom:16px;display:flex;align-items:center;gap:10px}
.section h2:before{content:"";width:6px;height:22px;border-radius:3px;background:linear-gradient(#a78bfa,#22d3ee)}
.panel{background:linear-gradient(160deg,var(--panel),var(--panel2));border:1px solid var(--line);border-radius:20px;padding:24px}
.two{display:grid;grid-template-columns:1.3fr 1fr;gap:20px}
@media(max-width:820px){.two{grid-template-columns:1fr}}
.frow{display:flex;align-items:center;gap:14px;margin:11px 0}
.flabel{width:190px;font-size:14px;display:flex;align-items:center;gap:9px;font-weight:600}
.kbunny{position:absolute;top:14px;right:8px;width:72px;height:72px;border-radius:50%;background:#070d19;border:2px solid var(--c);box-shadow:0 8px 18px rgba(0,0,0,.42),inset 0 0 0 1px rgba(255,255,255,.06);display:flex;align-items:center;justify-content:center;overflow:hidden;pointer-events:auto;z-index:2;transition:transform .22s cubic-bezier(.2,.8,.2,1),box-shadow .22s ease;will-change:transform}
.kbunny:hover{transform:scale(1.1);box-shadow:0 12px 26px rgba(0,0,0,.5),0 0 0 4px rgba(255,255,255,.06),inset 0 0 0 1px rgba(255,255,255,.08);z-index:3}
.kbunny svg{width:50px;height:70px;display:block;overflow:visible}
.kbunny .g_notstarted,.kbunny .g_next{transform-box:fill-box;transform-origin:50% 100%}
.kbunny .earL_prepared,.kbunny .earR_prepared{transform-box:fill-box;transform-origin:50% 88%}
.kbunny:not(:hover) svg *{animation:none!important}
@media(max-width:560px){.flabel{width:180px;font-size:13px;gap:7px}}
.ftrack{flex:1;background:#0a1122;border-radius:999px;height:26px;overflow:hidden;border:1px solid var(--line)}
.ffill{height:100%;border-radius:999px;display:flex;align-items:center;justify-content:flex-end;padding-right:10px;
  font-size:13px;font-weight:800;color:#060a13;min-width:34px;transition:width .4s}
.dot{width:11px;height:11px;border-radius:50%;flex:0 0 auto;display:inline-block}
ul.actions{list-style:none;padding:0;margin:0}
ul.actions li{display:flex;align-items:flex-start;gap:10px;padding:11px 0;border-bottom:1px dashed var(--line);font-size:14px;color:#cbd5e1}
ul.actions li:last-child{border-bottom:0}
.kanban{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;align-items:start}
.kcol{background:rgba(10,17,34,.7);border:1px solid var(--line);border-radius:16px;padding:14px;border-top:3px solid var(--c)}
.khead{font-weight:800;font-size:14px;display:flex;align-items:center;gap:8px;margin-bottom:12px}
.bunny{width:46px;height:64px;flex:0 0 46px;margin-left:2px;filter:drop-shadow(0 6px 10px rgba(0,0,0,.28))}
.bunny .bunny-svg{width:100%;height:100%;display:block;overflow:visible}
.bunny-offer{width:54px;height:76px;flex-basis:54px;filter:drop-shadow(0 7px 14px rgba(244,114,182,.45))}
.bunny-next{width:50px;height:70px;flex-basis:50px}
.bunny-closed{width:46px;height:64px;flex-basis:46px;opacity:.92;filter:grayscale(.3) drop-shadow(0 4px 8px rgba(0,0,0,.3))}
.bunny-notstarted{width:42px;height:58px;flex-basis:42px;opacity:.85}
.mouth_notstarted,.mouth_applied,.mouth_closed,.eyes_interview{transition:opacity .12s}
:is(.bunny-prepared,.kbunny-prepared):hover .earL_prepared{animation:earLFast .22s ease-in-out infinite}
:is(.bunny-prepared,.kbunny-prepared):hover .earR_prepared{animation:earRFast .22s ease-in-out infinite .07s}
@keyframes earLFast{0%,100%{transform:rotate(-9deg)}50%{transform:rotate(9deg)}}
@keyframes earRFast{0%,100%{transform:rotate(9deg)}50%{transform:rotate(-9deg)}}
:is(.bunny-notstarted,.kbunny-notstarted):hover .g_notstarted{animation:yawnStretch 2.8s ease-in-out infinite}
@keyframes yawnStretch{0%,100%{transform:translateY(0) scaleY(1)}30%,70%{transform:translateY(-2px) scaleY(1.015)}}
.yawn_notstarted{transform-box:fill-box;transform-origin:50% 0;opacity:0;transition:opacity .12s}
:is(.bunny-notstarted,.kbunny-notstarted):hover .mouth_notstarted{opacity:0}
:is(.bunny-notstarted,.kbunny-notstarted):hover .yawn_notstarted{opacity:1;animation:yawnOpen 2.8s ease-in-out infinite}
@keyframes yawnOpen{0%,100%{transform:scaleY(.22)}25%,72%{transform:scaleY(1)}}
:is(.bunny-applied,.kbunny-applied):hover .mouth_applied{opacity:0}
.warcry_applied{transform-box:fill-box;transform-origin:50% 0;opacity:0;transition:opacity .1s}
:is(.bunny-applied,.kbunny-applied):hover .warcry_applied{opacity:1;animation:warcryYell .38s ease-in-out infinite}
@keyframes warcryYell{0%,100%{transform:scaleY(.9) scaleX(1)}50%{transform:scaleY(1.08) scaleX(1.04)}}
:is(.bunny-applied,.kbunny-applied):hover .sword_applied{transform-box:fill-box;transform-origin:50% 85%;animation:swordSlash .62s ease-in-out infinite}
@keyframes swordSlash{0%,100%{transform:rotate(-16deg) translateY(0)}32%{transform:rotate(-52deg) translateY(-2px)}62%{transform:rotate(46deg) translateY(-3px)}}
.squeeze_interview{opacity:0;transition:opacity .12s}
:is(.bunny-interview,.kbunny-interview):hover .eyes_interview{opacity:0}
:is(.bunny-interview,.kbunny-interview):hover .squeeze_interview{opacity:1}
:is(.bunny-next,.kbunny-next):hover .g_next{animation:happyJump .68s ease-in-out infinite}
@keyframes happyJump{0%,100%{transform:translateY(0)}18%{transform:translateY(3px) scaleY(.97)}45%{transform:translateY(-13px) scaleY(1.02)}62%{transform:translateY(0)}78%{transform:translateY(-5px)}90%{transform:translateY(0)}}
:is(.bunny-offer,.kbunny-offer):hover{filter:drop-shadow(0 0 8px rgba(252,211,77,.95)) drop-shadow(0 0 18px rgba(249,168,212,.8));animation:offerGlow 1.1s ease-in-out infinite}
@keyframes offerGlow{0%,100%{filter:drop-shadow(0 0 5px rgba(252,211,77,.8)) drop-shadow(0 0 12px rgba(249,168,212,.6))}50%{filter:drop-shadow(0 0 11px rgba(252,211,77,1)) drop-shadow(0 0 24px rgba(249,168,212,.95))}}
.bill_offer{transform-box:fill-box;transform-origin:center;opacity:0;transition:opacity .15s}
:is(.bunny-offer,.kbunny-offer):hover .bill_offer{opacity:1;animation:billPop .85s ease-in-out infinite}
@keyframes billPop{0%,100%{transform:translateY(0) scale(1) rotate(0)}50%{transform:translateY(-4px) scale(1.08) rotate(5deg)}}
.skull_closed{transform-box:fill-box;transform-origin:center;opacity:0;transition:opacity .18s}
:is(.bunny-closed,.kbunny-closed):hover .skull_closed{opacity:1;filter:drop-shadow(0 0 4px rgba(168,85,247,.9)) drop-shadow(0 0 12px rgba(139,92,246,.65));animation:skullFloat 2.6s ease-in-out infinite}
@keyframes skullFloat{0%,100%{transform:translateY(0) scale(1);filter:drop-shadow(0 0 3px rgba(168,85,247,.75)) drop-shadow(0 0 9px rgba(139,92,246,.55))}50%{transform:translateY(-3px) scale(1.07);filter:drop-shadow(0 0 6px rgba(192,132,252,1)) drop-shadow(0 0 18px rgba(168,85,247,.9))}}
.broken_closed{transform-box:fill-box;transform-origin:center}
:is(.bunny-closed,.kbunny-closed):hover .broken_closed{animation:brokenAway 2.4s ease-in-out infinite}
@keyframes brokenAway{0%,100%{transform:translate(0,0) rotate(-1.5deg)}50%{transform:translate(24px,-8px) rotate(16deg)}}
.o_closed{transform-box:fill-box;transform-origin:50% 0;opacity:0;transition:opacity .12s}
:is(.bunny-closed,.kbunny-closed):hover .mouth_closed{opacity:0}
:is(.bunny-closed,.kbunny-closed):hover .o_closed{opacity:1;animation:mouthO 2.4s ease-in-out infinite}
@keyframes mouthO{0%,100%{transform:scale(.82,.88)}50%{transform:scale(1.06,1.12)}}
.head_closed{transform-box:fill-box;transform-origin:50% 100%}
:is(.bunny-closed,.kbunny-closed):hover .head_closed{animation:headDrift 2.4s ease-in-out infinite}
@keyframes headDrift{0%,100%{transform:translate(0,0) rotate(0)}50%{transform:translate(-12px,4px) rotate(-3deg)}}
.kbunny:hover svg *{animation-delay:.12s!important}
.kbunny:hover .mouth_notstarted,.kbunny:hover .yawn_notstarted,.kbunny:hover .mouth_applied,.kbunny:hover .warcry_applied,.kbunny:hover .eyes_interview,.kbunny:hover .squeeze_interview,.kbunny:hover .bill_offer,.kbunny:hover .skull_closed,.kbunny:hover .mouth_closed,.kbunny:hover .o_closed{transition-delay:.12s}
@media(prefers-reduced-motion:reduce){:is(.bunny,.kbunny) svg *{animation:none!important}:is(.bunny-offer,.kbunny-offer){animation:none!important}.kbunny{transition:none!important}.kbunny:hover{transform:none!important}}
.kcount{margin-left:auto;background:var(--c);color:#060a13;border-radius:999px;padding:1px 9px;font-size:12px}
.kcard{display:block;text-decoration:none;background:var(--panel2);border:1px solid var(--line);border-left:3px solid var(--c);
  border-radius:12px;padding:11px 12px;margin-bottom:9px;transition:transform .12s,border-color .12s}
.kcard:hover{transform:translateY(-2px);border-color:var(--c)}
.kcomp{font-weight:800;font-size:13.5px;color:var(--text)}
.krole{font-size:11.5px;color:var(--sub);margin:2px 0 6px}
.kstat{font-size:11px;color:var(--c);font-weight:700}
.kfollow{display:flex;align-items:center;gap:6px;margin-top:7px;font-size:10.5px;font-weight:700;color:var(--c)}
.kfollow svg{flex:none}
.kempty{color:var(--slate);font-size:13px;padding:8px 2px}
.gallery{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:20px}
.gcard{margin:0;background:linear-gradient(160deg,var(--panel),var(--panel2));border:1px solid var(--line);
  border-radius:18px;padding:12px;border-top:3px solid var(--c)}
.ginline svg{width:100%;height:auto;display:block;border-radius:12px}
.gcard figcaption{color:var(--sub);font-size:12.5px;margin-top:8px;padding-left:4px}
.gcard figcaption a{color:inherit;text-decoration:none}
.gcard figcaption a:hover{color:var(--text)}
.legend{display:flex;flex-wrap:wrap;gap:14px;margin-top:8px}
.leg{display:flex;align-items:center;gap:8px;font-size:13px;color:var(--sub)}
footer{margin-top:52px;color:var(--slate);font-size:12.5px;text-align:center}
@media print{
  body{background:#fff;color:#0b1020;padding:18px}
  .hero h1{color:#4c1d95;-webkit-text-fill-color:#4c1d95}
  .panel,.kpi,.gcard,.kcol,.kcard{background:#fff!important;border-color:#cbd5e1!important;color:#0b1020!important}
  .stamp{background:#fff;color:#334155}
  .kpi-label,.kcomp{color:#0b1020!important}
  .gallery{grid-template-columns:1fr 1fr}
  a{color:inherit;text-decoration:none}
}
"""

cards_kpi = "".join([
    kpi("Total processes", total, "#a78bfa", "folders tracked", "next"),
    kpi("Active", active, "#38bdf8", "applied or beyond", "applied"),
    kpi("Interviews in play", interviews_play, "#fbbf24", "schedule or waiting", "interview"),
    kpi("Offers", offer, "#34d399", "none yet", "offer"),
    kpi("Closed", closed, "#f87171", "not selected", "closed"),
    kpi("Prepared", prepared, "#818cf8", "unconfirmed", "prepared"),
    kpi("Not started", notstarted, "#64748b", "empty folders", "notstarted"),
])

funnel_rows = "".join([
    funnel_row("Prepared / unconfirmed", prepared, COLORS["prepared"]),
    funnel_row("Applied", applied, COLORS["applied"]),
    funnel_row("Interview", interview, COLORS["interview"]),
    funnel_row("Next round", nextr, COLORS["next"]),
    funnel_row("Offer", offer, COLORS["offer"]),
    funnel_row("Closed (not selected)", closed, COLORS["closed"]),
    funnel_row("Not started", notstarted, COLORS["notstarted"]),
])

kanban_html = "".join(kanban_col(k, l) for k, l in KANBAN_COLS)
gallery_html = "".join(gallery_card(p) for p in PROCESSES)

legend_html = "".join(
    f'<span class="leg"><span class="dot" style="background:{COLORS[k]}"></span>{esc(l)}</span>'
    for k, l in [("notstarted", "Not started"), ("prepared", "Prepared/unconfirmed"),
                 ("applied", "Applied"), ("interview", "Interview"),
                 ("next", "Next round"), ("offer", "Offer"), ("closed", "Closed")]
)

DASH = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Job Search Dashboard - Candidacy Progress</title>
<style>{CSS}</style>
</head>
<body>
<div class="hero">
  <div>
    <h1>Candidacy Progress</h1>
    <p>Demo view with fictional companies and people - no real applications.</p>
  </div>
  <div class="stamp">Demo data &middot; Updated Dec 11, 2026 &middot; {total} processes</div>
</div>

<div class="kpis">{cards_kpi}</div>

<div class="section">
  <h2>Pipeline funnel</h2>
  <div class="panel two">
    <div>{funnel_rows}</div>
    <div>
      <h3 style="font-size:15px;margin-bottom:10px">Next actions</h3>
      <ul class="actions">{na_rows or '<li>No active follow-ups.</li>'}</ul>
      <div class="legend" style="margin-top:14px">{legend_html}</div>
    </div>
  </div>
</div>

<div class="section">
  <h2>Status board</h2>
  <div class="kanban">{kanban_html}</div>
</div>

<div class="section">
  <h2>Per-process progress charts</h2>
  <div class="gallery">{gallery_html}</div>
</div>

<footer>Generated demo dashboard with fictional data (no real job applications). "Prepared / unconfirmed" means a tailored application exists but the submission and outcome are not confirmed.</footer>
</body>
</html>"""

(OUT / "index.html").write_text(DASH, encoding="utf-8")

print("Wrote:", OUT / "index.html")
print("Charts:", len(PROCESSES), "SVG files in", CHARTS)
print(f"Counts -> total {total}, prepared {prepared}, applied {applied}, interview {interview}, next {nextr}, offer {offer}, closed {closed}, notstarted {notstarted}, active {active}")
