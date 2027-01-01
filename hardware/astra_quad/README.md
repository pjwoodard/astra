# Astra quad flight computer, Option B

This is a generated KiCad 10 schematic study. [Rev 2](../astra_flight/README.md) stays the source of truth. Run from the repository root with Python 3.10+ and a new output path outside the checkout.

```sh
python3 hardware/astra_quad/generate.py ~/astra-quad-study
python3 hardware/astra_quad/verify.py
```

Open the printed astra.kicad_sch path. The output is a snapshot. Changes there do not propagate back. The generator deliberately excludes the obsolete Rev 1 layout. It depends on the Rev 2 hierarchy, sheet coordinates and KiCad serialization. Recheck the diff and run verification after any source change.

## Scope

- Remove the LAN8720A camera circuit including J42 and the camera resistor packs (31 footprints). DJI remains external. A dedicated DJI overlay interface is still open.
- Remove J7, R56 and the air-data line and source blocks (23 footprints). Mark the 15 released MCU and switch pins no-connect for this study. Confirm unused PHY and RMII pin requirements and switch configuration against the full datasheet before layout.
- Keep all four Ethernet ESC ports, the processor link, DShot, CRSF and the J6 radio path with its 28 V boost and protected PoDL source. The existing ESC CAN-FD interface still needs reconciliation.
- No routing or physical fit claim. The previous rough area model gives 3529 - 320 - 219 = 2990 mm². That consumes 93% of both faces of a 40 mm square or 74% of a 45 mm square before mechanical exclusions. These are assumed placement envelopes, not measured courtyards.

## Verification at 8b72283

KiCad 10.0.8 exported 331 components before and 277 after, including mounting holes and DNP parts. Retained values, footprints and multi-pin connectivity matched after filtering removed references. No ERC errors. Local full ERC reported 277 footprint and 494 symbol library link warnings with unavailable libraries. Resolve library links before layout. The comparison does not check pin termination requirements, net names, hardware behavior or mechanical fit.

## PoDL decision pending

[The radio](../astra_lora/README.md) is the only remaining powered Ethernet endpoint. Keeping J6 preserves its single-pair connection. Removing PoDL would require another radio supply and a review of both cable interfaces. The boost also supports low pack voltages. Removing just the air-data branch does not remove that converter. Compare actual placed area, connector access and thermal clearance before deciding.
