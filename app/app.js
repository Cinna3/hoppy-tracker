/*
 * Hoppy Tracker - Phase 0 local-first MVP.
 * Data lives in localStorage ("hoppy-tracker:v1"). No accounts, no server.
 * Cloud sync (Supabase) is Phase 1 - see App Concept doc in the repo root.
 */
"use strict";

const APP_VERSION = "33";
const LS_KEY = "hoppy-tracker:v1";
// Follow-ups for the fictional demo seed, backfilled for saved state that
// predates the followup field. Dummy data only - this public demo bundle
// must never contain real applications, companies or recruiters.
const BACKFILL_FOLLOWUP = {
  "demo-example-hotels": { channel: "WhatsApp", date: "2026-12-08", to: "Sam Demo (Example Staffing)" }
};
const STAGES = [
  ["prepared", "Prepared"],
  ["applied", "Applied"],
  ["interview", "Interview"],
  ["next", "Next Round"],
  ["offer", "Offer"]
];
const ALL_STAGES = STAGES.concat([["closed", "Closed"], ["notstarted", "Not Started"]]);
const COLUMNS = [
  ["notstarted", "Not Started"],
  ["prepared", "Prepared / Unconfirmed"],
  ["applied", "Applied"],
  ["interview", "Interview"],
  ["next", "Next Round"],
  ["offer", "Offer"],
  ["closed", "Closed"]
];
const LABEL = Object.fromEntries(ALL_STAGES);
const COLORS = {
  prepared: "#a78bfa", applied: "#38bdf8", interview: "#fbbf24",
  next: "#22d3ee", offer: "#34d399", closed: "#f87171", notstarted: "#64748b"
};
const STEP_OF = { prepared: 0, applied: 1, interview: 2, next: 3, offer: 4, notstarted: -1 };
const KPI_DEFS = [
  ["Total processes", (c) => c.total, "#a78bfa", "tracked", "next"],
  ["Active", (c) => c.active, "#38bdf8", "applied or beyond", "applied"],
  ["Interviews in play", (c) => c.interviewsPlay, "#fbbf24", "interviewing or next round", "interview"],
  ["Offers", (c) => c.offer, "#34d399", "offers received", "offer"],
  ["Closed", (c) => c.closed, "#f87171", "not selected", "closed"],
  ["Prepared", (c) => c.prepared, "#818cf8", "ready to apply", "prepared"],
  ["Not started", (c) => c.notstarted, "#64748b", "empty folders", "notstarted"]
];

let state = { processes: [], events: {} };
const ui = { query: "", stage: "", detailId: null };
const bunnyCache = new Map();
let draggedId = null;
let suppressClick = false;

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (ch) => (
  { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]
));

function uid() {
  if (window.crypto && crypto.randomUUID) return crypto.randomUUID();
  return "p" + Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
}

function todayStr() {
  return new Date().toISOString().slice(0, 10);
}

function stepFor(stage, existingStep) {
  if (stage === "closed") {
    return (typeof existingStep === "number" && existingStep >= 0) ? existingStep : 2;
  }
  return STEP_OF[stage] ?? 0;
}

/* ---------- state / persistence ---------- */

function normalizeProcess(p) {
  const stage = ALL_STAGES.some(([k]) => k === p.stage) ? p.stage : "prepared";
  const pid = String(p.id || p.slug || uid());
  return {
    id: pid,
    company: String(p.company || "Untitled company"),
    role: String(p.role || ""),
    stage: stage,
    step: stepFor(stage, typeof p.step === "number" ? p.step : undefined),
    status: String(p.status || ""),
    date: String(p.date || ""),
    next: String(p.next || ""),
    note: String(p.note || ""),
    recruiter: String(p.recruiter || ""),
    documents: Array.isArray(p.documents)
      ? p.documents.filter((d) => d && d.url).map((d) => ({ label: String(d.label || "Document"), url: String(d.url) }))
      : [],
    followup: (p.followup && p.followup.channel)
      ? { channel: String(p.followup.channel), date: String(p.followup.date || ""), to: String(p.followup.to || "") }
      : (BACKFILL_FOLLOWUP[pid] || null),
    createdAt: p.createdAt || "",
    updatedAt: p.updatedAt || ""
  };
}

function seedEventsFor(p) {
  const evs = [];
  if (p.status) evs.push({ date: p.date && p.date !== "-" ? p.date : "", text: p.status });
  if (p.note && p.note !== p.status) evs.push({ date: "", text: p.note });
  return evs;
}

async function loadSeed() {
  const res = await fetch("seed-data.json");
  if (!res.ok) throw new Error("seed-data.json not found");
  const raw = await res.json();
  state = { processes: [], events: {} };
  for (const item of raw) {
    const p = normalizeProcess(item);
    state.processes.push(p);
    state.events[p.id] = seedEventsFor(p);
  }
}

// Fingerprint (FNV-1a) of the company set in the pre-dummy demo seed that
// shipped in earlier releases. Browsers that saved that seed keep showing
// it from localStorage even though the hosted seed-data.json is now dummy
// data, so loadState() detects it by hash (the names themselves are NOT
// stored here) and reseeds with the fictional demo data. Signed-in users
// are unaffected: cloud pull replaces local state right after load.
const LEGACY_SEED_HASH = "32083f1c";
function legacySeedFingerprint(processes) {
  const names = processes.map((p) => String(p.company || "").trim().toLowerCase()).sort();
  const s = names.join("|");
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return (h >>> 0).toString(16).padStart(8, "0");
}

async function loadState() {
  try {
    const raw = localStorage.getItem(LS_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (parsed && Array.isArray(parsed.processes)) {
        state = {
          processes: parsed.processes.map(normalizeProcess),
          events: parsed.events && typeof parsed.events === "object" ? parsed.events : {}
        };
        if (state.processes.length === 28 && legacySeedFingerprint(state.processes) === LEGACY_SEED_HASH) {
          console.warn("Legacy demo seed detected in saved state - reseeding with dummy demo data.");
        } else {
          for (const p of state.processes) {
            if (!Array.isArray(state.events[p.id])) state.events[p.id] = seedEventsFor(p);
          }
          return;
        }
      }
    }
  } catch (err) {
    console.warn("Could not read saved state, reseeding:", err);
  }
  await loadSeed();
  saveState();
}

function saveState() {
  try {
    localStorage.setItem(LS_KEY, JSON.stringify(state));
  } catch (err) {
    toast("Could not save: browser storage full or unavailable.");
    console.warn(err);
  }
  scheduleSync();
}

function findProcess(id) {
  return state.processes.find((p) => p.id === id) || null;
}

function addEvent(p, text, date) {
  if (!text) return;
  if (!Array.isArray(state.events[p.id])) state.events[p.id] = [];
  state.events[p.id].push({ date: date || "", text: String(text) });
}

function touch(p) {
  p.updatedAt = new Date().toISOString();
}

function counts() {
  const c = { total: state.processes.length, prepared: 0, applied: 0, interview: 0, next: 0, offer: 0, closed: 0, notstarted: 0 };
  for (const p of state.processes) {
    if (c[p.stage] !== undefined) c[p.stage] += 1;
  }
  c.active = c.total - c.notstarted - c.closed;
  c.interviewsPlay = c.interview + c.next;
  return c;
}

/* ---------- reminders: needs attention ---------- */

const STALE_DAYS = 14;
const REMINDER_STAGES = ["prepared", "applied", "interview", "next"];

function staleDays(p) {
  const stamp = p.updatedAt || (p.date && p.date !== "-" ? p.date : "");
  if (!stamp) return null;
  const t = Date.parse(stamp);
  if (Number.isNaN(t)) return null;
  return Math.floor((Date.now() - t) / 86400000);
}

function needsAttention() {
  return state.processes
    .filter((p) => REMINDER_STAGES.includes(p.stage))
    .map((p) => ({ p: p, days: staleDays(p) }))
    .filter((x) => x.days !== null && x.days >= STALE_DAYS)
    .sort((a, b) => b.days - a.days);
}

function renderReminders() {
  const el = $("reminders");
  if (!el) return;
  const items = needsAttention();
  if (!items.length) {
    el.innerHTML = '<div class="remind-empty">All caught up - no active process has been quiet for ' + STALE_DAYS + '+ days.</div>';
    return;
  }
  const shown = items.slice(0, 8);
  const notifyBtn = ("Notification" in window && Notification.permission === "default")
    ? '<button type="button" class="btn" id="btn-notify" style="margin-top:6px">Notify me about quiet processes</button>'
    : ("Notification" in window && Notification.permission === "granted"
      ? '<div class="remind-empty" style="margin-top:6px">Reminders on - we will nudge you here about quiet processes.</div>' : "");
  el.innerHTML = notifyBtn + shown.map(({ p, days }) =>
    `<button type="button" class="remind-row" data-id="${esc(p.id)}">
       <span><span class="rc">${esc(p.company)}</span> <span class="rs">${esc(LABEL[p.stage])}${p.next ? " · Next: " + esc(p.next) : ""}</span></span>
       <span class="rd">${days}d quiet</span>
     </button>`).join("") +
    (items.length > shown.length ? `<div class="remind-empty">+ ${items.length - shown.length} more quiet processes on the board below.</div>` : "");
  el.querySelectorAll(".remind-row").forEach((b) =>
    b.addEventListener("click", () => openDetail(b.getAttribute("data-id"))));
  const nb = $("btn-notify");
  if (nb) nb.addEventListener("click", enableReminders);
}

