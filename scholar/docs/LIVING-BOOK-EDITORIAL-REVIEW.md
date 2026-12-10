# Editorial review worksheet and selection compiler

After independent sidecar verification, CI emits review-worksheet.json and decision-template.json with the exact PDF, source commit and review archive digests. The worksheet is regenerated from verified artifacts; it does not trust a locally edited candidate list. Formulas keep their compiler coordinates and exact source; visual samples need explicit page/rectangle confirmation; unselected entries never enter the learner package. All generated data and authored assets are separately selectable. The decision template has no selections and remains review_required. A named reviewer must make an explicit approved decision and select IDs. The compiler rejects wrong release, worksheet digest, unknown IDs, duplicates, empty approval and invalid coordinates. The reviewer field is only an audit label; trusted CI must authenticate reviewers before staging.

To prepare the mapping in a trusted editorial workspace, download the exact original review and verification archives with selected.json, keep the same clean source checkout, and run:

python scholar/publishing/prepare_living_review.py --repo source --book UYM-003 --source SOURCE_SHA --directory review --out editorial-review --decisions decisions.json

Use the produced approved-mapping.json and the same verification receipt and PDF with build_living_package.py --review-dir review. The decision file is separate from the worksheet; only the explicit selected IDs, editorial title/context, and visual geometry are applied. Native reading_pages are not automatically approved here because prose completeness requires separate coverage review. No credential or storage operation is performed. The package can still be reviewed locally before any staging.
