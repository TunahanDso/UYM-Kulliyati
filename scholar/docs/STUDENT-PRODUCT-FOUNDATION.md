# Student-only product foundation
Status: staged implementation, not a live payment launch.

Single product definition: product/policy.json. Currency TRY, integer kuruş. Department monthly 149 / annual 1490 TL, Unlimited monthly 249 / annual 2490 TL, publication 49.99 TL. Free student access to catalogue, community and existing personal tools. No professional plan, teams, calls, private messaging or enterprise features. Publication approval precedes checkout; payment never awards SP. A verified reader vote is the sole reputation source. One vote = one point is the proposed initial coefficient; author cannot vote for own publication. Six approved level icons/colors. No academic-title claim.

## Integration gates
1. Department entitlement: server-curated mapping of books to one or more departments, including shared foundations. Do not authorize from client taxonomy. Preserve existing library grants. Per-book check in Worker and RLS; new client catalog exposes available vs entitled. Never issue a whole-library grant for a department order.
2. Checkout: provider-hosted browser page. Backend creates immutable order snapshot (user, SKU, department/publication, amount/currency). Only verified provider webhook plus API confirmation can settle; uniqueness on provider payment ID and event ID; atomic transaction grants access or publishes approved version. Idempotent retries, cancel/renew/refund/chargeback, reconciliation and audit. No card data in app. domain.verifySettlement checks normalized receipt fields, not webhook signature; no production adapter yet.
3. Student identity: exact verified institution email is not proof of current enrollment; allowlisted school domains and server-approved affiliation, periodic re-verification, no editable JWT user metadata authorization. Campus groups scoped by university and its department; four channels only. Forum topics unique per user per Istanbul calendar week, including deleted topics. Moderation, rate limiting, report and appeal.
4. Publications: draft -> submitted -> changes requested/approved -> pending payment -> published. Freeze approved revision and bind order to it. Reject plagiarism/copyright abuse; no claim of peer review. Free reading by verified students, votes only by other verified students, one per publication, reversible, server-derived score. No direct messages, teams or artificial scores.
5. Release: RLS tests under anon/student/other school/service role, webhook forged/replayed/refund tests, successful desktop build, staging end-to-end, legal sign-off, explicit go-live. No production changes or test charges in this branch.

## Owner checklist
- Choose legal seller with accountant; confirm tax status, invoice/VAT classification, trade name and commercial bank account.
- Apply for provider hosted checkout and recurring subscriptions, including one-off publication charges. Ask for sandbox, signed webhook activation, chargeback/refund and payout terms, monthly/transaction fees, debit-card support. Compare iyzico and PayTR offers.
- Provide public product website, merchant contact, legal terms, recurring billing/renewal and cancellation disclosure, refunds, privacy/KVKK and student content/moderation rules. Accountant/legal advisor checks current obligations including ETBIS where applicable.
- No secrets in chat/repo. Enter credentials only in designated secret storage. Production is separate from staging; keep charging disabled until acceptance.
- Existing project is UYM Scholar Staging; it is not automatically a production payment environment.