function pushConfigured() {
  return !!(window.HOPPY_CONFIG && window.HOPPY_CONFIG.vapidPublicKey);
}

function urlBase64ToUint8Array(base64String) {
  const padding = "=".repeat((4 - (base64String.length % 4)) % 4);
  const base64 = (base64String + padding).replace(/-/g, "+").replace(/_/g, "/");
  const raw = atob(base64);
  return Uint8Array.from(raw, (c) => c.charCodeAt(0));
}

function bufferToBase64Url(buffer) {
  const bytes = new Uint8Array(buffer);
  let bin = "";
  bytes.forEach((b) => { bin += String.fromCharCode(b); });
  return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

async function maybeSubscribePush() {
  if (!pushConfigured() || !sbClient || !sbUser) return;
  if (!("PushManager" in window) || !("serviceWorker" in navigator)) return;
  try {
    const reg = await navigator.serviceWorker.ready;
    let sub = await reg.pushManager.getSubscription();
    if (!sub) {
      sub = await reg.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: urlBase64ToUint8Array(window.HOPPY_CONFIG.vapidPublicKey)
      });
    }
    await sbClient.from("subscriptions").upsert({
      id: sub.endpoint,
      user_id: sbUser.id,
      endpoint: sub.endpoint,
      p256dh: bufferToBase64Url(sub.getKey("p256dh")),
      auth: bufferToBase64Url(sub.getKey("auth")),
      updated_at: new Date().toISOString()
    }, { onConflict: "id" });
  } catch (err) {
    console.warn("Push subscription failed (local notifications still work):", err);
  }
}

async function notifyStale(force) {
  if (!("Notification" in window) || Notification.permission !== "granted") return;
  try {
    if (!force && localStorage.getItem("hoppy:lastNotify") === todayStr()) return;
  } catch (err) { /* storage unavailable - proceed */ }
  const items = needsAttention();
  if (!items.length) return;
  const title = "Hoppy Tracker - " + items.length + (items.length > 1 ? " processes" : " process") + " need attention";
  const body = items.slice(0, 3).map((x) => x.p.company + " (" + x.days + "d quiet)").join(", ");
  try {
    const reg = await navigator.serviceWorker.ready;
    await reg.showNotification(title, { body: body, icon: "icon-192.png", tag: "hoppy-reminders" });
  } catch (err) {
    try { new Notification(title, { body: body }); } catch (e2) { /* unsupported */ }
  }
  try { localStorage.setItem("hoppy:lastNotify", todayStr()); } catch (err) { /* ignore */ }
}

async function enableReminders() {
  if (!("Notification" in window)) { toast("This browser does not support notifications."); return; }
  const perm = await Notification.requestPermission();
  if (perm !== "granted") { toast("Notifications not allowed - the Needs attention panel still works."); return; }
  try { localStorage.setItem("hoppy:notify", "1"); } catch (err) { /* ignore */ }
  await maybeSubscribePush();
  await notifyStale(true);
  renderReminders();
  toast(pushConfigured() ? "Reminders on (push enabled)." : "Reminders on for this device.");
}

/* ---------- bunny injection ---------- */

function bunnyText(stage) {
  if (!bunnyCache.has(stage)) {
    bunnyCache.set(stage, fetch("bunnies/" + stage + ".svg")
      .then((r) => (r.ok ? r.text() : ""))
      .catch(() => ""));
  }
  return bunnyCache.get(stage);
}

async function hydrateBunnies(root) {
  const nodes = (root || document).querySelectorAll("[data-bunny]");
  await Promise.all(Array.from(nodes).map(async (node) => {
    node.innerHTML = await bunnyText(node.getAttribute("data-bunny"));
  }));
}

/* ---------- rendering ---------- */

function renderKPIs(c) {
  $("kpis").innerHTML = KPI_DEFS.map(([label, get, color, sub, icon]) =>
    `<div class="kpi" style="--c:${color}">
       <span class="kbunny kbunny-${icon}" data-bunny="${icon}" title="${esc(LABEL[icon])} bunny"></span>
       <div class="kpi-val">${get(c)}</div>
       <div class="kpi-label">${esc(label)}</div>
       <div class="kpi-sub">${esc(sub)}</div>
     </div>`).join("");
  $("stamp").textContent = `Updated ${todayStr()} · ${c.total} processes`;
}

function renderFunnel(c) {
  const rows = STAGES.concat([["closed", "Closed (not selected)"], ["notstarted", "Not started"]])
    .map(([key, label]) => {
      const n = c[key] || 0;
      const pct = c.total ? Math.round((n / c.total) * 100) : 0;
      return `<div class="frow">
        <div class="flabel"><span class="dot" style="background:${COLORS[key]}"></span>${esc(label)}</div>
        <div class="ftrack"><div class="ffill" style="width:${pct}%;background:${COLORS[key]}">${n}</div></div>
      </div>`;
    }).join("");
  $("funnel").innerHTML = rows;
}

function visibleProcesses() {
  const q = ui.query.trim().toLowerCase();
  return state.processes.filter((p) =>
    (!ui.stage || p.stage === ui.stage) &&
    (!q || (p.company + " " + p.role + " " + p.status).toLowerCase().includes(q)));
}

function renderBoard() {
  const visible = visibleProcesses();
  $("board").innerHTML = COLUMNS.map(([key, label]) => {
    const items = visible.filter((p) => p.stage === key);
    const cards = items.map((p) =>
      `      <button type="button" class="kcard" draggable="true" data-id="${esc(p.id)}" style="--c:${COLORS[key]}" title="${esc(intelText(p))}">
         <div class="kcomp">${esc(p.company)}</div>
         <div class="krole">${esc(p.role)}</div>
         <div class="kstat">${esc(p.status || LABEL[key])}</div>
         ${p.followup ? `<div class="kfollow"><span class="follow-bunny-sm" data-bunny="followup"></span><span>Follow-up sent · ${esc(p.followup.channel)}</span></div>` : ""}
         ${p.next ? `<div class="knext">Next: ${esc(p.next)}</div>` : ""}
       </button>`).join("");
    return `<section class="kcol" data-stage="${key}" style="--c:${COLORS[key]}" aria-label="${esc(label)} column">
      <div class="khead"><span class="bunny bunny-${key}" data-bunny="${key}"></span>${esc(label)}<span class="kcount">${items.length}</span></div>
      ${cards || '<div class="kempty">-</div>'}
    </section>`;
  }).join("");

  document.querySelectorAll(".kcard").forEach((card) => {
    card.addEventListener("click", () => {
      if (suppressClick) return;
      openDetail(card.getAttribute("data-id"));
    });
    card.addEventListener("dragstart", (ev) => {
      draggedId = card.getAttribute("data-id");
      ev.dataTransfer.setData("text/plain", draggedId);
      ev.dataTransfer.effectAllowed = "move";
    });
    card.addEventListener("dragend", () => {
      draggedId = null;
      suppressClick = true;
      setTimeout(() => { suppressClick = false; }, 50);
      document.querySelectorAll(".kcol.dragover").forEach((c) => c.classList.remove("dragover"));
    });
  });
  document.querySelectorAll(".kcol").forEach((col) => {
    col.addEventListener("dragover", (ev) => {
      ev.preventDefault();
      ev.dataTransfer.dropEffect = "move";
      col.classList.add("dragover");
    });
    col.addEventListener("dragleave", () => col.classList.remove("dragover"));
    col.addEventListener("drop", (ev) => {
      ev.preventDefault();
      col.classList.remove("dragover");
      const id = ev.dataTransfer.getData("text/plain") || draggedId;
      if (id) moveProcess(id, col.getAttribute("data-stage"));
    });
  });
}

function stepperHTML(p) {
  const closed = p.stage === "closed";
  const nodes = STAGES.map(([key, label], i) => {
    let cls = "step";
    let inner = String(i + 1);
    if (p.step >= 0 && i < p.step) { cls += " done"; inner = "✓"; }
    else if (i === p.step) {
      cls += " now";
      if (closed) { cls += " closed-now"; inner = "✕"; }
    }
    return `<div class="${cls}" style="--c:${COLORS[p.stage]}"><div class="node">${inner}</div><div class="slabel">${esc(label)}</div></div>`;
  }).join("");
  return `<div class="stepper" role="img" aria-label="Progress: ${esc(LABEL[p.stage])}">${nodes}</div>`;
}

function lastEvent(p) {
  const evs = state.events[p.id] || [];
  return evs.length ? evs[evs.length - 1] : null;
}

function intelText(p) {
  const parts = [p.company + " - " + (p.status || LABEL[p.stage])];
  if (p.next) parts.push("Next: " + p.next);
  if (p.recruiter) parts.push("Recruiter: " + p.recruiter);
  if (p.followup) parts.push("Follow-up sent via " + p.followup.channel + (p.followup.date ? " (" + p.followup.date + ")" : ""));
  const le = lastEvent(p);
  if (le) parts.push("Latest: " + (le.date ? le.date + " " : "") + le.text);
  return parts.join("\n");
}

