# Mark4 10 mechanical fit check

**Open.** The nominal mounting pattern matches. No verified frame assembly or physical measurements were available for collision testing. This study uses Astra Flight PCB blob 56239a7. Regenerate the gauge after moving parts.

![Mounting template](fit.svg)

Import [astra-fit.step](astra-fit.step) into Onshape. The 32 solids represent a drilled board, 20 selected courtyard envelopes and 11 orange plug-access volumes. The board midplane is Z=0, with USB toward negative Y. Align the four holes to the stack axes. Check the board and component solids against the actual frame first, then show the access volumes and check plugs. Try 90-degree rotations if necessary. The [template](fit.svg) prints at 100% on A5 landscape. Verify the scale line. Both views use the same top-down coordinates.

## Measurements and assumptions (mm)

- [Frame listing](https://www.team-blacksheep.com/product/geprc-mark4-10-frame) and [kit specifications](https://www.getfpv.com/commercial-industry-drones/geprc-mark4-10-frame.html) give 30.5 square M3 mounting and nominal 30 standoffs. Neither establishes the usable bay at the board elevation.
- PCB 52 square × 1.6, holes Ø3.2 at ±15.25 on each axis. Edges project 10.75 beyond the screw centerlines. Check 26 from the stack center in each direction, including corners. A 54 square clear area gives 1 margin per edge. Plate overhang alone is acceptable if unobstructed.
- Nearest non-hole courtyard is 4.10 from a mounting center. An Ø8 washer leaves just 0.10 nominal radial margin there. Check actual hardware, tolerances, carbon isolation and tool access. The holes are grounded. Soft mounts need their own drill review.
- C5 and C13 use 10.5 height, C16 7.7 and L1–4 use footprint height labels. J21 uses an assumed 7. Other modeled connectors and L301 use an assumed 4. The resulting 16.1 total leaves 13.9 nominal across both sides for spacers, plates intruding into the bay, wiring and any ESC. Reserving 1 above and below leaves 11.9 for remaining hardware in a simple stacked arrangement. Check the ESC separately. The current BOM lists separate ESCs.
- Orange boxes extend to 36 from center, a trial 10 beyond the PCB edge. These are local checks, not a required 72 square opening. Verify actual plugs, latches and wire bend radii on all four edges. J20 follows the USB edge mark. J21 also needs vertical cable access during debugging.
- The STEP was reimported and checked for valid geometry. It omits small parts, mating hardware, cables and the frame. Courtyards approximate horizontal size. Confirm actual component heights before releasing the layout.
