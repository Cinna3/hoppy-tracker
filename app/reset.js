/*
 * Hoppy Tracker standalone password-reset page (app/reset.html).
 * The email recovery link lands HERE, outside the app: no board, KPI or
 * account data is reachable until a new password is set. On success it
 * redirects back to the app, where the (new) session signs the user in.
 */
"use strict";

const $ = (id) => document.getElementById(id);

function pwProblem(newPw, confirm) {
  if (!newPw || newPw.length < 8) return "New password must be at least 8 characters.";
  if (newPw !== confirm) return "New passwords do not match.";
  return "";
}

function showError(msg) {
  const e = $("reset-error");
  if (e) { e.hidden = false; e.textContent = msg; }
  const loading = $("reset-loading");
  if (loading) loading.hidden = true;
  const wrap = $("reset-form-wrap");
  if (wrap) wrap.hidden = true;
}

async function initReset() {
  if (window.wirePwToggles) wirePwToggles(document);
  if ("serviceWorker" in navigator) {
    try {
      const reg = await navigator.serviceWorker.register("sw.js?v=33");
      reg.update().catch(() => {});
    } catch (e) { /* offline or unsupported - page still works */ }
  }
  const hashParams = new URLSearchParams(window.location.hash.slice(1));
  const queryParams = new URLSearchParams(window.location.search);
  const errDesc = hashParams.get("error_description") || queryParams.get("error_description");
  if (errDesc) {
    showError("This reset link is invalid or has expired. Go back to Hoppy Tracker and request a new one from the sign-in screen. (" +
      errDesc.replace(/\+/g, " ") + ")");
    return;
  }
  const cfg = window.HOPPY_CONFIG || {};
  if (!cfg.supabaseUrl || !cfg.supabaseAnonKey) {
    showError("Cloud sync is not configured yet (local mode) - password reset is unavailable.");
    return;
  }
  let recovered = false;
  try {
    const mod = await import("https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm");
    const sb = mod.createClient(cfg.supabaseUrl, cfg.supabaseAnonKey);
    const unlock = () => {
      recovered = true;
      $("reset-loading").hidden = true;
      $("reset-form-wrap").hidden = false;
    };
    sb.auth.onAuthStateChange((evt) => { if (evt === "PASSWORD_RECOVERY") unlock(); });
    const { data } = await sb.auth.getSession();
    if (data && data.session) unlock();
    setTimeout(() => {
      if (!recovered) {
        showError("This reset link is invalid or has expired. Go back to Hoppy Tracker and request a new one from the sign-in screen.");
      }
    }, 3500);
    $("reset-form").addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const st = $("reset-status");
      const problem = pwProblem($("reset-new").value, $("reset-confirm").value);
      if (problem) { st.textContent = problem; return; }
      const { error } = await sb.auth.updateUser({ password: $("reset-new").value });
      if (error) { st.textContent = error.message; return; }
      // End the recovery session: the user must sign in fresh on the
      // separate login page with the new password.
      try { await sb.auth.signOut(); } catch (e) { /* continue either way */ }
      const banner = $("reset-success");
      if (banner) banner.hidden = false;
      st.textContent = "Password updated successfully. Redirecting to sign-in...";
      setTimeout(() => { window.location.href = "login.html"; }, 1500);
    });
  } catch (err) {
    console.warn("Reset page init failed:", err);
    showError("Could not load the reset tool. Go back to Hoppy Tracker and try again.");
  }
}

document.addEventListener("DOMContentLoaded", initReset);