function intelBoxHTML(p) {
  const le = lastEvent(p);
  const rows = [];
  rows.push(`<div class="iline"><b>Status:</b> ${esc(p.status || LABEL[p.stage])}</div>`);
  if (p.recruiter) rows.push(`<div class="iline"><b>Recruiter:</b> ${esc(p.recruiter)}</div>`);
  if (p.next) rows.push(`<div class="iline"><b>Next step:</b> ${esc(p.next)}</div>`);
  if (p.followup) rows.push(`<div class="iline"><b>Follow-up:</b> sent via ${esc(p.followup.channel)}${p.followup.to ? " to " + esc(p.followup.to) : ""}${p.followup.date ? " on " + esc(p.followup.date) : ""}</div>`);
  if (le) rows.push(`<div class="iline"><b>Latest intel:</b> ${esc(le.date ? le.date + " - " : "")}${esc(le.text)}</div>`);
  if (p.note) rows.push(`<div class="iline"><b>Note:</b> ${esc(p.note)}</div>`);
  return `<div class="intel-box"><div class="ik">Current Intel</div>${rows.join("")}</div>`;
}

const chartCache = new Map();

function chartText(id) {
  if (!chartCache.has(id)) {
    chartCache.set(id, fetch("charts/" + encodeURIComponent(id) + ".svg")
      .then((r) => (r.ok ? r.text() : ""))
      .catch(() => ""));
  }
  return chartCache.get(id);
}

async function hydrateCharts(root) {
  const nodes = (root || document).querySelectorAll("[data-chart]");
  await Promise.all(Array.from(nodes).map(async (node) => {
    const id = node.getAttribute("data-chart");
    const txt = await chartText(id);
    if (txt) {
      node.innerHTML = txt;
    } else {
      const p = findProcess(id);
      node.innerHTML = p
        ? `<div class="chart-fallback">${stepperHTML(p)}<div class="krole">Live stepper for this process (chart files exist for the original 28 demo processes).</div></div>`
        : "";
    }
  }));
}

function renderCharts() {
  const el = $("charts");
  if (!el) return;
  const procs = [...state.processes].sort((a, b) => a.company.localeCompare(b.company));
  el.innerHTML = procs.map((p) =>
    `<article class="chart-card" style="--c:${COLORS[p.stage]}">
       <div class="chart-head"><strong>${esc(p.company)}</strong><span class="chart-stage">${esc(LABEL[p.stage])}</span></div>
       <figure data-chart="${esc(p.id)}" title="${esc(intelText(p))}"></figure>
       <div class="krole" style="margin:8px 0">${esc(p.role)}</div>
       <button class="btn ghost" type="button" data-open="${esc(p.id)}">Open detail</button>
     </article>`).join("") || '<div class="remind-empty">No processes yet.</div>';
  el.querySelectorAll("[data-open]").forEach((b) =>
    b.addEventListener("click", () => openDetail(b.getAttribute("data-open"))));
}

async function renderAll() {
  const c = counts();
  renderKPIs(c);
  renderFunnel(c);
  renderReminders();
  renderInsights();
  renderCalendar();
  renderTemplates();
  renderCharts();
  renderBoard();
  await hydrateBunnies(document);
  await hydrateCharts(document);
}

/* ---------- detail / form ---------- */

function openDetail(id) {
  const p = findProcess(id);
  if (!p) return;
  ui.detailId = id;
  const evs = state.events[p.id] || [];
  const stageOptions = ALL_STAGES.map(([k, l]) =>
    `<option value="${k}"${k === p.stage ? " selected" : ""}>${esc(l)}</option>`).join("");
  $("detail-content").innerHTML = `
    <h3 style="--c:${COLORS[p.stage]}">${esc(p.company)}</h3>
    <div class="krole" style="font-size:14px">${esc(p.role)}</div>
    ${stepperHTML(p)}
    <figure class="detail-chart" data-chart="${esc(p.id)}" title="${esc(intelText(p))}"></figure>
    ${intelBoxHTML(p)}
    <div class="kstat" style="font-size:13px">${esc(p.status || LABEL[p.stage])}</div>
    <div class="detail-meta">
      <div class="cell"><div class="k">Stage</div><div class="v">${esc(LABEL[p.stage])}</div></div>
      <div class="cell"><div class="k">Date</div><div class="v">${esc(p.date || "-")}</div></div>
      <div class="cell"><div class="k">Next step</div><div class="v">${esc(p.next || "-")}</div></div>
      <div class="cell"><div class="k">Recruiter</div><div class="v">${esc(p.recruiter || "-")}</div></div>
    </div>
    ${p.note ? `<p style="color:var(--sub);font-size:14px">${esc(p.note)}</p>` : ""}
    <h4 style="margin:16px 0 4px">Follow-up</h4>
    ${p.followup ? `<div class="fu-box"><span class="follow-bunny" data-bunny="followup"></span><div style="flex:1"><div style="font-weight:800">Follow-up sent via ${esc(p.followup.channel)}</div><div class="krole">${p.followup.to ? "to " + esc(p.followup.to) : ""}${p.followup.date ? " · " + esc(p.followup.date) : ""}</div><button class="btn ghost" type="button" id="fu-clear">Clear follow-up</button></div></div>`
      : `<form class="inline-form" id="fu-form">
          <select id="fu-channel" style="flex:0 1 150px" aria-label="Follow-up channel"><option>WhatsApp</option><option>Email</option><option>LinkedIn</option><option>Phone</option></select>
          <input id="fu-to" placeholder="To (recruiter)" value="${esc(p.recruiter || "")}" aria-label="Follow-up recipient">
          <input id="fu-date" placeholder="Date" value="${todayStr()}" style="flex:0 1 140px" aria-label="Follow-up date">
          <button class="btn primary" type="submit">Log follow-up sent</button>
        </form>`}
    <h4 style="margin:16px 0 4px">Documents</h4>
    <div>
      ${(p.documents || []).length ? p.documents.map((d, i) =>
        `<div class="doc-row"><a href="${esc(d.url)}" target="_blank" rel="noopener noreferrer">${esc(d.label)}</a><button class="btn ghost" type="button" data-doc-del="${i}">Remove</button></div>`).join("")
        : '<div class="remind-empty">No documents linked yet (e.g. resume or cover letter version).</div>'}
    </div>
    <form class="inline-form" id="doc-form">
      <input id="doc-label" placeholder="Label (e.g. QA resume v3)" style="flex:0 1 200px">
      <input id="doc-url" type="url" required placeholder="https://... link to document">
      <button class="btn" type="submit">Link document</button>
    </form>
    <h4 style="margin:16px 0 4px">Timeline</h4>
    <ul class="timeline">
      ${evs.length ? evs.map((e) => `<li><span class="d">${esc(e.date || "")}</span>${esc(e.text)}</li>`).join("") : '<li style="color:var(--sub)">No events yet.</li>'}
    </ul>
    <form class="inline-form" id="event-form">
      <input id="event-text" required placeholder="Add a timeline event (e.g. Follow-up sent via WhatsApp)">
      <input id="event-date" placeholder="Date (YYYY-MM-DD)" value="${todayStr()}" style="flex:0 1 160px">
      <button class="btn" type="submit">Add event</button>
    </form>
    <div class="detail-actions">
      <label style="font-size:13px;font-weight:700;color:var(--sub)">Move to
        <select id="detail-stage">${stageOptions}</select>
      </label>
      <button class="btn" type="button" id="detail-edit">Edit process</button>
      <button class="btn danger" type="button" id="detail-delete">Delete</button>
    </div>`;
  $("detail-modal").hidden = false;

  $("event-form").addEventListener("submit", (ev) => {
    ev.preventDefault();
    addEvent(p, $("event-text").value.trim(), $("event-date").value.trim());
    saveState();
    openDetail(p.id);
    toast("Event added.");
  });
  $("doc-form").addEventListener("submit", (ev) => {
    ev.preventDefault();
    const url = $("doc-url").value.trim();
    if (!url) return;
    if (!Array.isArray(p.documents)) p.documents = [];
    p.documents.push({ label: $("doc-label").value.trim() || "Document", url: url });
    touch(p);
    saveState();
    openDetail(p.id);
    toast("Document linked.");
  });
  $("detail-content").querySelectorAll("[data-doc-del]").forEach((b) =>
    b.addEventListener("click", () => {
      p.documents.splice(Number(b.getAttribute("data-doc-del")), 1);
      touch(p);
      saveState();
      openDetail(p.id);
    }));
  const fuForm = $("fu-form");
  if (fuForm) {
    fuForm.addEventListener("submit", (ev) => {
      ev.preventDefault();
      const channel = $("fu-channel").value;
      const to = $("fu-to").value.trim();
      const date = $("fu-date").value.trim();
      p.followup = { channel: channel, date: date, to: to };
      touch(p);
      addEvent(p, "Follow-up sent via " + channel + (to ? " to " + to : ""), date);
      saveState();
      renderAll();
      openDetail(p.id);
      toast("Follow-up logged - nice hop!");
    });
  }
  const fuClear = $("fu-clear");
  if (fuClear) {
    fuClear.addEventListener("click", () => {
      p.followup = null;
      touch(p);
      saveState();
      renderAll();
      openDetail(p.id);
      toast("Follow-up cleared.");
    });
  }
  $("detail-stage").addEventListener("change", (ev) => {
    moveProcess(p.id, ev.target.value);
    openDetail(p.id);
  });
  $("detail-edit").addEventListener("click", () => openForm(p));
  $("detail-delete").addEventListener("click", () => {
    if (!confirm("Delete " + p.company + "? This cannot be undone.")) return;
    state.processes = state.processes.filter((x) => x.id !== p.id);
    delete state.events[p.id];
    saveState();
    closeModal("detail-modal");
    renderAll();
    toast("Process deleted.");
  });
  hydrateBunnies($("detail-content"));
  hydrateCharts($("detail-content"));
}

