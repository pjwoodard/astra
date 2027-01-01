# Mark4 10 packaging study

**Physical verification open.** The [V0 E55](../../docs/propulsion.md) has a documented mounting pattern. Its exact populated outline, solder and wire clearances remain unverified. Both assemblies use a generic central ESC volume.

![Full-scale gauge](fit.svg)

Print at actual size on A5 landscape and verify the 50 mm line. The [STEP gauge](astra-fit.step) contains the drilled 52 × 52 × 1.6 board, 12 component envelopes and eight orange plug reservations. J2 now sits opposite J1. The closest post gaps are 3.475 at J2, 2.225 at J1 and 0.975 at J30. Check real plugs, simultaneous USB and power access, debug access and cable bend radii.

## Trial dimensions in mm

- The reviewed STEP has Ø3.8 holes on a 30 square. The PCB has Ø3.2 grounded holes on a 30.5 square. Remove the 20 square center hardware for the trial. An M3 shaft centered on the PCB leaves 0.046 radial margin in the frame. Test for binding, insulation and isolation before accepting.
- Replace four 25 end posts with 30 and four 18 center posts with 23. Verify thread engagement and the revised camera support. Preserve the 7 step above the arms.
- Target a 45.6 across × 40 fore-aft × 8 high ESC space with 30.5 square mounts. This leaves 1.535 to the clamps. The 44 deep rectangular trial intersected carbon. Recheck any different geometry.
- Astra stack from lower plate inner face uses 2 base gap, 8 ESC, 2 component gap, 4 underside, 1.6 PCB and 10.5 top components. Total 28.1 leaves 1.9 to the upper plate plane. Check compressed hardware and coax separately. Borg H7 uses a 38.5 square × 11.6 assumed reservation with 1 lower gap.
- Replace the 18.9 opening side plates for the 20 wide DJI camera. The [prototype mounts](mounts.md) use a fixed 10° yoke and a dual-column M10 tray. Structural review remains open. Rear O4 Pro sits between the RP3 and regulator, with an overhead coax path. Check camera view, cooling, antenna exits and SD access.
- Check battery straps, balance, wiring, GPS mast and propeller sweep against actual hardware. The pack reservation is 155 × 52 × 52. Retention, tolerances, thermal behavior and most fasteners are outside this screen.

## Reproduce locally

Use a clean copy of this folder, Python with CadQuery 2.7.0 and NumPy, and the original user-supplied GEPRC MK4 10in STEP. The third-party model stays outside Git. The extractor checks its hash because entity IDs and transforms depend on the exact export.

```sh
python3 extract.py "/path/to/GEPRC MK4 10in.step"
python3 layout.py
python3 layout.py cots
```

Import each output separately at the original origin. +Y is forward and −Z is up. Check for hit lines and valid STEP round trips. The data-only Flight study returned 103 valid solids and COTS returned 83. No screened overlap exceeded 0.00001 cubic mm. Frame-to-frame and coax joint comparisons are excluded. CAD inputs are snapshots. Regenerate the gauge after placement changes.

## E55 size and extra capacitor

Print [the overlay](esc-overlay.svg) at 100% and check both scale bars. A populated 45 × 45 × 8 rectangular stress case fails against parts 46, 47 and 49. The overlapping regions lie at absolute X 16.66–20.46 and absolute Y 21.535–22.50 relative to stack center. At the trial elevation the clamp contact threshold for a full-width centered rectangle is about 43.07 mm fore-aft before tolerances. For a nominal 1 mm clearance goal, target at most 41.07 mm there. These results depend on local shape and height. A cutout or offset can change the outcome.

The red Ø18 × 28 cylinder runs along −Y from (28.5, −29, −21.5). This represents the [candidate capacitor](../../docs/propulsion.md) with extra space for tolerances and support. Nearest solid is the DJI O4 Pro reservation at 2.75 mm in both builds. The leads, solder joints and retention hardware still need their own geometry. The capacitor fits the model without proving the electrical path.

The Ø254 mm propeller plan-view check uses axes from the four motor bores. Minimum disk-to-disk gap is 23.93 mm. Projected gaps to modeled objects are 6.41 mm at the battery, 7.71 mm at the capacitor reserve and 12.35 mm at the GPS and 8.03 mm at its tray. These static results exclude wiring, straps, changes in battery position, flex and blade tracking.

After extraction, run the following in a fresh working copy. Values are across, fore-aft and height in mm. The first command exercises the nominal trial and the second is an expected collision with exit code 1.

```sh
python3 layout.py astra --esc 45.6 40 8
python3 layout.py cots --esc 45 45 8
```

The script adjusts the ideal spacer height to hold the FC at its previous elevation. Check real stack hardware separately. Failed checks leave any older STEP in place. For an asymmetric board, use its actual body and hole datum instead of relying on this centered screen.
