# Mark4 10 packaging study

**Physical verification open.** The [V0 E55](../../docs/propulsion.md) has a documented mounting pattern. Its exact populated outline, solder and wire clearances remain unverified. Both assemblies use a generic central ESC volume.

![Full-scale gauge](fit.svg)

Print at actual size on A5 landscape and verify the 50 mm line. The [STEP gauge](astra-fit.step) contains the drilled 52 × 52 × 1.6 board, 17 component envelopes and eight orange plug reservations. J2 now sits opposite J1. The closest post gaps are 3.475 at J2, 2.225 at J1 and 0.975 at J30. Check real plugs, simultaneous USB and power access, debug access and cable bend radii.

## Trial dimensions in mm

- The reviewed STEP has Ø3.8 holes on a 30 square. The PCB has Ø3.2 grounded holes on a 30.5 square. Remove the 20 square center hardware for the trial. An M3 shaft centered on the PCB leaves 0.046 radial margin in the frame. Test for binding, insulation and isolation before accepting.
- Replace four 25 end posts with 30 and four 18 center posts with 23. Verify thread engagement and the revised camera support. Preserve the 7 step above the arms.
- Target a 45.6 across × 40 fore-aft × 8 high ESC space with 30.5 square mounts. This leaves 1.535 to the clamps. The 44 deep rectangular trial intersected carbon. Recheck any different geometry.
- Astra stack from lower plate inner face uses 2 base gap, 8 ESC, 2 component gap, 4 underside, 1.6 PCB and 10.5 top components. Total 28.1 leaves 1.9 to the upper plate plane. Check compressed hardware and coax separately. Borg H7 uses a 38.5 square × 11.6 assumed reservation with 1 lower gap.
- Replace the 18.9 opening side plates for the 20 wide DJI camera. Model uses 10 degrees and collar reservations. A real bracket and structural review are pending. Rear O4 Pro sits between the RP3 and regulator, with an overhead coax path. Check camera view, cooling, antenna exits and SD access.
- Check battery straps, balance, wiring, GPS mast and propeller sweep against actual hardware. The pack reservation is 155 × 52 × 52. Retention, tolerances, thermal behavior and most fasteners are outside this screen.

## Reproduce locally

Use a clean copy of this folder, Python with CadQuery 2.7.0 and NumPy, and the original user-supplied GEPRC MK4 10in STEP. The third-party model stays outside Git. The extractor checks its hash because entity IDs and transforms depend on the exact export.

```sh
python3 extract.py "/path/to/GEPRC MK4 10in.step"
python3 layout.py
python3 layout.py cots
```

Import each output separately at the original origin. +Y is forward and −Z is up. Check for hit lines and valid STEP round trips. The single-link study returned 97 valid solids and COTS returned 72. No screened overlap exceeded 0.00001 cubic mm. Frame-to-frame and coax joint comparisons are excluded. CAD inputs are snapshots. Regenerate the gauge after placement changes.
