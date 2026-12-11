# Hoppy Tracker - Android TWA setup (Bubblewrap)

A Trusted Web Activity (TWA) wraps the live PWA
(https://cinna3.github.io/hoppy-tracker/) as an Android app published
on Google Play. The PWA is already TWA-ready: HTTPS on GitHub Pages,
manifest with name/icons/screenshots, service worker.

## Prerequisites (one-time, on your computer)

1. JDK 17+ (`java -version`)
2. Android SDK command-line tools (Bubblewrap can install the needed
   SDK pieces): https://developer.android.com/tools/sdkmanager
3. Node.js 18+ and the Bubblewrap CLI:

       npm install -g @bubblewrap/cli

4. Google Play developer account: https://play.google.com/console
   (one-time US$25) - only needed at submission time.

## Build steps

1. Initialize from the live manifest:

       bubblewrap init --manifest https://cinna3.github.io/hoppy-tracker/manifest.webmanifest

   Suggested values: package ID `com.cinna3.hoppytracker`,
   app name `Hoppy Tracker`, launcher icon from `app/icon-512.png`,
   theme color `#070b16`, navigation color `#070b16`,
   `display: standalone`, orientation `default`.

2. Generate the signing key (`bubblewrap generate-signing-key` or
   `keytool`), and **back it up safely** - losing it means you can
   never update the Play listing again.

3. Get your key's SHA-256 fingerprint:

       keytool -list -v -keystore <your.keystore> -alias <alias>

4. Host Digital Asset Links so Android trusts the TWA:
   create `.well-known/assetlinks.json` served from
   `https://cinna3.github.io/hoppy-tracker/.well-known/assetlinks.json`
   with your package name + SHA-256 fingerprint, e.g.:

       [{
         "relation": ["delegate_permission/common.handle_all_urls"],
         "target": {
           "namespace": "android_app",
           "package_name": "com.cinna3.hoppytracker",
           "sha256_cert_fingerprints": ["<YOUR_FINGERPRINT>"]
         }
       }]

   Then add a copy step for `.well-known/` to the Pages workflow
   assemble step (mirror the existing `cp` pattern in
   `.github/workflows/pages.yml`).

5. Build and test locally:

       bubblewrap build
       adb install app-release-signed.apk   # or bundle for Play

6. In Play Console: create the app, upload the signed `.aab`,
   fill the listing from `Store-Listing.md` (icon, screenshots,
   feature graphic in `store-assets/`), add the privacy policy URL,
   submit for review.

## Notes

- iOS has no TWA equivalent; iOS users install the PWA from Safari
  (Share > Add to Home Screen). A Capacitor wrap is the iOS path if
  store presence is ever needed (Apple Developer Program US$99/year).
- Keep the PWA and TWA versions in lockstep: the TWA always loads the
  live site, so app updates ship by pushing to `main` - no rebuild
  needed unless the manifest/icons change.
