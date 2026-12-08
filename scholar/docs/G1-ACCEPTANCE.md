# G1 staging acceptance — 2026-12-08
Recorded from owner-provided live test output and verified GitHub jobs. No student identifiers, keys or tokens.

- Actual YTU signup and OTP verification, password login, non-YTU rejection and initial entitlement denial passed.
- Resend SMTP delivery verified.
- Publication SQL migration and rollback contract test reported successful by owner.
- Worker unit tests: 16 passed; live public smoke: 7 passed.
- First-book staging upload: GitHub Actions run 48129718456 successful.
- UYM-003 1.0.0, 322 pages, 2634351 bytes, sha256 61d158a258eebe8ab6b4aa9653918d1e61fc2f05d79d5f9eda5d06a8f10c2874, source adf13dfd11777421f04333b7b68c369a6c6e9347.
- Live existing student login and populated catalog, 403 without membership, authorized HEAD, 206 byte range (1024 bytes), full download and SHA-256 match passed.
- Test entitlement revocation and final catalog preservation reported successful by owner; raw final transcript not received.

G1 staging acceptance closed on owner confirmation. This is not production readiness. Production credentials isolation, abuse controls, audit, payment, desktop security and release engineering remain.
