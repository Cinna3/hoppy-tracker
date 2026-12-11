/*
 * Hoppy Tracker standalone login page (app/login.html).
 * Reached after a successful password reset (and directly by URL).
 * Accepts the account email OR the optional app username (looked up in
 * the public.profiles table - see supabase/usernames.sql), then the
 * password. On success it redirects into the app, where the persisted
 * Supabase session signs the user in.
 */
"use strict";

const $ = (id) => document.getElementById(id);

function loginStatus(msg) {
  const el = $("login-status");
  if (el) el.textContent = msg || "";
}

function showError(msg) {
  const e = $("login-error");
  if (e) { e.hidden = false; e.textContent = msg; }
  const form = $("login-form");
  if (form) form.hidden = true;
}

async function initLogin() {
  if (window.wirePwToggles) wirePwToggles(document);
  if ("serviceWorker" in navigator) {
    try {
      const reg = await navigator.serviceWorker.register("sw.js?v=33");
      reg.update().catch(() => {});
    } catch (e) { /* offline or unsupported - page still works */ }
  }
  const cfg = window.HOPPY_CONFIG || {};
  if (!cfg.supabaseUrl || !cfg.supabaseAnonKey) {
    showError("Cloud sync is not configured yet (local mode) - sign-in is unavailable. The app still works locally.");
    return;
  }
  let sb;
  try {
    const mod = await import("https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm");
    sb = mod.createClient(cfg.supabaseUrl, cfg.supabaseAnonKey);
  } catch (err) {
    showError("Could not load sign-in. Check your connection and try again.");
    return;
  }
  $("login-form").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const ident = $("login-id").value.trim();
    const password = $("login-pass").value;
    if (!ident || !password) { loginStatus("Enter your email or username and your password."); return; }
    loginStatus("Signing in...");
    let email = ident;
    if (!ident.includes("@")) {
      const { data, error } = await sb.from("profiles")
        .select("email").eq("username", ident.toLowerCase()).maybeSingle();
      if (error) {
        const msg = String(error.message || error.code || "");
        if (/profiles|42P01|PGRST204|schema cache/i.test(msg)) {
          loginStatus("Username sign-in isn't enabled yet - sign in with your email address for now.");
        } else {
          loginStatus("Could not look up that username - try your email address.");
        }
        return;
      }
      if (!data) {
        loginStatus("No account with that username found - try your email address.");
        return;
      }
      email = data.email;
    }
    const { data: signInData, error } = await sb.auth.signInWithPassword({ email: email, password: password });
    if (error) {
      loginStatus("Invalid email/username or password.");
      return;
    }
    // Self-heal: if this account has a saved username in its metadata but
    // no profiles row yet (saved before the table existed, or a sync was
    // missed), create the username -> email mapping now that we are
    // authenticated. Future username sign-ins will then resolve.
    try {
      const un = signInData && signInData.user && signInData.user.user_metadata
        ? signInData.user.user_metadata.username : null;
      if (un) {
        await sb.from("profiles").upsert({
          username: String(un).toLowerCase(),
          email: signInData.user.email || email,
          user_id: signInData.user.id,
          updated_at: new Date().toISOString()
        }, { onConflict: "username" });
      }
    } catch (e) { /* profiles table optional - email sign-in already succeeded */ }
    loginStatus("Signed in - taking you to Hoppy Tracker...");
    setTimeout(() => { window.location.href = "./"; }, 400);
  });
}

document.addEventListener("DOMContentLoaded", initLogin);
