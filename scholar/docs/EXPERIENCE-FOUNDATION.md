# Scholar 0.3 — experience foundation

This release adds the first GUI wave, not backend services. Existing library, PDF reading, annotations, calculator, planner, timers and authentication remain. No in-house TRS/Hydronom/world-engine integration and no new solver, AI, payment, or messaging dependency is introduced.

Navigation: Learning (dashboard, library, labs, audio); Study (notes, calculator, calendar, timer); Community (groups/forum, publications, messages); Account (notifications, account, settings). The optional study dock is available in the application and PDF reader. Reader context includes stable book ID, current page and release. Focus mode hides the dock. Existing study data is unchanged.

Laboratory directory covers mathematics/control, code, circuits, CAD, robotics, embedded, physics/CAE and automation. The directory has search and tool detail views; real experiment execution requires approved external engines and validated experiment manifests. No fabricated output or interactive solver is shipped.

Audio provides mode, book selection, and speed preference controls. No playback or generated audio is claimed until actual assets and a playback service exist. The reader material tab includes an actual local KaTeX preview for user-entered formulas using the existing dependency, and separate graph and figure views with explicit unavailable states. LaTeX semantic extraction, source/page mapping, formula/figure synchronization and audio generation are future contracts, not implemented here.

Assistant provides context and an editable question draft. No question is submitted, no model token consumed, no quota or payment charged. Future backend must provide source/version provenance, scoped access, model routing, rate/cost limits and explicit tool permission.

Community UI has university/department scope, General, Courses and exams, Technical Q&A, Internship and careers; forum draft with one-topic-per-week policy displayed (server enforcement pending), private messages empty state, and publication draft/preview (49.99 TRY per publication; no checkout). Reputation only from readers' publication likes; no synthetic counts, rankings or messages. University selector is currently YTU only, matching existing authentication scope. Department selection is browse context, not membership. Forum and publication drafts are retained in memory across navigation during the authenticated session and cleared on logout or expiration; never transmitted. Assistant drafts remain panel-local. No payment, account access or entitlement changes.

Next: independently validate third-party engines and licenses, define versioned LaTeX/experiment schema, build secure service contracts and server authorization, add persistence/moderation/abuse controls, then connect real features behind capability checks.
