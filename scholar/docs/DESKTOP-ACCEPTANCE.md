# Windows desktop — internal acceptance runbook

Scope: G2 desktop, first G3 reader and G4 local workspace. G1 staging service acceptance is recorded separately. This is a test plan, not a passing report. Do not merge to main or distribute to students until the relevant gates have evidence.

## A. Build provenance
1. Open the latest Scholar desktop Windows run for the candidate commit. Require successful frontend compilation, Rust unit tests, release build and artifact upload. Record commit SHA, run ID, exact EXE SHA-256, file size and configuration state.
2. Repository Actions variable SCHOLAR_SUPABASE_PUBLISHABLE_KEY must contain the staging **public publishable key** before building an online candidate. Never set a service-role key in desktop build inputs. Build without it is compile-only and login will report missing configuration.
3. Download uym-scholar-windows-x64-internal from the successful run's Artifacts. Extract to a new directory. Check Get-FileHash and record result. Unsigned executable for controlled internal use only. Keep Windows protections enabled; if policy blocks it, build locally or arrange signing rather than bypassing protection. WebView2 and supported Windows required.
4. Optional verifier: `powershell -File scholar/tools/verify-desktop.ps1 -Executable <path-to-exe> -Commit <candidate-sha> -RunId <run-id>` reports PE architecture, SHA-256 and Authenticode status. Supply `-ExpectedSha256` only from an independently trusted build record; hashing locally alone is not proof of provenance. The script does not execute by default and does not establish functional acceptance.

## B. Manual matrix
| ID | Action | Pass evidence |
|---|---|---|
| D01 | Launch EXE; resize to 900x600 and 1280x820 at 100/125/150% display scale | Visible controls, no clipped bottom, independent scrolling |
| D02 | Toggle themes, collapse sidebar, keyboard Tab and Ctrl+K | Controls reachable, focus visible |
| D03 | Attempt registration with non-YTU address, invalid login | No session, clear error |
| D04 | Register separate student account controlled by tester, confirm OTP | Actual verified account and catalog |
| D05 | Recover password through approved account flow, login with new password | Old password rejected, new password accepted |
| D06 | Save profile; logout and login; try duplicate username | Persisted profile and useful duplicate error |
| D07 | Verified student with no entitlement | UYM-003 listed, reading denied |
| D08 | Owner grants short staging entitlement to dedicated test account only | Refresh shows active membership, open UYM-003 |
| D09 | Open PDF and check first/middle/last pages and actual page count | 322 pages for known UYM-003 release; no external viewer |
| D10 | Rapid navigation, zoom, fit-width, outline and search | No render race or crash; valid destinations and results |
| D11 | Save page position, bookmark and note; close/reopen then restart | Same account and release restore the stored values |
| D12 | Sign into second authorized test account on same Windows user | First account's notes/bookmarks not displayed |
| D13 | Edit and delete note; navigate with unsaved changes; return to library | Correct persistence and discard warning |
| D14 | Owner revokes test-only entitlement; close then reopen reader | New PDF access refused; catalog remains visible |
| D15 | Expired session, interrupted network and recovery | No fake success; valid refresh or login prompt; transient error retryable |
| D16 | Logout; restart | No persistent session in current preview |

## C. Record
For each test record PASS/FAIL/BLOCKED, candidate commit, Windows version/scaling, and actual result. Screenshots must exclude email addresses, OTPs, passwords, bearer tokens and key values. Failed or skipped tests stay open. Test PDF is processed in memory, not explicitly written to disk; local study DB contains unencrypted notes. Not a DRM solution. Already-loaded PDF bytes cannot be revoked retroactively. Use non-sensitive notes. Do not enable production payments or persistent authentication from this build.

Remaining release gates: dependency locks, signed installer/update, credential store, local-data protection and export/delete, larger-book range reader, accessibility, security review and production isolation.

## First compiled candidate — 2026-12-08

