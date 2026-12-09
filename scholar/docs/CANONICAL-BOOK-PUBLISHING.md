# Canonical source and publication policy
- Canonical collection is main/books/UYM-NNN. All authoring should target only the applicable book directory on main.
- Existing author branches remain temporarily because ongoing writing sessions may still use them. Reconciliation imports only registered changed book trees, checks ancestry and common TeX inputs, refuses divergent edits, and never imports author workflows.
- Each book has independent build, verification and activation. The publisher uses the actual 20% included-chapter threshold and preserves the last verified PDF.
- A 100% written book is not automatically an accepted first edition. Technical tests, PDF structure, bibliography and visual review must be evidenced. The independent UYM-004 and UYM-007 acceptance workflows generate technical evidence and PDFs; final edition promotion requires verified acceptance. Simulation results are not hardware certification.
- Current source import records are in BOOK-SOURCE-IMPORT.json. Old branches must not be deleted until the last writer is migrated.
