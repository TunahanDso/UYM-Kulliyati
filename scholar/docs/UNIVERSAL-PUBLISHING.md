# Universal book discovery and publishing

## Authoring contract

A book may be introduced by a canonical authoring branch `work/uym-051-topic` (legacy `work/uym051-topic` also supported) or a standard manifest in `main:books/UYM-051/publication.json`.

```json
{
  "schema_version": 1,
  "book_id": "UYM-051",
  "title": "New volume",
  "chapters": [
    {"number": 1, "title": "Introduction", "status": "planned"}
  ]
}
```

A unique authoring branch overrides a canonical main-tree baseline. Two authoring branches for the same ID cause discovery to fail, never silently select the wrong source. Legacy Markdown/YAML editorial plans remain supported. IDs are canonical UYM-001 through UYM-999; expanding beyond three digits requires an explicit cross-layer schema change.

The discovery engine paginates branch results and resolves the canonical Git commit to its tree. If the recursive tree is truncated, it scans immediate book subtrees instead. Each candidate carries an immutable source commit. Build matrices are partitioned into groups of at most 200; actual large-scale CI quota behavior still needs load testing.

## Candidate and release boundaries

- A plan may have zero included chapters; it yields a catalog receipt but not a PDF.
- A draft is not a final release. Build runners have no publication credentials.
- The generic publisher has a credential-free `validate` mode, verifies canonical identity, chapter counts, PDF digest, size and page count, and uses the atomic `scholar_ci_preview` RPC for activation.
- The atomic SQL contract must be deployed and verified before the new publisher can be used against a live database. Final releases are preserved.
- The current branch is a candidate. The reusable build workflow is not a production scheduler. GitHub scheduled workflows must reside on the default branch. A trusted default-branch caller, changed-source selection, independent artifact verification, privileged activation and production readback are required before retiring the existing compatibility automation.
- Never pass service credentials to a runner that executes TeX, simulation generators, or other authoring-source code. Never use an artifact's claimed identity alone as permission to activate a preview.

## Verification

Run `python -m unittest discover -s scholar/publishing -p 'test_*.py'` after installing the publishing requirements and PyYAML. The CI catalog check also inspects the live discovered source commits without executing authoring code. Database contract and desktop checks are separate gates.

## Incremental orchestration and independent gate

The optional reusable workflow inputs `incremental: true` and `publish: true` enable the candidate release path. Incremental selection reads authoritative release and editorial state; a partial or failed publication is not treated as a checkpoint. Final releases are skipped. New books with zero included chapters can register editorial progress without an active PDF, but an existing release is preserved.

The three phases run in separate jobs: build (no publication credentials), independent archive verification (read-only GitHub access), and publication (only after both preceding phases succeed). The verifier compares receipt metadata with the trusted source commit, validates the GitHub archive digest, checks PDF integrity and emits an artifact/run-bound receipt. The publisher checks both artifact identities and the current source HEAD; if the branch advanced, the candidate is skipped and retried on the next run. Production credentials are scoped to the activation step. Preview version uses the CI run ID; database monotonic-version and atomic activation guards still apply.

The production database was observed to contain the universal activation function; the full new publish path has not yet been run against it. Before enabling a scheduler on main, verify the latest candidate CI, pin the reusable workflow and publisher checkout to the exact reviewed commit, grant only contents/actions read to the caller, and pass only named server credentials. Never use a mutable authoring branch as the publisher ref. Begin with a manual controlled publication, confirm catalog and active release readback, then enable a default-branch scheduled caller. Retire the compatibility automation only after observing autonomous updates.
