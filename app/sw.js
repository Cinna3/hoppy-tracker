/* Hoppy Tracker service worker - caches the app shell and bunny SVGs so the
   app opens offline. Shell files (HTML/JS/CSS/config) are network-first so
   new deploys apply immediately; other assets are cache-first with a
   background refresh. Bump CACHE_VERSION when precached assets change. */
const CACHE_VERSION = "hoppy-v33";
const SHELL = [
  "./",
  "./index.html",
  "./reset.html",
  "./reset.js",
  "./pw-toggle.js",
  "./login.html",
  "./login.js",
  "./styles.css",
  "./config.js",
  "./app.js",
  "./seed-data.json",
  "./manifest.webmanifest",
  "./icon-192.png",
  "./icon-512.png"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_VERSION)
      .then((cache) => cache.addAll(SHELL))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE_VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET") return;
  // App shell (page, JS, CSS, config, manifest): network-first so updates
  // apply on the next load instead of waiting for a service-worker update
  // check. Falls back to cache when offline.
  const url = new URL(request.url);
  const isShell = request.mode === "navigate" || /\.(html|js|css|json|webmanifest)$/.test(url.pathname);
  if (isShell) {
    event.respondWith(
      fetch(request).then((response) => {
        if (response.ok && url.origin === self.location.origin) {
          const copy = response.clone();
          caches.open(CACHE_VERSION).then((cache) => cache.put(request, copy));
        }
        return response;
      }).catch(() => caches.match(request))
    );
    return;
  }
  event.respondWith(
    caches.match(request).then((cached) => {
      const network = fetch(request).then((response) => {
        if (response.ok && new URL(request.url).origin === self.location.origin) {
          const copy = response.clone();
          caches.open(CACHE_VERSION).then((cache) => cache.put(request, copy));
        }
        return response;
      }).catch(() => cached);
      return cached || network;
    })
  );
});