function openForm(p) {
  $("form-title").textContent = p ? "Edit process" : "Add process";
  $("f-id").value = p ? p.id : "";
  $("f-company").value = p ? p.company : "";
  $("f-role").value = p ? p.role : "";
  $("f-stage").value = p ? p.stage : "prepared";
  $("f-status").value = p ? p.status : "";
  $("f-date").value = p ? p.date : todayStr();
  $("f-next").value = p ? p.next : "";
  $("f-recruiter").value = p ? p.recruiter : "";
  $("f-note").value = p ? p.note : "";
  $("form-modal").hidden = false;
  $("f-company").focus();
}

function closeModal(id) {
  $(id).hidden = true;
}

function moveProcess(id, stage) {
  const p = findProcess(id);
  if (!p || p.stage === stage) return false;
  const from = LABEL[p.stage];
  p.stage = stage;
  p.step = stepFor(stage, p.step);
  touch(p);
  addEvent(p, `Moved from ${from} to ${LABEL[stage]}`, todayStr());
  saveState();
  renderAll();
  toast(`${p.company} moved to ${LABEL[stage]}.`);
  return true;
}

/* ---------- export / import / reset ---------- */

function exportJSON() {
  const payload = {
    app: "hoppy-tracker",
    version: 1,
    exportedAt: new Date().toISOString(),
    processes: state.processes,
    events: state.events
  };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "hoppy-tracker-export-" + todayStr() + ".json";
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
  toast("Export downloaded.");
}

async function importJSON(file) {
  try {
    const text = await file.text();
    const data = JSON.parse(text);
    const list = Array.isArray(data) ? data : data.processes;
    if (!Array.isArray(list)) throw new Error("No processes array found");
    if (!confirm("Import will replace your current data with " + list.length + " processes. Continue?")) return;
    state = { processes: [], events: {} };
    for (const item of list) {
      const p = normalizeProcess(item);
      state.processes.push(p);
      state.events[p.id] = Array.isArray(item.events) ? item.events : seedEventsFor(p);
    }
    if (data.events && typeof data.events === "object") {
      for (const p of state.processes) {
        if (Array.isArray(data.events[p.id])) state.events[p.id] = data.events[p.id];
      }
    }
    saveState();
    await renderAll();
    toast("Import complete: " + state.processes.length + " processes.");
  } catch (err) {
    toast("Import failed: " + err.message);
  }
}

async function resetDemo() {
  // The demo seed is fictional dummy data. Never let it overwrite a
  // signed-in user's synced (real) processes - refuse while signed in.
  if (sbUser) {
    toast("Sign out first: the demo seed is fictional dummy data and cannot replace your synced processes.");
    return;
  }
  if (!confirm("Reset to the demo data? Your current processes will be replaced.")) return;
  localStorage.removeItem(LS_KEY);
  await loadSeed();
  saveState();
  await renderAll();
  toast("Demo data restored.");
}

/* ---------- toast ---------- */

let toastTimer = null;
function toast(msg) {
  const el = $("toast");
  el.textContent = msg;
  el.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { el.hidden = true; }, 2600);
}

/* ---------- Phase 1: Supabase auth + cloud sync (optional layer) ----------
   Local storage stays the source of truth on the device; when signed in,
   every save is pushed to Supabase (debounced full-state sync - the data
   is tiny) and signing in on a new device pulls the cloud state down. */

let sbClient = null;
let sbUser = null;
let syncTimer = null;
let syncInFlight = false;
let syncDirty = false;
let syncPaused = false;
let pendingUsernameSave = null;
let cloudHasDocuments = null; // null=unknown (include), false=column missing
let cloudHasFollowup = null; // null=unknown (include), false=column missing

function displayNameOf(user) {
  const un = user && user.user_metadata ? user.user_metadata.username : "";
  return un || (user && user.email) || "";
}

function cleanUsername(raw) {
  const v = String(raw || "").trim();
  if (!v) return "";
  return /^[A-Za-z0-9_.-]{2,24}$/.test(v) ? v : null;
}

async function saveUsername(raw) {
  const clean = cleanUsername(raw);
  if (clean === null) {
    toast("Username must be 2-24 characters: letters, numbers, dot, dash or underscore.");
    return;
  }
  if (!sbClient || !sbUser) { toast("Sign in first to save a username."); return; }
  // The tab's session can quietly expire (token rotation elsewhere, long
  // idle time) while the header still shows the signed-in state. Rebuild
  // the client so it re-reads the current session from storage; if there
  // really is none, reopen sign-in and retry the save automatically after.
  if (!(await ensureSession())) {
    sbUser = null;
    renderAuthArea();
    pendingUsernameSave = clean;
    const m = $("auth-modal");
    if (m) m.hidden = false;
    toast("Your session expired - sign in again and your username will save automatically.");
    return;
  }
  const { data, error } = await sbClient.auth.updateUser({ data: { username: clean || null } });
  if (error) {
    if (/session/i.test(error.message || "")) {
      sbUser = null;
      renderAuthArea();
      toast("Your session expired - please sign in again, then save your username.");
      return;
    }
    toast("Could not save username: " + error.message);
    return;
  }
  if (data && data.user) sbUser = data.user;
  renderAuthArea();
  const synced = await syncUsernameProfile();
  if (!synced) {
    toast("Username saved on your profile, but username sign-in needs the one-time profiles table (supabase/usernames.sql). You can still sign in with email.");
  } else {
    toast(clean ? "Username saved - hi, " + clean + "!" : "Username cleared - showing your email.");
  }
}

// Mirror the username into public.profiles so the standalone login page can
// resolve username -> email before sign-in (see supabase/usernames.sql).
// Returns true when the profiles table accepted the change; false when the
// table is missing or the save failed (callers surface a helpful message).
async function syncUsernameProfile() {
  if (!sbClient || !sbUser) return false;
  try {
    const username = sbUser.user_metadata && sbUser.user_metadata.username;
    const { error: delErr } = await sbClient.from("profiles").delete().eq("user_id", sbUser.id);
    if (delErr) return false;
    if (!username) return true;
    const { error } = await sbClient.from("profiles").upsert({
      username: String(username).toLowerCase(),
      email: sbUser.email || "",
      user_id: sbUser.id,
      updated_at: new Date().toISOString()
    }, { onConflict: "username" });
    return !error;
  } catch (err) {
    return false;
  }
}

function pwProblem(newPw, confirm) {
  if (!newPw || newPw.length < 8) return "New password must be at least 8 characters.";
  if (newPw !== confirm) return "New passwords do not match.";
  return "";
}

function pwStatus(msg) {
  const el = $("pw-status");
  if (el) el.textContent = msg || "";
}

async function sendResetEmail(email, statusEl) {
  if (!sbClient) {
    if (statusEl) statusEl.textContent = "Cloud sync is not configured yet (local mode).";
    return;
  }
  const target = String(email || (sbUser && sbUser.email) || "").trim();
  if (!target) {
    if (statusEl) statusEl.textContent = "Enter your email first, then request the reset.";
    return;
  }
  const { error } = await sbClient.auth.resetPasswordForEmail(target, {
    // Land on the standalone reset page (outside the app) so no account
    // access is possible before a new password is set.
    redirectTo: new URL("reset.html", window.location.href).href
  });
  if (error) {
    if (statusEl) {
      statusEl.textContent = /rate limit/i.test(error.message || "")
        ? "Email limit reached (free plan allows only a few emails per hour). Wait about an hour and try again - or check your inbox for a password-change confirmation from your last reset, which needs no new email."
        : error.message;
    }
    return;
  }
  if (statusEl) statusEl.textContent = "Reset email sent to " + target + " - check your inbox and follow the link.";
  toast("Password reset email sent.");
}

async function ensureSession() {
  if (!sbClient) return false;
  try {
    const { data } = await sbClient.auth.getSession();
    if (data && data.session) { sbUser = data.session.user; return true; }
  } catch (e) { /* fall through to refresh / fresh client */ }
  try {
    const { data } = await sbClient.auth.refreshSession();
    if (data && data.session) { sbUser = data.session.user; return true; }
  } catch (e) { /* fall through to fresh client */ }
  if (cloudConfigured()) {
    try {
      const mod = await import("https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm");
      const fresh = mod.createClient(window.HOPPY_CONFIG.supabaseUrl, window.HOPPY_CONFIG.supabaseAnonKey);
      const { data } = await fresh.auth.getSession();
      if (data && data.session) {
        sbClient = fresh;
        sbUser = data.session.user;
        return true;
      }
    } catch (e) { /* genuinely signed out */ }
  }
  return false;
}

function cloudConfigured() {
  return !!(window.HOPPY_CONFIG && window.HOPPY_CONFIG.supabaseUrl && window.HOPPY_CONFIG.supabaseAnonKey);
}

function processToRow(p, userId) {
  const row = {
    id: p.id, user_id: userId, company: p.company, role: p.role, stage: p.stage,
    step: p.step, status: p.status, date: p.date, next: p.next, note: p.note,
    recruiter: p.recruiter,
    created_at: p.createdAt || null,
    updated_at: p.updatedAt || new Date().toISOString()
  };
  if (cloudHasDocuments !== false) row.documents = p.documents || [];
  if (cloudHasFollowup !== false) row.followup = p.followup || null;
  return row;
}

