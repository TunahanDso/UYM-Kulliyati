# G5 — Administrator membership foundation

Status: source and disposable PostgreSQL contract CI candidate, not deployed. No real user was modified. Existing complimentary memberships and payment entitlements remain unchanged.

## Authority

- Operator provisions a verified YTU account into scholar_admins through the trusted SQL console only. No client can assign roles. A disabled role takes effect on the next RPC.
- Each admin RPC requires an authenticated, verified non-banned student, enabled role and Supabase JWT aal2. Enrollment/verification UI is a separate milestone. Signup email OTP is not a substitute for MFA.
- Exact email lookup, no bulk enumeration endpoint. Complimentary grants from 1–366 days, mandatory reason, no self-grant or self-revoke. Each request has a caller-generated UUID; same actor and exact arguments replay the same result. Mismatched retries fail. Revoking a payment-issued entitlement is not part of this interface.
- Mutations and audit insert share a transaction. Direct client access to administrator and audit tables is revoked. Audit records are owner/operator-readable only, not tamper-proof against database owner. No secret/service-role key in desktop app.
- One complimentary grant does not override another active entitlement; revocation targets a specific row. An already-open PDF is not remotely erased. Overlapping grant durations are not automatically stacked.

## Next acceptance

1. Run isolated PostgreSQL CI. Its synthetic auth functions do not demonstrate real Supabase JWT verification.
2. Review and apply the migration only to staging. Do not automatically provision any actual account.
3. Implement Supabase TOTP enrollment/challenge and AAL2 token renewal through the Rust session boundary; no password/OTP/seed logging or retention. Dedicated admin tab after verified authorization, exact account lookup, reason/duration, explicit confirmation and idempotent retry. No service role in app.
4. Owner tests ordinary student / AAL1 / AAL2 / disabled admin, invalid target, retries and revocation, including multiple entitlements and audit. Production payment/refund state requires separate design and tests.
5. Production threat model, retention of audit data and operator permissions before deployment.
