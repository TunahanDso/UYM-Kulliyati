# Scholar signed update channel

0.2.0 source adds native Tauri updater and Settings UI. Internal --no-bundle builds have updater disabled. The existing unsigned portable EXEs cannot update themselves. First installation must be the signed NSIS package. Tauri's update signature is not Windows Authenticode; SmartScreen may still warn.

Owner setup:
- Generate a Tauri signing key locally (npm run tauri signer generate -- -w <private path outside repo>; see official CLI documentation; do not overwrite an existing signing key). Store private key and password securely; never paste into chat or Git. Back up key offline.
- GitHub Actions secret TAURI_SIGNING_PRIVATE_KEY = private key contents, TAURI_SIGNING_PRIVATE_KEY_PASSWORD = password (if used). Variable SCHOLAR_UPDATE_PUBLIC_KEY = public key contents.
- Separate distribution bucket only, never the private book bucket. Use a public HTTPS custom domain/base path dedicated to app installers. Set SCHOLAR_UPDATE_BASE_URL to base URL without latest.json. Verify routing matches bucket root. Set SCHOLAR_UPDATE_R2_ENDPOINT, SCHOLAR_UPDATE_R2_BUCKET and scoped secrets SCHOLAR_UPDATE_R2_ACCESS_KEY_ID / SCHOLAR_UPDATE_R2_SECRET_ACCESS_KEY.
- Set required reviewers on scholar-signing and scholar-update-publication environments if supported by repository plan. Restrict tags scholar-v* to authorized release maintainers. Set SCHOLAR_UPDATE_AUTO_PUBLISH=true only after checking distribution configuration; otherwise workflow builds and retains signed artifacts, not public upload.
- Confirm source versions in package.json, Cargo.toml, tauri.conf.json and UI agree. Push a tag scholar-v0.2.0 at approved commit. Workflow produces installer + signature + latest manifest; publishing job writes immutable versioned artifact before latest pointer. No downgrades. Use signed-version enforcement. For future version, bump versions and repeat tag after acceptance; publication failure may leave immutable orphan version prefix, requiring operator reconciliation rather than overwrite.
- Install first signed candidate; next approved version 0.2.1 tests actual update from app. Check valid update, cancellation, invalid signature, tampered manifest version, no update, network failure, preservation of SQLite and theme, no private credentials in installer. Existing app data path stays same identifier. Avoid exit while unsaved data exists. No automatic silent install.
- Signing pipeline not yet exercised with real keys or endpoint. No public update availability asserted. Official reference: https://v2.tauri.app/plugin/updater/


## One-time owner bootstrap (Windows PowerShell)

Run locally, not on a shared machine or in a recorded terminal. Do not share CLI output containing key material.
```powershell
$dir = Join-Path $env:LOCALAPPDATA 'Tunix\ScholarSigning'
$key = Join-Path $dir 'scholar-update.key'
New-Item -ItemType Directory -Path $dir -Force | Out-Null
if ((Test-Path -LiteralPath $key) -or (Test-Path -LiteralPath ($key+'.pub'))) {
  throw 'Signing key already exists. Reuse it; never regenerate over it.'
}
npm.cmd exec --yes --package @tauri-apps/cli@2.12.0 -- tauri signer generate -w "$key"
if ($LASTEXITCODE -ne 0) { throw 'Signing key generation failed.' }
if (!(Test-Path -LiteralPath $key) -or !(Test-Path -LiteralPath ($key+'.pub'))) { throw 'Expected key pair missing.' }
```
Choose a strong password in the local prompt and keep it with an encrypted backup of the private key. Do not pass passwords on command lines. Repository settings: https://github.com/TunahanDso/UYM-Kulliyati/settings/secrets/actions . Copy the private file contents directly into the named secret, password into its separate secret, and the public file contents into the named Actions variable. Never paste the private key, password, OTP or token into chat. The private key stays out of Git and the installer. If a key already exists, use it rather than this generation command.

Choose a dedicated app-distribution R2 bucket and HTTPS hostname/path (not the books bucket); keep automatic publication disabled until endpoint and manifest have been verified. Do not tag a release until the current candidate passes live Windows acceptance. Only owner confirmation of setup status is needed, not any credential values.

## Accepted baseline and ongoing distribution — 2026-12-09
- 0.2.0 signed bootstrap: successful run 48166994388, artifact 16221139411.
- 0.2.2 signed build: successful run 48173601545, artifact 16225246202; immutable R2 publication and public installer/manifest byte verification: run 48179374093.
- Owner confirmed on 2026-12-09 that installed 0.2.0 detected 0.2.2 and completed the in-app update successfully; updated app works. Separate preservation of notes/ink has not been explicitly confirmed.
- Ongoing channel: release/scholar, promoted with increasing semver; public manifest version gate skips already published versions, rejects older versions and fails closed if the manifest cannot be fetched. SCHOLAR_UPDATE_AUTO_PUBLISH must be true for automatic distribution of a successful approved release. Build and publish locks are separate; publication remains serialized. No need to re-download a standalone EXE for supported future upgrades.
