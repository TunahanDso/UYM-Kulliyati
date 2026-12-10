# Living Book v1 — source-bound publication

The PDF is not the canonical source. Git stores LaTeX and authored assets; archive it separately under editorial access. The repository is currently public: private R2 access does not make GitHub sources private. Do not expose raw source archives through the learner API. Store large binary assets in private R2; Supabase remains the release/entitlement authority and no database schema or RLS changes are made.

## Package identity and storage
A v1 package is tied to the exact verified PDF SHA-256, source commit, book ID and active release version. Objects are written only in the existing private staging bucket using:
- books/<book>/living/<pdf-sha256>/v1/blobs/<asset-sha256>
- books/<book>/living/<pdf-sha256>/v1/manifests/<manifest-sha256>.json (immutable)
- books/<book>/living/<pdf-sha256>/v1/current.json (small compare-and-swap pointer, updated last)
- editorial-source.tar (separate editorial archive; not uploaded by the learner staging tool; configure a separate private backup destination before archiving)

Each manifest contains reviewed element IDs, page/rectangle, exact source path and line range with digest, title/context, native formula LaTeX or a reviewed image asset, and an inventory of selected code, data, CAD, figure, audio and content assets. Unknown files are never automatically distributed or executed. SVG is an attachment; images displayed natively are raster assets only in v1. Audio and execution engines are not yet connected. The API uses the same verified-student, active-release and membership checks as PDF access; the package and asset hashes are also checked in the Tauri bridge. No public bucket URLs.

## Build and review
1. Run discover_living_materials.py against the exact source commit for a candidate inventory. This does not infer equation numbers or PDF locations.
2. Produce/verify the PDF through the existing isolated publisher. Use compiler-derived or reviewed mapping tied to that PDF hash. The builder rejects review_required or missing approval state; map elements to exact source line intervals and page coordinates; render TikZ figures via the trusted TeX build and add reviewed image assets. v1 accepts tracked assets only; generated artifacts must be reviewed and committed to the matching source snapshot or a later verified-build artifact contract implemented. Do not silently convert unknown TeX.
3. Build in a credential-free environment:
   python scholar/publishing/build_living_package.py --repo <checkout> --book UYM-001 --version <active-version> --pdf book.pdf --receipt verification.json --mapping living-map.json --out living-output
   The builder verifies receipt and PDF bytes, source commit and source/asset hashes; produces manifest, deduplicated blobs and an editorial-only archive.
4. In a separately trusted staging job, validate the receipt/map provenance before executing stage_living_package.py --folder living-output. It writes immutable objects and verifies readback; pointer last; PDF activation untouched. For metadata improvements to the same PDF, supply --expected-revision <previous-manifest-sha256>; previous revisions remain immutable. A concurrent writer cannot silently replace the current pointer. Never invoke TeX, simulation code or Pandoc in a privileged job.
5. Deploy tested Worker and signed desktop release. Older books or unavailable packages fall back to PDF interaction, with improved crop/context detection. No fake source material shown.

## Map schema
schema_version: 1; state: approved; book_id; source_commit; pdf_sha256; assets: [{id,role,path,sha256}]; elements: [{id,kind,page,rect:[x,y,w,h],title,description,source:{file,start,end,sha256},asset?}].
Coordinates are normalized relative to the full PDF page, page indices are 1-based physical PDF pages. Formula source is a complete equation/equation*/displaymath environment. Unsupported macros fall back to PDF. Graph/figure/box requires reviewed visual asset. IDs are stable author/editor IDs; never infer identity by a coincidentally matching equation number alone.

## Next integration gate
Main autonomous publishing currently pins a previously tested reusable workflow. Do not change the pin or bypass its independent verifier / OIDC gate in this release. Extend the unprivileged build and independent verification archive contract, then canary one book and backfill all active releases. Build a compiler-origin map exporter (stable labels, SyncTeX or explicit LaTeX instrumentation) and semantic chapter representation; evaluate Pandoc JSON AST / LaTeXML with custom UYM environments and coverage tests. Native whole-book reflow, graph parameters, experiment manifests, audio timings, source backups, and release promotion remain subsequent milestones. A new format does not imply full live engine deployment.
