# OC01 interior / exterior reconciliation

December 20, 2026. Central tracking: rkneece/43-cedar-blender#44.

Baseline website main: 398def1007b7b0d49565e52517f401ed5dd182a9.

Bruce's December 9 plan establishes two upstairs bedrooms and **two bathrooms**. The accepted EX33 exterior and later owner decisions have not yet been integrated into both interior floors. OC01 records 21 coordination areas, explicit source links, accepted design intent and remaining conflicts. The dining-window request is **big and bold**; final grouping and opening sizes are pending. No dimensions or structural design are inferred or issued.

The planner shows a floor-filtered schedule in F1/F2/Exterior Proposed Layout and a status notice in interior Proposed Render/Photoreal. A printable HTML schedule contains all sources. Existing image records, asset maps, existing/proposed navigation images and original architectural sheets are preserved. Old F2 navigation is explicitly identified as historical. New rendering and photoreal counts are zero.

`assemble.py` applies the notes, schedule and interface. `SCHEDULE.json` is the machine-readable design record. `check.cjs` verifies record/image preservation, source links, floor filtering, deep links and desktop/mobile behavior. Existing architectural/exterior/ADU checks remain applicable.

Remaining model work: resolve dimensions and structural support zones; resolve porch/deck and kitchen-door conflicts; integrate the coordinated openings, ceilings, stairs and doors into one model; render both upstairs bathrooms as well as bedrooms/landing; refresh affected downstairs views; make geometry-matched photoreals.
