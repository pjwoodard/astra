# 10-inch quad propulsion decision

**Selected for V0 engineering evaluation, 2027-01-01.** Use one [iFlight BLITZ E55 4-IN-1 2–6S 55A](https://shop.iflight.com/BLITZ-E55-4-IN-1-2-6S-ESC-Pro1694), standard 30.5 mm version. Exclude Mini, E55S and single-channel variants. Hold procurement until the gates below pass.

| Stage | Motor controller | Link |
| --- | --- | --- |
| V0 | E55 with Borg H7 candidate | Four DShot outputs |
| Flight computer transition | Keep E55 while introducing Astra Flight | Four DShot outputs on J40 after harness review |
| Custom drive | One Astra 4-in-1 with local motor control and integrated power distribution | One data-only 100BASE-T1 pair on J2 |

In each stage, the pack feeds the ESC directly. Route three phase leads per arm. Omit a separate PDB. Retain the separate regulated video power budget and the DJI O4 Pro and Goggles 3 across builds. Astra Flight takes its own low-current battery branch on J1. C5 remains the input bulk capacitor. The custom radio needs an independent protected power branch. The E55 needs its own **additional input capacitor** for 7–10 inch builds per iFlight. Include it in the harness and clearance checks.

## Selection evidence

The manufacturer rates the E55 at 55 A continuous and 65 A burst and lists 2–6S, DShot, a current sensor, Ø4 mounting holes and no BEC. Its [Helion Pro 6S](https://shop.iflight.com/Helion-Pro-O4-6S-HD-Pro2313) uses this ESC on a 414 mm quad with Helion 3110 900KV motors and Gemfan 1050 props. This gives a useful comparison for Astra. Motor variants, blade count, mass and cooling can change current substantially.

The [XING2 3110](https://shop.iflight.com/XING2-3110-FPV-Cinelifter-Motor-Unibell-Pro1683) page lists 65.54 A peak for the 900KV option alongside 33.6 V. That peak exceeds the ESC burst rating. It does not establish current on 6S with the 1050-3. No current margin is assumed. The [Hobbywing RTF 65A Lite AT](https://www.hobbywing.com/en/products/xrotor-65a-4in1-6s-lite-at-rtf) has higher ratings but a listed 130–300 mm application range. The frame model spans about 401 mm diagonally between motor axes.

## Before purchase and integration

1. Obtain exact 6S motor and propeller data, including peak duration. Require margin to both ESC ratings with all channels loaded. Reopen selection if data or margin is missing. Account for battery, wiring and connector limits. Validate temperatures and input transients on a guarded fixture before flight.
2. Obtain a dimensioned E55 drawing including solder pads, connector positions, input capacitor and isolators. Replace the [CAD reservation](../mechanical/fit/README.md) and check physical assembly. Verify the required capacitor specification and layout with iFlight.
3. Confirm FC firmware support, motor order, signal grounds, supply pins, current calibration and telemetry availability. Verify continuity with power removed. Matching plug housings do not establish pin compatibility. Never reuse the 5-inch starter pin swap without checking. Verify video and controller supplies independently.

## Custom interface

U10 port 1 carries all four motor commands and telemetry through J2. Pin 1 is P and pin 2 is N. ESC1 identifies the shared endpoint. The commercial ESC has no Ethernet requirement. Keep processor RMII and use [data-only 100BASE-T1](ethernet.md) on port 5 with separate radio power. Check unused ports 2, 3, 4 and 6 against the LAN9374 datasheet before layout. A smaller switch remains an option.

The CAN-FD single-channel project remains a bench reference. A four-channel ESC board, PHY and firmware are future work. Define channel IDs, command freshness, timeouts and disarmed restart behavior. Only one command source may be active. Test whole-link loss and individual channel faults before any flight use.

## E55 fit review • 2027-01-01

**Keep the E55 as the evaluation candidate. Procurement remains open.** The [mechanical study](../mechanical/fit/README.md) and [full-scale overlay](../mechanical/fit/esc-overlay.svg) identify what to measure before ordering.

| Check | Evidence | Remaining decision |
| --- | --- | --- |
| Mount and outline | iFlight lists Ø4 holes on a 30.5 square. No revision-specific populated outline was verified. | Obtain a drawing with mounting datum and heights on both sides. Check connector exits, grommets and solder at the four outer clamp regions. |
| Additional input capacitor | iFlight calls for an extra capacitor on 7–10 inch builds. No exact value was located in the E55 listing. | Confirm capacitance, rating, ripple and impedance, permissible lead length, polarity, insulation and retention. |
| Prop and motor | [Gemfan 1050](https://www.gemfanhobby.com/1050-cinelifter-glass-fiber-nylon-3-blade.html) is a 10 × 5 three-blade with a 5 mm bore. iFlight lists a 5 mm shaft and 19 mm square motor mount. | Match actual hub thickness, usable thread, mounting screw depth and motor revision. |
| Current and heat | No verified current trace for this exact XING2 motor, Gemfan prop and 6S pack. The 33.6 V peak cannot establish 6S current. | Obtain the data below. A comparable production quad does not establish margin for this build. |

### Mechanical capacitor candidate

[Panasonic EEUFR1H102](https://na.industrial.panasonic.com/products/capacitors/aluminum-electrolytic-capacitors/aluminum-electrolytic-capacitors-radial-lead-type/series/83367/model/83735) gives a useful packaging reference at 1000 µF, 50 V and nominal Ø16 × 25 mm. The published 3.32 A ripple rating and 16 mΩ maximum impedance are at 100 kHz. These are component specifications, not measured ESC ripple. Do not substitute this part for C5 or C13. Reject the proposed location if wiring inductance, heat, mounting or manufacturer limits require a different location.

### Evidence request for iFlight

Please confirm the standard BLITZ E55 4-in-1 2–6S 55A board revision, populated STEP or dimensioned drawing, 8-pin harness pinout and orientation, and recommended additional capacitor and placement for a 6S 10-inch quad. Can you provide measured input current, voltage under load and temperature versus time for XING2 3110 900KV with the Gemfan 1050 three-blade on 6S, including the full-charge case? Please identify the current measurement location, continuous rating conditions, permitted burst duration and all-channel derating.

Record continuous margin as 55 A minus the supported per-channel continuous load and burst margin as 65 A minus the peak over the permitted interval. Use comparable measurement definitions and apply any lower thermal limits first. Leave both margins unknown until supported by data. Do not divide a pack-current peak by four to claim individual channel margin.
