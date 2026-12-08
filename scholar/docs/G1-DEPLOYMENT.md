# G1 — staging deployment and acceptance
Status: identity and SMTP acceptance passed 2026-12-08; R2 round trip CI passed. No student identity or credentials recorded here.

1. Apply `supabase/migrations/202612080002_publication.sql` to staging only, then run `supabase/tests/publication_contract.sql` (transaction rollback). Do not apply migration twice.
2. Deploy Worker from `scholar/api` using Wrangler, after setting SUPABASE_PUBLISHABLE_KEY in Worker configuration. The only R2 binding is BOOKS (private staging bucket). Do not set a service-role key. No custom public bucket URL. Worker routes /health, GET /v1/books, GET or HEAD /v1/books/UYM-NNN/pdf. Use TLS and bearer JWT; desktop initially uses native HTTP, no permissive browser CORS.
3. Publisher workflow is manual and main-only; it becomes dispatchable once reviewed and merged. Create environment scholar-staging-publisher with main-only deployment restrictions and reviewer approval where plan supports it. Place the separate staging Supabase secret key there as SCHOLAR_SUPABASE_PUBLISHER_KEY only if willing to grant this trusted runner elevated access to the staging project; this is a broad Supabase service-role credential, not a limited publisher token. For production replace with a narrowly scoped database publisher credential or authenticated broker. Never place it in desktop/Worker. R2 secrets/variables already tested. Do not share secrets in chat.
4. Use an editorially approved PDF in dist/ and full source SHA. No drafts are published automatically. First run with activate=false; then inspect release/object and explicitly activate. Retrying identical identity is safe; changing bytes or source SHA requires new version. Explicit activation of previous version is rollback. Failed DB registration can leave an orphan R2 object (manual reconciliation; never delete blindly).
5. Live acceptance: health; unauthenticated 401; verified student without membership 403 for PDF; authorized staging student receives 200 and 206 byte ranges; HEAD returns length; revoke entitlement and repeat request for 403; checksum full download matches; hidden release not accessible. Verify no public bucket access. A successful empty-catalog query alone is not proof of RLS on populated releases.
6. Staging key rotation, abuse limits, production isolation, deployment approvals, auditing, download concurrency and session revocation behavior are release gates. Active streams already started are not retroactively revoked. No DRM/offline licensing claim.

## Owner deployment — Windows PowerShell
From a current checkout of the Scholar development branch:
```powershell
git pull --ff-only
Set-Location scholar/api
node --version
npx --yes wrangler@4 login
npx --yes wrangler@4 whoami
npx --yes wrangler@4 deploy
```
Use Node 22 or later. Verify that Wrangler lists the intended account. The account ID and R2 binding are fixed in wrangler.toml; stop if deployment requests a different account or a paid plan. In Cloudflare Worker Settings > Variables and Secrets add the staging SUPABASE_PUBLISHABLE_KEY as a text variable (public publishable key only) and deploy the settings. keep_vars preserves dashboard configuration on subsequent deploys.
Run `node smoke.mjs https://uym-scholar-api-staging.<your-workers-subdomain>.workers.dev` with the exact URL returned by deploy. /health is liveness; /ready probes R2 and Supabase with bounded timeout on upstream HTTP and exposes no configuration data. Limit readiness request rate before public production use; no automated polling is configured here. This verifies anonymous rejection, not membership enforcement on populated data.
