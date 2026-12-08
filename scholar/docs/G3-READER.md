# G3 reader — first internal implementation

The desktop reader uses PDF.js with its bundled local worker. The Rust process is the only network client. The read_book IPC command accepts a canonical UYM identifier, never a URL or R2 object key. On each open it renews an expiring in-memory session, reads the active release under student RLS, requests the PDF from the Worker (which independently authorizes access), checks version and size, bounds transfer to 32 MiB, and validates SHA-256 before passing bytes via binary IPC. No explicit plaintext PDF is written to disk.

The reader renders one page at a time, cancels superseded render tasks, bounds canvas pixel count, has page number, previous/next, keyboard navigation and zoom. PDF.js 5.7+ no longer accepts the legacy isEvalSupported option; XFA is disabled; no external links or attachment controls are exposed. Closing destroys the document task. This is not DRM: the already-loaded bytes are in the process and revocation is not retroactive. Closing does not guarantee secure erasure or prevent OS paging. No offline licensing or persistent tokens; Windows credential storage remains a separate gate.

The navigation panel now reads embedded PDF outlines (internal destinations only, bounded depth and count), resolves page destinations, scans extracted text for Turkish-normalized queries with cancellation and progress, and shows one excerpt per matching page (up to 200). Ctrl+F opens search. Width-fit uses ResizeObserver, and session-only bookmarks disappear on close. Search is text extraction, not OCR or per-occurrence highlighting. No persistent reading position, notes or bookmarks yet.

## Acceptance (not yet performed)
- Build Windows executable, check PDF.js worker loads under CSP/WebView2.
- Verified student without membership: reader denied even if UI stale. Grant temporary staging entitlement: open UYM-003, verify 322 pages, first/middle/last page, rapid page change, zoom and window resizing. Revoke entitlement, close and reopen: denied.
- Expiry/refresh: rotate token once under concurrent requests, invalid refresh returns login, transient network failure remains retryable; explicit logout clears in-memory session.
- Test missing release, changed version, wrong hash, oversized book and interrupted transfer.
- Check outline destinations, text search and cancellation, Turkish Unicode, width-fit on resize, session bookmark add/remove, and empty-outline/scanned PDF behavior.
- Remaining: byte-range native transport for larger books, persistent reading position, notes, durable bookmarks, text selection/accessibility, dependency locks and security audit. Do not claim full G3 completion from a compile.
