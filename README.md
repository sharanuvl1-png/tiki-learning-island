# Tiki's Learning Island

Learning games for children aged 3 to 7: letters, numbers, puzzles, science, safety, art and move breaks. Stages follow age (Preschool, Nursery, LKG, UKG, 1st Std, with UK and US names too).

This repo is the Play Store version.

- **Web app:** `index.html` is the whole app. `sw.js` keeps it working offline; bump `CACHE` on every change. It is served by GitHub Pages at https://sharanuvl1-png.github.io/tiki-learning-island/
- **Privacy policy:** `privacy.html`
- **Android app:** `android/` is a Trusted Web Activity that opens the web app full screen. The "Android build" Action builds it.
  - Every build publishes a test APK at https://github.com/sharanuvl1-png/tiki-learning-island/releases/download/test-build/tiki-test.apk
  - The Play Store bundle (`.aab`) is built only when the upload key secrets are set: `UPLOAD_KEYSTORE_BASE64`, `UPLOAD_STORE_PASSWORD`, `UPLOAD_KEY_ALIAS`, `UPLOAD_KEY_PASSWORD`. Keys never go in the repo.
  - Full screen (no address bar) needs `https://sharanuvl1-png.github.io/.well-known/assetlinks.json` listing the app's signing key fingerprint.

No ads, no accounts, no tracking. Progress stays on the device.

Pictures are Microsoft Fluent Emoji (3D), MIT licence, bundled in `em/` (see `em/LICENSE-fluentui-emoji.txt`).
