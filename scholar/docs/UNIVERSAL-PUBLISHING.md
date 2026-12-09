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