function rowToProcess(r) {
  return normalizeProcess({
    id: r.id, company: r.company, role: r.role, stage: r.stage, step: r.step,
    status: r.status, date: r.date, next: r.next, note: r.note, recruiter: r.recruiter,
    documents: r.documents,
    followup: r.followup,
    createdAt: r.created_at || "", updatedAt: r.updated_at || ""
  });
}

function setSyncLabel(text) {
  const el = $("auth-sync");
  if (el) el.textContent = text;
}

const SYNC_META_KEY = "hoppy-tracker:pendingSync";
let syncAttempts = 0;

function syncBackoff(attempt) {
  return Math.min(800 * Math.pow(2, attempt), 60000);
}

function setPendingSync(pending) {
  try {
    if (pending) localStorage.setItem(SYNC_META_KEY, "1");
    else localStorage.removeItem(SYNC_META_KEY);
  } catch (err) { /* storage unavailable - in-memory dirty flag still applies */ }
}

function readPendingSync() {
  try { return localStorage.getItem(SYNC_META_KEY) === "1"; } catch (err) { return false; }
}

function scheduleSync(delayMs) {
  if (!sbClient || !sbUser || syncPaused) return;
  syncDirty = true;
  setPendingSync(true);
  setSyncLabel(syncAttempts > 0 ? "Offline - will retry" : "Syncing...");
  clearTimeout(syncTimer);
  const delay = typeof delayMs === "number" ? delayMs : syncBackoff(syncAttempts);
  syncTimer = setTimeout(() => { if (!syncInFlight) pushToCloud(); }, delay);
}

async function pushToCloud() {
  if (!sbClient || !sbUser) return;
  syncInFlight = true;
  try {
    const rows = state.processes.map((p) => processToRow(p, sbUser.id));
    if (rows.length) {
      const { error } = await sbClient.from("processes").upsert(rows, { onConflict: "id" });
      if (error) throw error;
      const { data: existing, error: selErr } = await sbClient.from("processes").select("id").eq("user_id", sbUser.id);
      if (selErr) throw selErr;
      const localIds = new Set(state.processes.map((p) => p.id));
      const stale = (existing || []).map((r) => r.id).filter((id) => !localIds.has(id));
      if (stale.length) {
        const { error: delErr } = await sbClient.from("processes").delete().in("id", stale);
        if (delErr) throw delErr;
      }
    } else {
      const { error } = await sbClient.from("processes").delete().eq("user_id", sbUser.id);
      if (error) throw error;
    }
    const { error: evDelErr } = await sbClient.from("events").delete().eq("user_id", sbUser.id);
    if (evDelErr) throw evDelErr;
    const evRows = [];
    for (const p of state.processes) {
      (state.events[p.id] || []).forEach((e, i) =>
        evRows.push({ user_id: sbUser.id, process_id: p.id, date: e.date || "", text: e.text || "", position: i }));
    }
    if (evRows.length) {
      const { error } = await sbClient.from("events").insert(evRows);
      if (error) throw error;
    }
    syncDirty = false;
    syncAttempts = 0;
    setPendingSync(false);
    setSyncLabel("Synced");
  } catch (err) {
    const msg = String((err && (err.message || err.code)) || err);
    if (/documents/i.test(msg) && cloudHasDocuments !== false) {
      cloudHasDocuments = false;
      console.warn("Cloud schema has no documents column yet - syncing without documents:", err);
      toast("Documents column missing in cloud - run supabase/phase3-migration.sql to sync documents/follow-ups.");
      syncDirty = true;
      syncInFlight = false;
      scheduleSync(0);
      return;
    }
    if (/followup/i.test(msg) && cloudHasFollowup !== false) {
      cloudHasFollowup = false;
      console.warn("Cloud schema has no followup column yet - syncing without follow-up state:", err);
      toast("Follow-up column missing in cloud - run supabase/phase3-migration.sql to sync follow-ups.");
      syncDirty = true;
      syncInFlight = false;
      scheduleSync(0);
      return;
    }
    console.warn("Cloud sync failed (will retry):", err);
    syncAttempts += 1;
    syncDirty = true;
    setPendingSync(true);
    setSyncLabel("Offline - will retry");
  }
  syncInFlight = false;
  if (syncDirty) scheduleSync();
}

async function pullFromCloud() {
  const { data: prows, error } = await sbClient.from("processes").select("*").order("created_at", { ascending: true });
  if (error) throw error;
  const { data: erows, error: evErr } = await sbClient.from("events").select("*").order("position", { ascending: true });
  if (evErr) throw evErr;
  const localDocs = {};
  const localFu = {};
  for (const lp of state.processes) { localDocs[lp.id] = lp.documents || []; localFu[lp.id] = lp.followup || null; }
  state.processes = (prows || []).map((r) => {
    const p = rowToProcess(r);
    if (!("documents" in r)) p.documents = localDocs[p.id] || [];
    if (!("followup" in r)) p.followup = localFu[p.id] || null;
    return p;
  });
  state.events = {};
  for (const e of erows || []) {
    if (!Array.isArray(state.events[e.process_id])) state.events[e.process_id] = [];
    state.events[e.process_id].push({ date: e.date || "", text: e.text || "" });
  }
  for (const p of state.processes) {
    if (!Array.isArray(state.events[p.id])) state.events[p.id] = [];
  }
}

async function handleSession(session) {
  syncPaused = true;
  sbUser = session && session.user ? session.user : null;
  renderAuthArea();
  syncUsernameProfile();
  if (!sbUser) { syncPaused = false; return; }
  try {
    const localCopy = JSON.parse(JSON.stringify(state));
    await pullFromCloud();
    if (!state.processes.length && localCopy.processes.length) {
      state = localCopy;
      saveStateQuiet();
      syncPaused = false;
      await pushToCloud();
      await renderAll();
      toast("Local data uploaded to your account.");
    } else {
      saveStateQuiet();
      syncPaused = false;
      await renderAll();
      setSyncLabel("Synced");
    }
    if (readPendingSync()) scheduleSync();
    maybeSubscribePush();
    if (pendingUsernameSave !== null) {
      const pending = pendingUsernameSave;
      pendingUsernameSave = null;
      saveUsername(pending);
    }
  } catch (err) {
    syncPaused = false;
    console.warn("Cloud pull failed, keeping local data:", err);
    setSyncLabel("Sync failed");
    toast("Could not load cloud data - showing local data.");
  }
}

function saveStateQuiet() {
  try { localStorage.setItem(LS_KEY, JSON.stringify(state)); } catch (err) { console.warn(err); }
}

function renderAuthArea() {
  const area = $("auth-area");
  if (!area) return;
  if (!cloudConfigured()) {
    area.innerHTML = '<span class="auth-user">Local mode</span>';
    return;
  }
  if (sbUser) {
    area.innerHTML = `<span class="auth-user">${esc(displayNameOf(sbUser))}</span><span class="auth-user" id="auth-sync"></span><button class="btn" type="button" id="btn-account" aria-expanded="false" aria-controls="account-panel">Account</button><button class="btn ghost" type="button" id="btn-signout">Sign out</button>`;
    const so = $("btn-signout");
    if (so) so.addEventListener("click", async () => {
      try { await sbClient.auth.signOut(); } catch (e) { /* redirect anyway: local session is cleared */ }
      window.location.href = "login.html";
    });
    const ab = $("btn-account");
    if (ab) {
      ab.addEventListener("click", () => {
        const panel = $("account-panel");
        if (!panel) return;
        const opening = panel.hidden;
        panel.hidden = !opening;
        ab.setAttribute("aria-expanded", String(opening));
        if (opening) {
          const em = $("acct-email");
          if (em) em.textContent = sbUser.email || "";
          const inp = $("acct-username");
          if (inp) inp.value = (sbUser.user_metadata && sbUser.user_metadata.username) || "";
        }
      });
    }
  } else {
    const ap = $("account-panel");
    if (ap) ap.hidden = true;
    area.innerHTML = '<button class="btn" type="button" id="btn-signin">Sign in</button>';
    const si = $("btn-signin");
    if (si) si.addEventListener("click", () => { $("auth-modal").hidden = false; });
  }
}

function authStatus(msg) {
  const el = $("auth-status");
  if (el) el.textContent = msg || "";
}

async function initCloud() {
  renderAuthArea();
  if (!cloudConfigured()) return;
  try {
    const mod = await import("https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm");
    sbClient = mod.createClient(window.HOPPY_CONFIG.supabaseUrl, window.HOPPY_CONFIG.supabaseAnonKey);
  } catch (err) {
    console.warn("Supabase client failed to load, local mode:", err);
    return;
  }
  try {
    const { data } = await sbClient.auth.getSession();
    if (window.location.hash.includes("type=recovery") && data && data.session) {
      const m = $("reset-modal");
      if (m) m.hidden = false;
    } else {
      await handleSession(data && data.session ? data.session : null);
    }
  } catch (err) {
    console.warn("Session restore failed:", err);
  }
  sbClient.auth.onAuthStateChange((evt, session) => {
    if (evt === "PASSWORD_RECOVERY") {
      // Recovery session: block the app behind the reset modal and do NOT
      // load account data. After the password is changed in the modal,
      // Supabase fires USER_UPDATED and handleSession runs normally.
      const m = $("reset-modal");
      if (m) m.hidden = false;
      return;
    }
    handleSession(session);
  });
}

