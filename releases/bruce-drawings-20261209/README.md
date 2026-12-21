# December 9 architectural drawings

Central register: https://github.com/rkneece/43-cedar-blender/issues/43

Add the delivered C.N.Z. Drafting / Ogunquit River Builder drawing set to Proposed · Layout.
Exterior includes the perspective, four elevations and the building sections. Floor 2 includes the floor plans and sections. Floor 1 includes the main/second-floor plan sheet. Eight gallery entries reuse five full-sheet lossless 3600px previews and one unchanged original PDF. Printed sheet numbers are 1, 2, 3, 5 and 6; PDF pages remain 1–5, including correct page fragments in download links.

Original PDF SHA256: `4ccf5a8ce314ddabe436361e958ed2c4623615a5501aa56f70e7a79ee29a8926`.

Production baseline: `d7b42cef4fc47625c0e26dee6b5363d3a97d1c63`. Preserve all 771 existing records, image URLs and navigation maps. Drawings retain their December 9 date and do not override later owner design decisions or move gallery pins. Update the older gallery verification cohorts to exclude this additive release.

Rebuild: `python releases/bruce-drawings-20261209/assemble.py SOURCE_PDF`.
Verify: `python releases/bruce-drawings-20261209/check-preservation.py`, then `node releases/bruce-drawings-20261209/check-drawings.cjs`. Shared viewer QA verifies desktop/mobile startup, previous resources, ADU history and accepted EX33/U20 content. Dedicated drawing checks verify all eight entries, 3600px sheet decoding, PDF byte hashes and page links on desktop and mobile, and exclusion from unrelated stages/floors. The archive workflow packages the exact source, original PDF and previews with independent remote readback before promotion.
