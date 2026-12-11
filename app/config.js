/*
 * Hoppy Tracker runtime config.
 * Fill in your free Supabase project URL and anon/publishable key here
 * to enable accounts + cloud sync (see supabase/README-Setup.md).
 * The anon key is PUBLIC by design - Row Level Security restricts it to
 * the signed-in user's own rows. NEVER put the service_role key here.
 * Leave both empty to run in local-only mode.
 */
window.HOPPY_CONFIG = {
  supabaseUrl: "https://uiwluublcttgnzmdotzb.supabase.co",
  supabaseAnonKey: "sb_publishable_i1WgF9EmoEst6a6K4PuvNw_rld1X2yk",
  // Web Push (Phase 2, optional): public VAPID key once generated - see
  // supabase/PUSH-Setup.md. Leave empty to use local notifications only.
  vapidPublicKey: ""
};
