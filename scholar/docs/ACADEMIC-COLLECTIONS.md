# UYM engineering collections — scope correction

UYM is exclusively a multidisciplinary engineering collection. The 20 engineering departments across six faculties are taken from the official YTU faculties directory (https://yildiz.edu.tr/egitim/akademik-birimler/fakulteler), checked 2026-12-09. Non-engineering departments are excluded. Mathematics, physics, chemistry and biology remain engineering foundations, not separate non-engineering department packages. This is an independent editorial classification, not university endorsement or an official curriculum equivalence.

- Preserve UYM-001–050, the original mechatronics series.
- UYM-051–200: 150 additional planned engineering books, with explicit primary department assignments. The canonical registry is `engineering-plan.json` on main; all 150 directories contain README placeholders following the existing planned-book convention.
- A planned book is not a draft, compiled PDF or published release. No authoring manifest or fake chapter files are created for unstarted books.
- A book can have multiple topic tags and department assignments. Department collections use explicit assignments for expansion titles and editorial topic matches for original volumes. Additional cross-disciplinary assignments can be reviewed later.
- Collection membership never grants PDF access; preserve full-library subscriptions and account isolation.
- Desktop taxonomy: six engineering faculties, 20 departments, 32 topic categories, 25 collections (20 department collections and five editorial collections).
- Current server and native commands still constrain live publication to UYM-001–050. The new 200-title static candidate catalog does not override that safety boundary. Before writing/publishing UYM-051+, extend constraints, RPCs, edge validation, content delivery, native reader/workspace, discovery and tests together.
- The client data is a bundled snapshot. Move the registry and category metadata to a versioned authenticated server catalog as a separate change.
- Quality gates: authoring plan, real sources, mathematics, reproducible labs where applicable, references, independent validation, and publication integrity. No volume is counted as authored merely because its directory exists.

The first expansion target is 200 volumes, chosen to give each of the other 19 engineering departments a dedicated 7–8-volume initial plan without renumbering the original series. Further expansion depends on academic gap review, not arbitrary quotas.
