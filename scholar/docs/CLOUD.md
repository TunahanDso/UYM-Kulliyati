# Scholar Cloud — backup foundation (candidate)
 
## Scope and privacy
The local SQLite study workspace remains the source of truth in current desktop releases. No existing notes, drawings, or planner entries are uploaded by this candidate. The first cloud feature is explicit, account-owned backup, not automatic merge or background sync. A backup must never include passwords, access/refresh tokens, other account data, or book PDFs. Cloud storage is not end-to-end encrypted; the user must be told this before opting in.

## Protocol
One backup row per verified student. The server owns revision and timestamp. Native client reads the current revision, exports an allowlisted snapshot of that account's workspace, validates each record, then calls scholar_cloud_put(expected,payload). Zero is first creation. A null result means revision conflict; fetch metadata and ask the user to resolve, never silently overwrite. Passing null payload explicitly clears backup and increments the revision (tombstone). No automatic restore. A local backup must precede a restore; validate and preview differences before a single transactional import. Preserve release hash for page state and drawings; never transfer annotations to a different PDF revision by guessing page mappings.

## Contract and remaining gates
- PostgreSQL contract: scholar/supabase/contracts/cloud_backup.sql (not a deployed migration).
- RLS isolation, verified institution account, one row per account, 2 MiB JSON bound, allowed top-level keys, revision conflict and tombstone tests on disposable database.
- Native client validation must be stricter than server top-level JSON shape, including field limits, normalized coordinates and release identity. Direct Data API writes to own payload are permitted by the invoker contract; the supported client uses compare-and-set.
- Future desktop work: native export, size check, manual upload and download preview, explicit clear, transactional import, local backup, account-switch and conflict tests.
- Before deployment: create a proper migration using Supabase migration tooling, review and test on staging, verify advisors and permissions. Do not enable background upload until opt-in UX and privacy review are complete.

## Native candidate increment
- cloud_backup.rs implements a version-1 typed allowlist snapshot from account-scoped SQLite queries. It excludes credentials, identity columns, PDF bytes, unrelated accounts and local notification-delivery flags. Export takes a consistent read transaction, rejects oversize data rather than truncating, and has a 1.5 MB compact JSON client limit below the 2 MiB server contract (server may still reject expanded JSONB).
- Validation checks 50 catalog IDs, lowercase release hashes, page ranges, duplicate locations, note text, normalized pins, existing markup rules, planner and notebook limits. No unknown JSON fields are accepted.
- Restore uses an immediate SQLite transaction, validates before mutation, rejects nonempty target workspaces, allocates fresh planner/notebook IDs, and resets local reminder delivery state. No automatic overwrite or destructive merge. Account identity must be supplied by the native authenticated session; the snapshot itself never selects an account.
- Native contract CI uses a disposable Linux Rust/SQLite harness. Round-trip, account isolation, corrupt/duplicate rejection, rollback and no-overwrite tests are included. The module is not wired into the desktop invoke handler or deployed to Supabase in this increment.

## Desktop candidate increment
- Manual status check, summary counts, explicit upload/replace, empty-workspace restore and cloud clear are wired into the native commands and Cloud sidebar view. Only summaries, SHA-256 snapshot digests and revision metadata cross the native-to-UI boundary. Bearer tokens and snapshots stay in native Rust.
- Before upload, re-export and compare preview digest; compare-and-set server revision prevents accidental stale writes by this client. Before restore, re-fetch and verify revision and digest; SQLite refuses any nonempty local target. Clear uses the reviewed revision and does not touch local records. Native response body size is bounded. Planner reloads after restore.
- No automatic upload, no automatic merge, no deployment in this increment. Full desktop compilation and real authenticated endpoint tests remain gates before making Cloud available to students. Users must explicitly consent; the cloud data is not end-to-end encrypted. The server-side direct-write caveat above remains.
