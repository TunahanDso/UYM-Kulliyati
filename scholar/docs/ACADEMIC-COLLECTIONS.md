# UYM academic collections — expansion contract

## Scope
UYM is an independent, multidisciplinary academic collection. Academic directory labels are based on the YTU official faculties page, checked 2026-12-09. Faculty assignments can change; the directory is a versioned snapshot, not a claim of university approval or an official curriculum map.

- Faculty/unit is an organizational grouping; department/program is a directory identity.
- Subject category is an independent academic classification; a book can have several.
- Collection/package is an ordered editorial group or a category-based selection. Department collections are generated from the department's selected subjects.
- A collection is not an entitlement. Existing full-library access, complimentary subscriptions, PDF integrity, and account isolation must not change as a result of browsing a package.
- The initial 50-volume plan remains an identifiable collection, with original book IDs preserved. Empty fields indicate no matching books yet, not completed academic coverage.
- Suggested cross-discipline matches require editorial review before being promoted to curriculum recommendations.

## Next stages
1. Move the versioned taxonomy and per-book subject metadata to an authenticated read-only server catalog. Keep a validated offline cache. Admin-only writes with explicit grants, RLS and audit history. Add stable collection IDs, descriptions, ordering and optional explicit inclusion/exclusion rules. No credentials in desktop.
2. Extend identifier validation end to end (database constraints, publishing RPC and edge functions, content delivery worker, desktop native commands, local annotations, catalog discovery, build verification). Current server/desktop native limit is UYM-050; the UI union is prepared for additional IDs, but that does NOT remove backend limits. Test UYM-051 and UYM-999 in a non-production environment before enabling them. Evaluate a larger ID schema separately before exhausting three digits.
3. Define new books via reviewed publication manifests and taxonomy metadata. Preserve the canonical publication manifest schema until an explicit versioned upgrade; do not silently alter authoring contract. Start with gaps in mathematics, physics, computing, electrical engineering, mechanical engineering and materials; grow to the full academic directory.
4. Provide a collections screen with counts of planned, in-writing and readable books, and distinguish those states. Optional saved interests and notification filters may be added.
5. Commercial packages, if requested, require a separate entitlement design, server-side checks, overlapping rights, migration tests and explicit pricing decisions. Existing full-library members must retain their access.

## Initial implementation
The seed is in `scholar/desktop/src/academicTaxonomy.json`, the composable filter model is `academicTaxonomy.ts`, and the browser controls live in `CatalogView.tsx`. All 50 originally planned books have editorial topic tags. The 50 directory entries and 43 topic categories produce 50 department collections plus four curated collections. The UI is a candidate, not a released version. Taxonomy is currently bundled in the client, not remotely administered.
