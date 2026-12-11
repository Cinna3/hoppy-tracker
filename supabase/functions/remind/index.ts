// Hoppy Tracker - "remind" Edge Function (Phase 2 server push).
// For each user with a push subscription, counts their processes that have
// been quiet for 14+ days (stages prepared/applied/interview/next) and
// sends one Web Push notification per user. Expired subscriptions (410)
// are deleted. Intended to be called daily by pg_cron (see PUSH-Setup.md).
//
// Required secrets (Supabase Dashboard > Edge Functions > Secrets, or
// `supabase secrets set ...`): VAPID_PUBLIC_KEY, VAPID_PRIVATE_KEY,
// VAPID_SUBJECT (e.g. mailto:you@example.com). SUPABASE_URL and
// SUPABASE_SERVICE_ROLE_KEY are injected automatically.
import { createClient } from "jsr:@supabase/supabase-js@2";
import webpush from "npm:web-push@3";

const STALE_DAYS = 14;
const STAGES = ["prepared", "applied", "interview", "next"];

Deno.serve(async () => {
  try {
    const publicKey = Deno.env.get("VAPID_PUBLIC_KEY") || "";
    const privateKey = Deno.env.get("VAPID_PRIVATE_KEY") || "";
    const subject = Deno.env.get("VAPID_SUBJECT") || "mailto:hoppy-tracker@example.com";
    if (!publicKey || !privateKey) {
      return new Response(JSON.stringify({ error: "VAPID keys not configured" }), { status: 500 });
    }
    webpush.setVapidDetails(subject, publicKey, privateKey);

    const supabase = createClient(
      Deno.env.get("SUPABASE_URL") || "",
      Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") || ""
    );

    const { data: subs, error: subErr } = await supabase
      .from("subscriptions").select("id,user_id,endpoint,p256dh,auth");
    if (subErr) throw subErr;

    const staleBefore = new Date(Date.now() - STALE_DAYS * 86400000).toISOString();
    const byUser = new Map<string, { count: number; companies: string[] }>();
    for (const sub of subs || []) {
      if (!byUser.has(sub.user_id)) byUser.set(sub.user_id, { count: 0, companies: [] });
    }
    for (const userId of byUser.keys()) {
      const { data: stale, error } = await supabase
        .from("processes")
        .select("company")
        .eq("user_id", userId)
        .in("stage", STAGES)
        .lt("updated_at", staleBefore);
      if (error) throw error;
      const agg = byUser.get(userId)!;
      agg.count = (stale || []).length;
      agg.companies = (stale || []).slice(0, 3).map((r) => r.company);
    }

    let sent = 0;
    let removed = 0;
    for (const sub of subs || []) {
      const agg = byUser.get(sub.user_id)!;
      if (!agg.count) continue;
      const payload = JSON.stringify({
        title: `Hoppy Tracker - ${agg.count} process${agg.count > 1 ? "es" : ""} need attention`,
        body: agg.companies.join(", ") + (agg.count > 3 ? ` +${agg.count - 3} more` : ""),
        url: "/hoppy-tracker/"
      });
      try {
        await webpush.sendNotification(
          { endpoint: sub.endpoint, keys: { p256dh: sub.p256dh, auth: sub.auth } },
          payload
        );
        sent++;
      } catch (err) {
        const status = (err as { statusCode?: number }).statusCode;
        if (status === 410 || status === 404) {
          await supabase.from("subscriptions").delete().eq("id", sub.id);
          removed++;
        } else {
          console.error("push failed", status, err);
        }
      }
    }
    return new Response(JSON.stringify({ sent, removed }), {
      headers: { "Content-Type": "application/json" }
    });
  } catch (err) {
    console.error(err);
    return new Response(JSON.stringify({ error: String(err) }), { status: 500 });
  }
});