/* ---------- Phase 3: insights, calendar, templates, sharing ---------- */

function analyticsData() {
  const c = counts();
  const submittedStages = ["applied", "interview", "next", "offer"];
  const submitted = state.processes.filter((p) => submittedStages.includes(p.stage)).length;
  const responded = state.processes.filter((p) =>
    ["interview", "next", "offer"].includes(p.stage) || (p.stage === "closed" && p.step >= 2)).length;
  const interviewed = state.processes.filter((p) => ["interview", "next", "offer"].includes(p.stage)).length;
  const reached = STAGES.map((_, i) => state.processes.filter((p) => p.step >= i).length);
  const conversions = STAGES.slice(0, -1).map(([key], i) => ({
    fromKey: STAGES[i][0], from: STAGES[i][1], to: STAGES[i + 1][1],
    fromN: reached[i], toN: reached[i + 1],
    pct: reached[i] ? Math.round((reached[i + 1] / reached[i]) * 100) : 0
  }));
  const byMonth = {};
  for (const p of state.processes) {
    if (/^\d{4}-\d{2}/.test(p.date || "")) {
      const m = p.date.slice(0, 7);
      byMonth[m] = (byMonth[m] || 0) + 1;
    }
  }
  const months = Object.keys(byMonth).sort().slice(-6).map((m) => ({ month: m, n: byMonth[m] }));
  return {
    c: c, submitted: submitted, responded: responded,
    responseRate: submitted ? Math.round((responded / submitted) * 100) : 0,
    interviewRate: submitted ? Math.round((interviewed / submitted) * 100) : 0,
    conversions: conversions, months: months, quietCount: needsAttention().length
  };
}

function renderInsights() {
  const el = $("insights");
  if (!el) return;
  const a = analyticsData();
  const maxMonth = Math.max(1, ...a.months.map((m) => m.n));
  el.innerHTML = `
    <div class="stat-grid">
      <div class="stat" style="--c:var(--sky)"><div class="sv">${a.responseRate}%</div><div class="sl">Response rate (${a.responded} of ${a.submitted} submitted)</div></div>
      <div class="stat" style="--c:var(--amber)"><div class="sv">${a.interviewRate}%</div><div class="sl">Reach interview+</div></div>
      <div class="stat" style="--c:var(--red)"><div class="sv">${a.quietCount}</div><div class="sl">Quiet 14+ days</div></div>
      <div class="stat" style="--c:var(--green)"><div class="sv">${a.c.active}</div><div class="sl">Active processes</div></div>
    </div>
    <div style="font-weight:800;margin-bottom:6px">Stage conversion</div>
    ${a.conversions.map((cv) =>
      `<div class="minibar"><span class="mb-l">${esc(cv.from)} → ${esc(cv.to)}</span>
       <span class="mb-track"><span class="mb-fill" style="--c:${COLORS[cv.fromKey]};display:block;width:${cv.pct}%"></span></span>
       <span class="mb-v">${cv.pct}%</span></div>`).join("")}
    <div style="font-weight:800;margin:14px 0 6px">Applications by month</div>
    ${a.months.length ? a.months.map((m) =>
      `<div class="minibar"><span class="mb-l">${esc(m.month)}</span>
       <span class="mb-track"><span class="mb-fill" style="--c:var(--cyan);display:block;width:${Math.round((m.n / maxMonth) * 100)}%"></span></span>
       <span class="mb-v">${m.n}</span></div>`).join("")
      : '<div class="remind-empty">No dated applications yet.</div>'}
    <div style="margin-top:16px"><button class="btn" type="button" id="btn-share-html">Download share page (HTML)</button></div>`;
  const sb = $("btn-share-html");
  if (sb) sb.addEventListener("click", downloadShareHTML);
}

let calCursor = null;

function buildSuggestions() {
  const out = [];
  const today = todayStr();
  for (const item of needsAttention().slice(0, 3)) {
    out.push({ id: item.p.id, text: "Follow up with " + item.p.company + " - quiet " + item.days + "d", sub: item.p.next || item.p.status || LABEL[item.p.stage] });
  }
  for (const p of state.processes) {
    if (out.length >= 6) break;
    if (p.date === today && ["interview", "next"].includes(p.stage)) {
      out.push({ id: p.id, text: "Today at " + p.company + ": " + (p.next || p.status || LABEL[p.stage]), sub: "" });
    }
  }
  for (const p of state.processes) {
    if (out.length >= 6) break;
    if (["interview", "next"].includes(p.stage) && !p.followup) {
      out.push({ id: p.id, text: "Log a follow-up for " + p.company + " (" + LABEL[p.stage] + ")", sub: p.recruiter || "" });
    }
  }
  return out;
}

function renderTodayView(el) {
  const today = todayStr();
  const nice = new Date().toLocaleDateString(undefined, { weekday: "long", month: "long", day: "numeric", year: "numeric" });
  const todaysProcs = state.processes.filter((p) => p.date === today);
  const todaysEvents = [];
  for (const p of state.processes) {
    for (const e of state.events[p.id] || []) {
      if (e.date === today) todaysEvents.push({ p: p, e: e });
    }
  }
  const stale = needsAttention();
  const sugg = buildSuggestions();
  const row = (p, main, sub) =>
    `<button type="button" class="remind-row" data-open="${esc(p.id)}"><span><span class="rc">${esc(main)}</span>${sub ? ` <span class="rs">${esc(sub)}</span>` : ""}</span></button>`;
  el.innerHTML = `
    <div class="cal-head">
      <button class="btn ghost" id="cal-back" type="button">‹ Month view</button>
      <div class="cal-title">Today</div>
      <span style="width:110px"></span>
    </div>
    <div class="today-big">${esc(nice)}</div>
    <h4 class="cal-sec">Today's processes</h4>
    ${todaysProcs.length ? todaysProcs.map((p) => row(p, p.company, p.role + " · " + LABEL[p.stage])).join("") : '<div class="remind-empty">No processes dated today.</div>'}
    <h4 class="cal-sec">Today's activity</h4>
    ${todaysEvents.length ? todaysEvents.map(({ p, e }) => row(p, e.text, p.company)).join("") : '<div class="remind-empty">No timeline events today.</div>'}
    <h4 class="cal-sec">Notifications</h4>
    ${stale.length ? stale.slice(0, 5).map(({ p, days }) => row(p, p.company + " - quiet " + days + "d", p.next || p.status || LABEL[p.stage])).join("") : '<div class="remind-empty">Nothing needs attention right now.</div>'}
    <h4 class="cal-sec">Suggestions</h4>
    ${sugg.length ? sugg.map((s) => row(findProcess(s.id) || {}, s.text, s.sub)).join("") : '<div class="remind-empty">No pending actions - all caught up.</div>'}`;
  $("cal-back").addEventListener("click", () => { ui.calView = "month"; renderCalendar(); });
  el.querySelectorAll("[data-open]").forEach((b) =>
    b.addEventListener("click", () => openDetail(b.getAttribute("data-open"))));
}

function renderCalendar() {
  const el = $("calendar");
  if (!el) return;
  if (!calCursor) { calCursor = new Date(); calCursor.setDate(1); }
  if (ui.calView === "today") { renderTodayView(el); return; }
  const y = calCursor.getFullYear();
  const m = calCursor.getMonth();
  const monthName = calCursor.toLocaleString(undefined, { month: "long", year: "numeric" });
  const firstDow = (new Date(y, m, 1).getDay() + 6) % 7;
  const dim = new Date(y, m + 1, 0).getDate();
  const byDate = {};
  for (const p of state.processes) {
    if (/^\d{4}-\d{2}-\d{2}$/.test(p.date || "")) {
      if (!byDate[p.date]) byDate[p.date] = [];
      byDate[p.date].push(p);
    }
  }
  const today = todayStr();
  let cells = "";
  for (let i = 0; i < firstDow; i++) cells += '<div class="cal-day empty"></div>';
  for (let d = 1; d <= dim; d++) {
    const ds = y + "-" + String(m + 1).padStart(2, "0") + "-" + String(d).padStart(2, "0");
    const items = byDate[ds] || [];
    const cls = ["cal-day", ds === today ? "today" : "", items.length ? "has" : "", ui.calSelected === ds ? "sel" : ""].join(" ");
    const dots = items.slice(0, 4).map((p) =>
      `<span class="cdot" style="background:${COLORS[p.stage]}" title="${esc(p.company)}"></span>`).join("");
    cells += `<div class="${cls}" data-date="${ds}"><div>${d}</div><div class="dots">${dots}</div></div>`;
  }
  const selItems = ui.calSelected ? (byDate[ui.calSelected] || []) : [];
  el.innerHTML = `
    <div class="cal-head">
      <button class="btn ghost" id="cal-prev" type="button">‹ Prev</button>
      <div class="cal-title">${esc(monthName)}</div>
      <button class="btn ghost" id="cal-next" type="button">Next ›</button>
      <button class="btn ghost" id="cal-today" type="button">Today</button>
    </div>
    <div class="cal-grid">${["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].map((d) => `<div class="cal-dow">${d}</div>`).join("")}${cells}</div>
    ${ui.calSelected ? `<div class="cal-list"><div style="font-weight:800;margin-bottom:8px">${esc(ui.calSelected)}</div>${
      selItems.length
        ? selItems.map((p) => `<button type="button" class="remind-row" style="--c:${COLORS[p.stage]}" data-open="${esc(p.id)}"><span><span class="rc">${esc(p.company)}</span> <span class="rs">${esc(p.role)} · ${esc(LABEL[p.stage])}</span></span></button>`).join("")
        : '<div class="remind-empty">Nothing dated this day.</div>'
    }</div>` : ""}`;
  $("cal-prev").addEventListener("click", () => { calCursor = new Date(y, m - 1, 1); renderCalendar(); });
  $("cal-next").addEventListener("click", () => { calCursor = new Date(y, m + 1, 1); renderCalendar(); });
  $("cal-today").addEventListener("click", () => {
    if (ui.calView === "today") {
      ui.calView = "month";
    } else {
      ui.calView = "today";
      calCursor = new Date(); calCursor.setDate(1); ui.calSelected = "";
    }
    renderCalendar();
  });
  el.querySelectorAll(".cal-day.has").forEach((c) =>
    c.addEventListener("click", () => { ui.calSelected = c.getAttribute("data-date"); renderCalendar(); }));
  el.querySelectorAll("[data-open]").forEach((b) =>
    b.addEventListener("click", () => openDetail(b.getAttribute("data-open"))));
}