| Evidence | Result |
|---|---|
| Candidate commit | `83664b1f86a6968598f56a51c5976dbf81751dc2` |
| Windows Actions run | [48134823136](https://github.com/TunahanDso/UYM-Kulliyati/actions/runs/48134823136) |
| Frontend compilation | PASS |
| Rust tests | PASS: 5 passed, 0 failed |
| Release executable | PASS: uym-scholar.exe |
| Artifact | [16202443082](https://github.com/TunahanDso/UYM-Kulliyati/actions/runs/48134823136/artifacts/16202443082) |
| ZIP bytes | 5624268 |
| ZIP SHA-256 (GitHub artifact digest, not EXE hash) | `889b822aaad67c0523ea7ce72c46d9f05646b4eb5c591aa81ddeebc2e59684f2` |
| Staging publishable key at build time | EMPTY in job logs; compile-only candidate |
| Windows launch / live account / reader / study acceptance | NOT RUN |

The five Rust tests cover credential validation, book ID validation, institution domain, session expiry and workspace persistence/isolation in an in-memory SQLite test. They do not establish actual GUI functionality or disk persistence across app restarts. The release is unsigned and is not for distribution to students. Configure the repository public variable and start a fresh workflow run for online acceptance.


## Online-configured internal candidate — 2026-12-08

- Source: 0c85825e85c7b16fb73083dba990e03df4b9843f
- [Windows run 48139633329](https://github.com/TunahanDso/UYM-Kulliyati/actions/runs/48139633329): SUCCESS. Staging Auth key preflight, frontend build, Rust tests, release executable, build manifest and artifact upload all successful.
- [Artifact 16208075712](https://github.com/TunahanDso/UYM-Kulliyati/actions/runs/48139633329/artifacts/16208075712): 5624766 ZIP bytes, archive SHA-256 6c621a248d835bd5941384e8c3c83a4ae9bd48623f04b2e34aea4b4418c79d39. Archive digest is not the EXE checksum; use the included build-manifest.json for executable SHA-256.
- Owner reported the earlier compile-only build opened and displayed the registration screen, but registration was blocked by missing configuration. New build resolves the configuration preflight; live desktop registration, OTP, profile, reading and workspace tests remain open.
- No production distribution, no persistent credential storage, no main merge.


## Owner-reported desktop acceptance — Build #49, 2026-12-08

Owner explicitly reported PASS for the following on the online-configured Windows candidate (run 48139633329):
- EXE launches.
- Student signup succeeds.
- Verification email arrives.
- OTP verification succeeds.
- Student profile saves.
- UYM-003 appears in the library.

Evidence is owner confirmation, not an independently captured GUI trace. D04 and the save portion of D06 are accepted; full D01, profile persistence after logout, duplicate username, password recovery, and entitlement/reader/workspace acceptance remain open. No personal identifiers or credentials recorded. Next: dedicated staging test account, bounded test entitlement, reader and persistent study acceptance, then revoke the test entitlement.


## Owner-reported G3/G4 acceptance — Build #49

Owner explicitly marked all ten reader/workspace checks PASS on the online-configured internal candidate:
1. Active trial membership and successful opening of UYM-003.
2. 322 pages displayed.
3. Page navigation.
4. Zoom and fit-width.
5. Embedded table of contents.
6. In-book text search.
7. Personal note creation.
8. Bookmark creation.
9. Reading position restored after signing in again.
10. Notes and bookmarks preserved after signing in again.

This records user-reported functional results, not an independently captured GUI trace. D08–D11 core functionality passes on owner confirmation; forced termination, full DPI/resizing matrix, note edit/delete, discard warning, second-account GUI isolation, release change, invalid release/transport, expiry/recovery and revocation remain separate acceptance gates. SQLite account/release isolation unit test previously passed. Temporary desktop49-test-* trial should be revoked for the dedicated test account only, then reader closed and reopened after refresh to verify denial while catalog remains visible. Do not infer production readiness or DRM from these tests.

## Build #49 revocation follow-up
Owner reported all three checks correct: membership inactive, catalog preserved, reader access denied after test revocation. Owner confirmation only; no independent raw SQL result or HTTP transcript. This closes the core revocation flow on owner report; it does not prove retroactive removal of already-open bytes.
