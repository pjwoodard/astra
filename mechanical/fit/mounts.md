# Mark4 10 camera and navigation mounts • Prototype 1

For the 30 mm end posts and 23 mm center posts in the revised model. All dimensions in mm. Both vehicles share these parts. Remove propellers and disconnect the pack during fit checks. These parts are for bench fitting. Frame strength after removing the stock cheeks, retention, vibration and clearance under load remain unverified.

## Print first

Print one each of fit-front and fit-rear at 100% in the material intended for each mount. The front gauge has Ø6.3 bores on 31.4 centers. The rear has Ø6.3 on 19 centers. Try each on both corresponding Ø6 posts at once. Reject binding, rocking or forced alignment. If needed change POST_BORE in mounts.py and regenerate. Keep the bolt pitch fixed. Neither gauge is installed on the vehicle.

Confirm the actual clear gap between plates is 30.0 at each sleeve. The sleeves are 29.6 long to clear the plates. Use fitted shims as needed to remove axial movement without bowing plates or loading the prints in place of the structural posts. Check for any rotation under hand load.

## Parts and assembly

| Quantity | Item | Fit details |
| --- | --- | --- |
| 1 | O4-yoke | Firm TPU 95A trial, 2.4 cheeks, print crossbar down |
| 4 | M2 × 4 button screws | Under-head length 4, head Ø4 or smaller, check depth before tightening |
| 1 each | M10-base and M10-tray | Rigid PETG fit prints or tough nylon, broad flat face down as exported |
| 2 | Nonmagnetic M3 female–female columns | 60 long, Ø6 model, check both tapped depths |
| 2 | Rigid M3 spacers | 4 long, Ø8 outside, through bore clears M3 |
| 2 each | M3 × 16 lower and M3 × 10 upper button screws | Prefer nonmagnetic hardware. Check 5 and 6 nominal thread engagement, respectively |
| 1 | Nonmetallic retaining strap | 8 wide, thin enough for the 2.8 × 10 slots. Keep closure away from the antenna |

Start with 0.2 layers and four perimeters on a 0.4 nozzle. Keep bores clear of supports. Inspect horizontal M2 holes and remove print artifacts before assembly. Do not use lightweight foaming PLA for load-bearing trials.

### Camera

1. Remove the stock 18.9-gap cheek plates. The yoke uses the two forward posts. Ensure that a separate structure provides any required plate bracing. Do not rely on TPU for frame stiffness.
2. Face the lens forward, with the yoke crossbar low and behind the camera. Slide the front posts through the sleeves. Assemble before closing the top plate. The ears project forward of the posts for driver access.
3. Align all four screws by hand. The [DJI O4 Pro manual, page 6](https://dl.djicdn.com/downloads/DJI_O4_Air_Unit_Series/UM/DJI_O4_Air_Unit_Series_User_Manual_v1.0_en.pdf) shows M2 threads, 16 vertical pitch, a hole line 16 from the rear face and **2 maximum insertion**. Check projection through each printed ear under compression. Target about 1.5–1.6 into the housing. Stop if the housing binds, if the threads bottom, or if the required engagement is unavailable.
4. Check the image at the widest intended view for parts of the frame. Confirm no lens contact, a clear rear cable exit and stable image under vibration. TILT sets the fixed angle. Rerun the assembly check after changing it.

### GPS

1. Fit the base around the two rear posts before closing the frame. The wide pad projects aft near the upper plate. Fit the two M3 × 16 screws from below through the 7 thick pad and 4 spacers into the columns. The columns are 16 apart. No extra holes in the carbon are required.
2. Attach the tray to the columns from above with M3 × 10 screws, open side up, round end over the battery. Secure the [Holybro M10 V1](https://holybro.com/products/m10-gps) Ø50 × 14.4 housing in the Ø50.8 seat with the orientation mark forward. Confirm actual housing, cable exit and connector access. The V2 housing is outside the design basis.
3. Run the strap through both side slots and around the tray and puck. Verify retention without crushing the case. Ensure the strap and connector do not obscure the antenna or controls. Check compass interference, mast bending, screw retention and space to slide the actual pack forward. A 7.2 nominal gap under the tray excludes the strap, battery leads and pack swelling.

## Rebuild and checks

Run `python3 mounts.py` with CadQuery 2.7.0. This generates STEP parts in assembly coordinates and millimetre STL prints in the print folder. Run `python3 verify_print.py` to check solid validity, closed mesh edges and volume. For frame checks, follow the mechanical README. Regenerate geometry and verify tool access if changing the dimensions.

The original 10° camera envelope moved 6.5 forward. Nominal clearance to the two main plates is 2.77 and 1.31. With 254 diameter propeller disks, minimum projected gaps are 14.09 at the yoke, 8.86 at the GPS base and 8.03 at the tray. The assembly omits the strap, shims, detailed harnesses and real thread geometry. The coax reservation is an earlier routing allowance. Check actual bends and connector approach independently.