const TPL_KEY = "hoppy-tracker:templates";
const DEFAULT_TEMPLATES = [
  {
    name: "Application follow-up (email)",
    body: "Hi {recruiter},\n\nI wanted to follow up on my application for the {role} position submitted on {date}. I remain very interested in {company} and would welcome the chance to discuss how my experience could contribute to the team.\n\nThank you for your time and consideration.\n\nBest regards"
  },
  {
    name: "Gentle check-in (WhatsApp)",
    body: "Hi {recruiter}, hope you are doing well! I just wanted to check in on the {role} process - I am still very excited about {company}. Happy to provide anything else you need from me. Thanks again for considering my application."
  },
  {
    name: "After-interview thank-you",
    body: "Hi {recruiter},\n\nThank you for the conversation about the {role} position at {company}. I enjoyed learning more about the team and the challenges ahead, and I am even more enthusiastic about the opportunity. Please let me know the next steps whenever convenient.\n\nBest regards"
  }
];
let templates = [];

function loadTemplates() {
  try {
    const raw = localStorage.getItem(TPL_KEY);
    if (raw) {
      const arr = JSON.parse(raw);
      if (Array.isArray(arr)) return arr;
    }
  } catch (err) { /* fall through to defaults */ }
  return JSON.parse(JSON.stringify(DEFAULT_TEMPLATES));
}

function saveTemplates() {
  try { localStorage.setItem(TPL_KEY, JSON.stringify(templates)); } catch (err) { /* ignore */ }
}

function fillTemplate(body, p) {
  return String(body)
    .replace(/\{company\}/g, p.company || "")
    .replace(/\{role\}/g, p.role || "")
    .replace(/\{recruiter\}/g, p.recruiter || "")
    .replace(/\{date\}/g, p.date || "");
}

async function copyText(text, msg) {
  try {
    await navigator.clipboard.writeText(text);
    toast(msg);
  } catch (err) {
    const ta = document.createElement("textarea");
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); toast(msg); }
    catch (e2) { toast("Copy failed - please copy manually."); }
    ta.remove();
  }
}

function renderTemplates() {
  const el = $("templates");
  if (!el) return;
  const procOptions = state.processes
    .filter((p) => p.stage !== "notstarted")
    .map((p) => `<option value="${esc(p.id)}">${esc(p.company)} - ${esc(p.role)}</option>`).join("");
  el.innerHTML = `<div class="fu-box" style="margin-bottom:14px"><span class="follow-bunny" data-bunny="followup"></span><div style="flex:1"><div style="font-weight:800">Follow-up message templates</div><div class="krole">Copy a template as-is, or fill it for a specific process below.</div></div></div>` +
    templates.map((t, i) =>
    `<div class="tpl-card"><div style="font-weight:800">${esc(t.name)}</div><pre>${esc(t.body)}</pre>
       <div class="tpl-actions">
         <button class="btn" type="button" data-tpl-copy="${i}">Copy</button>
         <select data-tpl-proc="${i}" aria-label="Process for filled copy">${procOptions}</select>
         <button class="btn" type="button" data-tpl-fill="${i}">Copy filled</button>
         <button class="btn ghost" type="button" data-tpl-del="${i}">Delete</button>
       </div></div>`).join("") +
    `<form class="inline-form" id="tpl-form">
       <input id="tpl-name" required placeholder="Template name" style="flex:0 1 220px">
       <input id="tpl-body" required placeholder="Message - use {company} {role} {recruiter} {date}">
       <button class="btn primary" type="submit">Add template</button>
     </form>
     <p class="hint" style="margin-top:10px">Templates are stored on this device only (not synced yet). Placeholders fill from the selected process.</p>`;
  el.querySelectorAll("[data-tpl-copy]").forEach((b) =>
    b.addEventListener("click", () => copyText(templates[Number(b.getAttribute("data-tpl-copy"))].body, "Template copied.")));
  el.querySelectorAll("[data-tpl-fill]").forEach((b) =>
    b.addEventListener("click", () => {
      const i = Number(b.getAttribute("data-tpl-fill"));
      const sel = el.querySelector(`[data-tpl-proc="${i}"]`);
      const p = findProcess(sel ? sel.value : "");
      if (!p) { toast("Add a process first, then copy filled."); return; }
      copyText(fillTemplate(templates[i].body, p), "Filled template copied for " + p.company + ".");
    }));
  el.querySelectorAll("[data-tpl-del]").forEach((b) =>
    b.addEventListener("click", () => {
      templates.splice(Number(b.getAttribute("data-tpl-del")), 1);
      saveTemplates();
      renderTemplates();
    }));
  $("tpl-form").addEventListener("submit", (ev) => {
    ev.preventDefault();
    templates.push({ name: $("tpl-name").value.trim(), body: $("tpl-body").value.trim() });
    saveTemplates();
    renderTemplates();
    toast("Template added.");
  });
}

function shareSummaryText() {
  const c = counts();
  const a = analyticsData();
  const lines = [
    "Hoppy Tracker - my job search progress (" + todayStr() + ")",
    "",
    "Total processes: " + c.total + " (active " + c.active + ")",
    "Applied: " + c.applied + " · Interview: " + c.interview + " · Next round: " + c.next + " · Offers: " + c.offer + " · Closed: " + c.closed,
    "Response rate: " + a.responseRate + "% · Interview rate: " + a.interviewRate + "%",
    "Needs attention (quiet 14d+): " + a.quietCount,
    ""
  ];
  for (const p of state.processes) {
    if (["interview", "next", "offer"].includes(p.stage)) {
      lines.push("- " + p.company + " (" + p.role + ") - " + LABEL[p.stage] + (p.next ? " - Next: " + p.next : ""));
    }
  }
  return lines.join("\n");
}

