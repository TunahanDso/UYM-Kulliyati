# UYM Scholar Desktop 0.1.0 — internal staging preview

Windows first; Tauri 2 + Rust + React/TypeScript. Real password login, catalog and current membership status. No sample books, mock accounts, payment or PDF reader. Session access token stays in Rust process memory; no persistent login or refresh yet. Registration with email OTP, password recovery and editable RLS-backed profile screens are implemented; live desktop acceptance remains. Closing the app clears local state; access tokens on the server can remain valid until expiry. No public release.

## Windows local build
Prerequisites: Node 22, Python 3, Rust stable MSVC, Microsoft C++ build tools and WebView2. Set the staging public publishable key for the build (never use a service role key).
```powershell
Set-Location scholar/desktop
$env:SCHOLAR_SUPABASE_PUBLISHABLE_KEY = (Read-Host "Staging publishable key").Trim()
npm install
python scripts/icons.py
npm run tauri dev
```
For a release executable run `npm run tauri build -- --no-bundle`. Executable: src-tauri/target/release/uym-scholar.exe. CI uses repository variable SCHOLAR_SUPABASE_PUBLISHABLE_KEY; if absent, build can be checked but login reports missing configuration. Set only the publishable key in that repository variable for future CI builds. No private credentials in the client.

## Manual acceptance
Check 900x600 and 1280x820, Windows display scaling 100/125/150%, light/dark, keyboard tab and Ctrl+K, sidebar collapse, wrong email/password, verified account login, live UYM-003 catalog, non-member status, refresh, logout. Do not use a service-role key. Use the in-app recovery screen for the original OTP test account if needed; it had no retained password. Test signup on a separate student address you control, email verification, duplicate username, invalid username, password recovery, fresh password login and profile persistence after logout. Never share OTPs or passwords. A recovery code is consumed when verified; request a fresh one if the subsequent password update fails. The book tile is a typographic placeholder, not the final cover. No PDF delivery from this version; reader belongs to G3. Server authorization remains authoritative; membership displayed by the client is a snapshot until refresh.

## Reproducibility
Initial dependency resolution is not locked yet; commit reviewed npm and Cargo lockfiles before beta. The internal executable is unsigned and requires installed WebView2. Production endpoint isolation, signed distribution, Windows keychain, refresh rotation and full security review remain release gates.
