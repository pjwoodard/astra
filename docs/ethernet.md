# Astra Ethernet and radio power

## Flight hardware

J2 and J6 carry data only. Use one 100 Ω twisted pair per port, pin 1 P and pin 2 N. A separate powered switch could serve multiple loads on a larger aircraft. Keep the [Rev 3 radio](../hardware/astra_lora/README.md) disconnected from Flight. Its TP5 bench supply can energize the pair.

| LAN9374 port | Flight connector | Role | Power source |
| --- | --- | --- | --- |
| 1 | J2 | One 100BASE-T1 link to the custom 4-in-1 | ESC battery input |
| 5 | J6 | One 100BASE-T1 link to the custom radio | Separate protected input proposed below |
| 2, 3, 4, 6 | None | Possible fixed-wing expansion | No power on Flight pairs |

Keep the existing processor RMII connection and the commercial DShot transition. Retain the LAN9374 for now. Unused PHYs are not accessible expansion ports until routed and qualified. No mezzanine connector has been selected. V0 uses commercial RC and is unaffected.

## What changed on Flight

The J6 network follows J2. T5_P/N use FL301, C301/C302 and D301. R301 and R302 share C303 (4.7 nF, 100 V) and R303 (100 kΩ bleed). Select the new capacitor and resistor part numbers before procurement. Keep the legacy PoDL blocks for other designs.

Removing the boost, source switch and injection network removed 44 parts including the former enable pulldown. One new bleed resistor brings the unrouted placement from 250 to 207 footprints. U20 pins PD15, PB2, PA3 and PE15 are unassigned. Flight no longer controls or monitors radio power. C6–C8 were local to the removed boost on VBAT_F. C3–C5 and the 5 V buck input capacitors C22/C23 remain. Recheck filter damping and startup with the actual harness. C5 still needs 10.5 mm of height.

## Proposed radio input

Design for **9–32 V continuous at the radio connector**. This covers Flight's 9–25.2 V range and nominal 12, 24 and 28 V buses. Allow for sag and cable loss at the low end. Specify transient survival separately. This is a design target for a future radio revision.

- Take a fused VBAT and return branch at the battery or ESC input. Use a keyed connector that cannot mate with J6. Keep motor return current out of this branch. Add reverse protection, coordinated surge clamping, inrush limiting and a damped input filter on the radio.
- Replace the PoDL extraction circuit with a data-only network suitable for the radio PHY. Remove the line power path to TP5. Review ground offsets, ADC sensing and power sequencing.
- Start with the existing [LMR16010](https://www.ti.com/product/LMR16010) buck to 5 V and TLV1117LV33 to 3.3 V. Retain USB operation with reverse blocking between sources. Verify dropout, temperature and RF noise under simultaneous transmit. Check the 22 µH inductor's 0.9 A saturation limit against peak current at both voltage extremes and during startup.
- Review the 50 V input capacitors, catch diode and sensing dividers against the clamped waveform. A 169 kΩ / 18 kΩ divider produces 3.08 V at 32 V and 3.47 V at 36 V before tolerances. Provide ADC headroom and protection even with the MCU off.
- Rev 3 estimates 2 W input with both radios transmitting. At constant input power that means 0.22 A at 9 V or 0.08 A at 25.2 V. Measure actual efficiency, inrush and bursts before sizing protection. A dedicated regulated 12 V branch is a fallback if ESC noise degrades receiver sensitivity.

## Before connecting the two boards

Review each PHY's termination, coupling, ESD, layout and 100 Ω routing. Measure both cable ends separately with each supply combination to exclude DC injection and backfeed. Test hot plug, radio brownout, independent resets and Ethernet recovery. Verify that a shorted radio branch cannot reset Flight. Bench-test receiver sensitivity and packet errors with motors running safely under representative load.