function downloadShareHTML() {
  const c = counts();
  const rows = state.processes.map((p) =>
    `<tr><td>${esc(p.company)}</td><td>${esc(p.role)}</td><td>${esc(LABEL[p.stage])}</td><td>${esc(p.status || "")}</td><td>${esc(p.date || "")}</td></tr>`).join("");
  const html = "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>Hoppy Tracker - progress summary</title>" +
    "<style>body{font-family:system-ui,sans-serif;background:#070b16;color:#e2e8f0;padding:32px;max-width:900px;margin:0 auto}" +
    "table{border-collapse:collapse;width:100%}td,th{border:1px solid #1e293b;padding:8px 10px;text-align:left;font-size:14px}th{background:#131d34}</style></head><body>" +
    "<h1>Hoppy Tracker - progress summary</h1>" +
    `<p>${c.total} processes · ${c.active} active · ${c.interview} interview · ${c.next} next round · ${c.offer} offers · ${c.closed} closed</p>` +
    "<table><tr><th>Company</th><th>Role</th><th>Stage</th><th>Status</th><th>Date</th></tr>" + rows + "</table></body></html>";
  const blob = new Blob([html], { type: "text/html" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "hoppy-tracker-summary.html";
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
  toast("Share page downloaded.");
}

/* ---------- collapsible sections (persisted) ---------- */

const COLLAPSE_KEY = "hoppy-tracker:collapsed";

function loadCollapsed() {
  try {
    const arr = JSON.parse(localStorage.getItem(COLLAPSE_KEY) || "[]");
    return new Set(Array.isArray(arr) ? arr : []);
  } catch (err) { return new Set(); }
}

function saveCollapsed(set) {
  try { localStorage.setItem(COLLAPSE_KEY, JSON.stringify([...set])); } catch (err) { /* ignore */ }
}

function wireCollapsibles() {
  const collapsed = loadCollapsed();
  document.querySelectorAll("section.collapsible").forEach((sec) => {
    const id = sec.getAttribute("data-collapse");
    const btn = sec.querySelector(".sec-toggle");
    const isC = collapsed.has(id);
    sec.classList.toggle("collapsed", isC);
    if (btn) btn.setAttribute("aria-expanded", String(!isC));
  });
  // Delegated handler: works regardless of re-renders or listener timing.
  document.addEventListener("click", (ev) => {
    const btn = ev.target && ev.target.closest ? ev.target.closest(".sec-toggle") : null;
    if (!btn) return;
    const sec = btn.closest("section.collapsible");
    if (!sec) return;
    const id = sec.getAttribute("data-collapse");
    if (collapsed.has(id)) collapsed.delete(id); else collapsed.add(id);
    saveCollapsed(collapsed);
    const isC = collapsed.has(id);
    sec.classList.toggle("collapsed", isC);
    btn.setAttribute("aria-expanded", String(!isC));
  });
}

/* ---------- wiring ---------- */

function wireEvents() {
  $("btn-add").addEventListener("click", () => openForm(null));
  $("search").addEventListener("input", (ev) => { ui.query = ev.target.value; renderBoard(); hydrateBunnies($("board")); });
  $("stage-filter").addEventListener("change", (ev) => { ui.stage = ev.target.value; renderBoard(); hydrateBunnies($("board")); });
  $("btn-export").addEventListener("click", exportJSON);
  $("btn-share").addEventListener("click", () => copyText(shareSummaryText(), "Summary copied - paste it anywhere."));
  const acctSave = $("acct-save");
  if (acctSave) acctSave.addEventListener("click", () => saveUsername($("acct-username").value));
  const acctClear = $("acct-clear");
  if (acctClear) acctClear.addEventListener("click", () => saveUsername(""));

  const pwForm = $("pw-form");
  if (pwForm) {
    pwForm.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      if (!sbClient || !sbUser) { pwStatus("Sign in first to change your password."); return; }
      const problem = pwProblem($("pw-new").value, $("pw-confirm").value);
      if (problem) { pwStatus(problem); return; }
      pwStatus("Checking current password...");
      const { error: reErr } = await sbClient.auth.signInWithPassword({
        email: sbUser.email, password: $("pw-current").value
      });
      if (reErr) { pwStatus("Current password is incorrect."); return; }
      const { error } = await sbClient.auth.updateUser({ password: $("pw-new").value });
      if (error) { pwStatus(error.message); return; }
      $("pw-current").value = "";
      $("pw-new").value = "";
      $("pw-confirm").value = "";
      pwStatus("Password changed successfully.");
      toast("Password changed.");
    });
  }
  const pwRecover = $("pw-recover");
  if (pwRecover) pwRecover.addEventListener("click", () => sendResetEmail(sbUser && sbUser.email, $("pw-status")));
  const authRecover = $("auth-recover");
  if (authRecover) authRecover.addEventListener("click", () => sendResetEmail($("auth-email").value, $("auth-status")));
  const resetForm = $("reset-form");
  if (resetForm) {
    resetForm.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const st = $("reset-status");
      const problem = pwProblem($("reset-new").value, $("reset-confirm").value);
      if (problem) { st.textContent = problem; return; }
      if (!sbClient) { st.textContent = "Cloud sync is not configured yet (local mode)."; return; }
      const { error } = await sbClient.auth.updateUser({ password: $("reset-new").value });
      if (error) { st.textContent = error.message; return; }
      closeModal("reset-modal");
      toast("Password updated - you are signed in with your new password.");
    });
  }
  $("btn-io").addEventListener("click", () => {
    const panel = $("io-panel");
    const btn = $("btn-io");
    const opening = panel.hidden;
    panel.hidden = !opening;
    btn.setAttribute("aria-expanded", String(opening));
  });
  $("btn-reset").addEventListener("click", resetDemo);
  $("import-file").addEventListener("change", (ev) => {
    if (ev.target.files && ev.target.files[0]) importJSON(ev.target.files[0]);
    ev.target.value = "";
  });
  document.querySelectorAll("[data-close-detail]").forEach((b) =>
    b.addEventListener("click", () => closeModal("detail-modal")));
  document.querySelectorAll("[data-close-form]").forEach((b) =>
    b.addEventListener("click", () => closeModal("form-modal")));
  document.querySelectorAll("[data-close-auth]").forEach((b) =>
    b.addEventListener("click", () => closeModal("auth-modal")));
  document.querySelectorAll("[data-close-reset]").forEach((b) =>
    b.addEventListener("click", () => closeModal("reset-modal")));

  const authForm = $("auth-form");
  if (authForm) {
    authForm.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      if (!sbClient) { authStatus("Cloud sync is not configured yet (local mode)."); return; }
      const email = $("auth-email").value.trim();
      const password = $("auth-password").value;
      authStatus("Signing in...");
      const { error } = await sbClient.auth.signInWithPassword({ email: email, password: password });
      if (error) { authStatus(error.message); return; }
      closeModal("auth-modal");
      toast("Signed in - syncing your data.");
    });
    $("auth-signup").addEventListener("click", async () => {
      if (!sbClient) { authStatus("Cloud sync is not configured yet (local mode)."); return; }
      const email = $("auth-email").value.trim();
      const password = $("auth-password").value;
      if (!email || !password) { authStatus("Enter an email and password first."); return; }
      const username = cleanUsername($("auth-username").value);
      if (username === null) { authStatus("Username must be 2-24 characters: letters, numbers, dot, dash or underscore - or leave it empty."); return; }
      authStatus("Creating account...");
      const signUpOpts = { emailRedirectTo: window.location.origin + window.location.pathname };
      if (username) signUpOpts.data = { username: username };
      const { data, error } = await sbClient.auth.signUp({
        email: email, password: password,
        options: signUpOpts
      });
      if (error) { authStatus(error.message); return; }
      if (data.session) { closeModal("auth-modal"); toast("Account created - syncing your data."); }
      else authStatus("Account created - check your email to confirm, then sign in.");
    });
    $("auth-github").addEventListener("click", async () => {
      if (!sbClient) { authStatus("Cloud sync is not configured yet (local mode)."); return; }
      await sbClient.auth.signInWithOAuth({ provider: "github", options: { redirectTo: window.location.href } });
    });
    $("auth-google").addEventListener("click", async () => {
      if (!sbClient) { authStatus("Cloud sync is not configured yet (local mode)."); return; }
      await sbClient.auth.signInWithOAuth({ provider: "google", options: { redirectTo: window.location.href } });
    });
  }
  window.addEventListener("online", () => {
    syncAttempts = 0;
    if (syncDirty || readPendingSync()) scheduleSync(0);
  });
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden && (syncDirty || readPendingSync())) scheduleSync();
  });
  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") { closeModal("detail-modal"); closeModal("form-modal"); closeModal("auth-modal"); }
  });
  document.querySelectorAll(".modal-backdrop").forEach((bd) => {
    bd.addEventListener("click", (ev) => { if (ev.target === bd && bd.id !== "reset-modal") bd.hidden = true; });
  });

  $("process-form").addEventListener("submit", (ev) => {
    ev.preventDefault();
    const id = $("f-id").value;
    const stage = $("f-stage").value;
    const data = {
      company: $("f-company").value.trim(),
      role: $("f-role").value.trim(),
      stage: stage,
      status: $("f-status").value.trim(),
      date: $("f-date").value.trim(),
      next: $("f-next").value.trim(),
      recruiter: $("f-recruiter").value.trim(),
      note: $("f-note").value.trim()
    };
    if (!data.company || !data.role) { toast("Company and role are required."); return; }
    if (id) {
      const p = findProcess(id);
      if (!p) return;
      const oldStage = p.stage;
      Object.assign(p, normalizeProcess(Object.assign({}, p, data)));
      touch(p);
      if (oldStage !== stage) addEvent(p, `Moved from ${LABEL[oldStage]} to ${LABEL[stage]}`, todayStr());
      saveState();
      closeModal("form-modal");
      await_render_then(() => { if (ui.detailId === p.id) openDetail(p.id); });
      toast("Process updated.");
    } else {
      const p = normalizeProcess(Object.assign({ id: uid(), createdAt: new Date().toISOString() }, data));
      touch(p);
      state.processes.push(p);
      state.events[p.id] = seedEventsFor(p);
      saveState();
      closeModal("form-modal");
      renderAll();
      toast("Process added. Hop to it!");
    }
  });
}

function await_render_then(fn) {
  renderAll().then(fn);
}

function surfaceAuthErrorFromURL() {
  // Supabase redirects back with #error_description=... when an email or
  // OAuth link is invalid/expired - show it instead of failing silently.
  if (!window.location.hash || !window.location.hash.includes("error_description")) return;
  const params = new URLSearchParams(window.location.hash.slice(1));
  const msg = params.get("error_description");
  if (msg) toast("Sign-in link problem: " + msg.replace(/\+/g, " ") + " - please sign in again from the app.");
  try { history.replaceState(null, "", window.location.pathname + window.location.search); } catch (e) { /* ignore */ }
}

async function init() {
  wireEvents();
  wireCollapsibles();
  if (window.wirePwToggles) wirePwToggles(document);
  try {
    const q = new URLSearchParams(window.location.search);
    if (q.get("auth") === "login" || q.get("auth") === "signup") {
      const m = $("auth-modal");
      if (m) m.hidden = false;
    }
  } catch (e) { /* ignore */ }
  surfaceAuthErrorFromURL();
  templates = loadTemplates();
  await loadState();
  await renderAll();
  notifyStale(false);
  initCloud();
  if ("serviceWorker" in navigator) {
    try {
      // Versioned URL forces the browser to fetch the newest service worker
      // instead of waiting for its throttled periodic update check.
      const reg = await navigator.serviceWorker.register("sw.js?v=" + APP_VERSION);
      reg.update().catch(() => {});
    } catch (err) { console.warn("SW registration failed:", err); }
  }
}

document.addEventListener("DOMContentLoaded", init);
