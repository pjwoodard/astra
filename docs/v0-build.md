# Astra V0 — 10-inch COTS quad

**Status:** draft procurement and architecture baseline, 2026-12-31. Not a released or flight-tested design.

## Objective

Build a recreational 10-inch FPV quad from off-the-shelf components, then replace each commercial subsystem with an Astra-designed equivalent. Keep the DJI digital camera, air unit and goggles throughout. Buy raw materials and standard electronic/mechanical parts rather than requiring fabrication of semiconductor dies, battery cells, bearings or magnets.

The V0 vehicle is a reference for testing, not an exercise in maximizing speed, range or payload. Keep the interfaces accessible and replace one subsystem at a time.

## Proposed configuration

- 10-inch quad, carbon frame, 6S LiPo.
- Four commercial motors and separately replaceable ESCs.
- Commercial STM32H7 flight controller, using a supported existing flight firmware (ArduPilot preferred; final target and configuration TBD).
- Separate GNSS/compass and ExpressLRS receiver, with DJI O4 Air Unit Pro for video and DJI Goggles 3 on the ground.
- Independent regulated video power; final power parts and harnesses must be selected against the actual ratings.
- The 10-inch build is separate from the earlier 5-inch starter quad described in the flight-computer README; it does not invalidate that design.

## Shopping list

Machine-readable source: [V0 COTS BOM](../bom/v0-cots.csv).

| Group | Candidate | Quantity | Estimated extended price | Basis |
| --- | --- | ---: | ---: | --- |
| aircraft | GEPRC GEP-Mark4-10 | 1 frame | $77.00 | estimate |
| aircraft | iFlight XING2 3110 900KV | 4 motor | $199.96 | listed |
| aircraft | APD 80F3[X]v2 | 4 ESC | $492.00 | listed |
| aircraft | Gemfan 1050-3 | 6 CW+CCW pair | $71.94 | listed |
| aircraft | iFlight BLITZ H7 Pro | 1 board | $95.99 | listed |
| aircraft | Holybro M10 GPS IST8310 | 1 module | $43.99 | listed |
| aircraft | RadioMaster RP3 V2 ELRS 2.4 GHz | 1 receiver | $22.99 | listed reference |
| aircraft | DJI O4 Air Unit Pro | 1 kit | $229.00 | launch MSRP |
| aircraft | TBD 6S-compatible PDB | 1 board | $20.00 | allowance |
| aircraft | TBD regulated 12 V BEC | 1 regulator | $20.00 | allowance |
| aircraft | TBD 6S 5000 mAh LiPo | 2 pack | $160.00 | allowance |
| aircraft | TBD self-powered finder | 1 buzzer | $15.00 | allowance |
| aircraft | TBD if applicable | 1 module | $80.00 | conditional allowance |
| aircraft | Connectors, harnesses, capacitors | 1 lot | $35.00 | allowance |
| aircraft | Mounts, fasteners, straps | 1 lot | $25.00 | allowance |
| ground | DJI Goggles 3 | 1 headset | $499.00 | reference MSRP |
| ground | RadioMaster Boxer ELRS 2.4 GHz | 1 radio | $140.00 | estimate |
| ground | TBD Boxer-compatible battery | 1 pack | $30.00 | allowance |
| ground | HOTA D6 Pro | 1 charger | $89.99 | listed |
| ground | LiPo-safe charging and storage accessories | 1 lot | $30.00 | allowance |

| Budget | USD |
| --- | ---: |
| Aircraft (includes two batteries and conditional Remote ID allowance) | $1587.87 |
| Ground equipment | $788.99 |
| Total | $2376.86 |

USD planning values, excluding tax, shipping and bench tooling already owned. Listed prices are page observations, not live checkout quotes or guaranteed stock. Lines marked allowance have no approved SKU. Links are references, not an assurance of compatibility. Do not order the whole list until the open checks in [verification](verification.md) are resolved.

## Changes from the first proposed list

- [Matek's notification](https://www.mateksys.com/?page_id=12719) marks the H743-SLIM V3 discontinued; iFlight BLITZ H7 Pro is an STM32H743 candidate instead. Confirm firmware target and independent ESC output access.
- [Matek M10Q-5883](https://www.mateksys.com/?portfolio=m10q-5883) is also EOL. Holybro M10 GPS with IST8310 is the candidate substitute; its connector differs.
- [APD 80F3[X]v2](https://powerdrives.net/80f3) is specified instead of the older APD 80F3, because the manufacturer documents bidirectional DShot for V2. The [seller reference](https://nwblue.com/) lists a higher unit price than the initial planning allowance.
- Gemfan props are listed in opposite-direction pairs, not individual props; budget covers three four-prop sets.
- Include radio battery and charging accessories in ground equipment.

## Permanent FPV chain

[DJI O4 Air Unit Pro](https://www.dji.com/o4-air-unit) and [DJI Goggles 3](https://www.dji.com/goggles-3) are the selected pair. DJI documents their compatibility and the Pro's camera and transmission module in the kit. The O4 Pro is the flagship standalone option found in the manufacturer documentation at this revision; recheck new releases and availability before ordering.

Video is independent of RC. The commercial controller can supply supported OSD data; custom flight-board OSD support needs a separate review. DJI is exempt from the custom-build requirement on both aircraft and ground side.

## Fit with existing Astra projects

| Existing project | V0 relationship / open item |
| --- | --- |
| [astra_flight](../hardware/astra_flight/README.md) | Rev 2 draft schematic; existing starter interface was documented for a stock 4-in-1 ESC and ExpressLRS. A 10-inch build using independent ESCs needs a separately reviewed adapter/interface decision. Its PCB is still Rev 1. |
| [astra_esc](../hardware/astra_esc/README.md) | Custom single-channel 3S–6S FOC ESC; documented CAN-FD interface differs from the flight computer's current data-only Ethernet ESC ports. Resolve architecture before integration. Design current targets are not test results. |
| [software/astra_esc](../software/astra_esc/README.md) | Existing FOC bench firmware targets development hardware, not a qualified Astra flight ESC. |
| [astra_lora](../hardware/astra_lora/README.md) / [astra_lora_rf](../hardware/astra_lora_rf/README.md) | Current experimental radio boards; leave commercial RC in service until an independently reviewed replacement is demonstrated. |
| [astra_radio](../hardware/astra_radio/README.md) | Archived design direction; not a purchase or build requirement. |
| [astra_air](../hardware/astra_air/DESIGN_LOG.md) | Separate fixed-wing air-data research, not required for V0. |
| [software/astra](../software/astra) | Existing Rust firmware; eventual custom flight software, not the V0 flight firmware. |

No PCB or software modification is implied by this document. See [roadmap](roadmap.md) and [verification](verification.md).
