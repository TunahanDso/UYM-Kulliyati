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
