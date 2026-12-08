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
