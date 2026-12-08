# G4 — local study workspace (first implementation)

SQLite bundled with Rust; database `study-v1.sqlite3` in Tauri app_local_data_dir. No PDF or token in this DB. Notes are plain text on disk, protected only by the Windows user account permissions, not encryption. Do not use for confidential notes on a shared OS account. No cloud sync, backups or cross-device transfer yet.

Identity is the authenticated Supabase user UUID from the native Auth response, never a caller-supplied account ID. The native verified PDF IPC response has a 64-byte ASCII SHA-256 prefix followed by PDF bytes. Study state keys are (account UUID, canonical book ID, release SHA-256). New release starts with separate state; existing annotations are retained rather than silently moved to another page. Native commands validate identifiers and page numbers, use bound SQL parameters and explicit bookmark/note writes. App-level account isolation is not an OS security boundary.

Position autosaves after a short debounce and flushes on return to library. One editable note per page (4000 chars), blank save removes it. Unsaved drafts stay in memory during navigation; return to library warns before discarding. Forced process termination can lose drafts and the last debounced position. No OCR or text-coordinate anchors yet.

## Acceptance pending
- Run Rust SQLite isolation and mutation test plus Windows compilation.
- Open UYM-003 under temporary staging entitlement, navigate, bookmark, write Turkish note, close/reopen and restart; verify values.
- Login as another authorized test account (same OS user) and confirm no first account data appears. Change release hash and verify separation; return to original hash and verify preservation.
- Test disk permission failure, note removal, rapid navigation and close with unsaved drafts.
- Next: encrypted or OS-protected data policy, explicit export/delete independent of library access, schema migration, sync and conflict handling, Windows credential storage, native large-book range transport. No claim of G4 completion.


## Workstation UX and planner increment (after Build #49)

- Four application palettes (Porcelain, Midnight, Parchment, Graphite), device-local non-sensitive appearance preferences and motion toggle; system reduced-motion takes precedence. PDF colors remain original.
- Read-only account summary, explicit edit and cancel; first-time profile creation remains mandatory in the initial account view.
- Resizable reader panel (220–460 px) with pointer and keyboard separator, focus mode, reading progress and shared focus timer.
- A page note can have one normalized visual pin (x/y 0–1); notes and pins updated in one SQLite transaction and scoped to authenticated UUID + book ID + release SHA. Existing unpinned notes retained. No freehand ink, multi-pin annotations, text selection highlighting or PDF mutation.
- Local planner with monthly calendar, dated events, completion/reopen/delete, one-time in-app reminders and 15/25/50-minute focus timer. Native SQLite queries scope by session account. Timer continues across views while app and session remain active, resets on logout/exit. Reminder appears during active app session when due or overdue; no Windows background notification, recurring events, cloud sync or external calendar integration.
- New tables are additive; old records should remain intact. Actual migration on existing Windows installation not yet accepted. Notes remain unencrypted on disk.

Acceptance: confirm four palettes and restart persistence; 900x600 at DPI 100/125/150%; profile form hidden after save; resize via pointer and keyboard; focus and exit; create pin at known PDF location, zoom and resize, restart, verify position and text, edit/delete; add calendar event, complete/reopen/delete, verify restart persistence and account isolation; due reminder dismiss, timer start/pause/reset, cross-view timer continuity, logout reset. All new checks pending latest Windows build and owner test.


## Notebook increment after Build #71

Build #71 succeeded (Windows run 48146787823, artifact 16208837801); live UX acceptance remains open. This next increment adds independent local academic notes, one optional TeX expression per document, account-scoped page-note index and copy into an independent note. SQLite additive notebook table (max 200 documents/account, title 160 chars, body 24000 chars, formula 2000 chars), explicit save/update/delete and cross-account mutation rejection unit test. Page note list bounded at 1000, carries book ID and exact release SHA prefix. Copy does not change original or establish a live link. Local KaTeX 0.19.1 rendering with trust disabled, bounded expansion and size; no remote math rendering, arbitrary HTML or symbolic computation. Unsaved drafts prompt on in-app navigation/logout, but app exit, session expiration and process termination can lose drafts. No sync, cloud upload, OS credential changes or encryption in this increment.

Acceptance: existing database migration; notebook create/search/update/delete, Ctrl+S, cancel navigation, restart persistence; second-account denial; page-note copy preserves original; valid and invalid equations, matrices and integrals under CSP, light/dark/sepia/slate. Confirm no external resources fetched by math renderer. Do not infer runtime acceptance from successful compilation.

## Reader markup and separate timer increment
- Wheel scrolls within page, then switches at its edge with threshold and debounce. Reverse enters previous page at its bottom. Ctrl+wheel changes PDF scale, not browser UI zoom. Not continuous multi-page virtualization.
- Separate SVG overlay supports pointer pen, freehand translucent yellow highlighting, typed labels, object eraser, five ink colors, adjustable width, 20-step local undo/redo, explicit save and debounced autosave. Existing page pin/notes preserved. Normalized coordinates scoped to authenticated UUID + book + release + page; additive SQLite table. No PDF mutation, no native handwriting recognition, no pressure-dependent strokes, no text-selection highlight. Bounds: 300 marks/page, 1000 points/stroke, 500 KB serialized page payload. Local plaintext, draft can be lost on abrupt process exit.
- Timer has own sidebar page, progress ring, presets and 1–180 minute custom duration. Removed timer card from calendar; reader compact timer and dashboard remain shared. Reminders still in-app only.
- Acceptance pending: mouse wheel at top/bottom; high-resolution trackpad; Ctrl+wheel; pen/mouse/touch; move between pages and zoom with marks; eraser and undo/redo; persistence after restart; migration and cross-account isolation; 900x600/DPI scaling. No Windows UI acceptance asserted.
