# astra_lora, revision 3

**Next revision:** [Data-only 100BASE-T1 with separate radio power](../../docs/ethernet.md). The checked-in circuit and the details below still describe the 28 V PoDL prototype. Do not interconnect different power variants without reviewing both ends.

A two-band radio for control, telemetry and low-rate video. It is the first radio in the Astra set and a board to learn RF on.

- **902 to 928 MHz** at up to 22 dBm (160 mW), for range.
- **2.4 GHz** at up to 12 dBm (16 mW).
- Each band can run slow, long-range **LoRa** or fast **FLRC**, up to 2.6 Mb/s. Firmware picks per packet.

One cable to the flight computer carries 100BASE-T1 data and 28 V. The same radio is the ground station: plug it into a laptop by USB-C. **Build two.**

**Status: draft schematic. KiCad's electrical checks pass. Nobody else has reviewed it, nothing has been built or measured, and neither board is routed.** Both `.kicad_pcb` files are starting points: the outline and every part in a rough place. The locked parts must stay put, because the two boards or the quad's tray depend on them. On this board those are the four screw holes, `J10`, `J2` and `J20`.

## Two stacked boards

Sized to fit a 5 inch quad, with the Doodle Labs Nano as the target: 46.9 x 35 x 20.7 mm and 41 g.

| Board | KiCad project | What is on it |
|---|---|---|
| Radio board | [`../astra_lora_rf/astra_lora_rf.kicad_pro`](../astra_lora_rf) | Both radios, filters, antenna jacks. All parts on top, only the connector `J11` underneath |
| Main board | `astra_lora.kicad_pro` | Processor, Ethernet, USB, 5 V and 3.3 V. Parts on both sides |

Each is 44 x 32 mm. `J10` and `J11` join them, 4 mm apart, with matching pin numbers.

| | Target | This design |
|---|---|---|
| Overall | 46.9 x 35 x 20.7 mm in its case | 44 x 32 x 14 mm bare, plus the tray |
| Weight | 41 g with its case | Under 30 g without a case (estimated) |

The height and weight are estimates. Every part was checked to fit with 0.3 mm around it, leaving over half of the main board's top and a third of its bottom free for tracks.

**Why not one board?** Everything also fits on one 46.9 x 35 mm board with parts on both sides. But ground vias packed along every antenna path would come out among the parts on the back, so Semtech's layout could not be copied cleanly. Two boards also let you change one without the other.

**Mounting on the 5 inch quad:** no case. The boards sit on a small printed tray in the tail bay, antenna jacks toward the tail, so the frame keeps its stock posts. Four M2 holes hold the main board. `H1`, `H2` and the connector hold the radio board. Its other long edge has no room for screws beside the shields, so the tray must support it.

- **USB:** `J20` is on the short edge, next to `J2`. A plug fits there with the radio mounted. Take the props off first.
- **Height underneath:** the tray floor runs under the middle 26 mm of the main board. The tallest part there is `C305`, up to 2.7 mm.
- **Debug pads:** the tray covers `J101`. Take the radio off the quad to use a debugger.
- **Protection:** coat the bare boards against dirt and water, and mask the connectors first. Clamp the antenna cables.

Open each project in KiCad 10. The processor, Ethernet and PoDL circuits are [shared blocks](../blocks/README.md). [astra_radio](../astra_radio/README.md) is an older, separate design that has been set aside.

## Two radios, fit one first

An LR2021 can only send or receive at any moment. Two of them on different bands can do both at once.

| | Radio A | Radio B |
|---|---|---|
| Fitted | From the start | Later. Marked do-not-fit in the schematic |
| Bands | 902 to 928 MHz and 2.4 GHz | The same |
| Job with one radio fitted | Everything, by taking turns | |
| Job with both fitted | Video down on 900 MHz | Control up and telemetry down on 2.4 GHz |
| Antennas | `J4` (900), `J5` (2.4) | `J404` (900), `J405` (2.4) |

The two are identical and use the same sheets, `lr2021_core`, `rf_2g4` and `rf_900`. Radio B's part numbers are radio A's plus 400, so `C43` becomes `C443`. Radio B is 59 fitted parts, with no new lines on the parts list. Both radios are on the radio board.

**Why both bands on both radios:** either one can take over either job if the other fails. Both can also listen on the same band through separate antennas, and firmware can keep the better copy of each packet. The empty pads cost almost nothing, and adding them later would take a new board. If you only want the send-and-receive split, leave radio B's 900 MHz parts off.

**Never send on one radio while the other listens on the same band.** The transmitter would drown out the receiver, and the filters cannot help within a band.

**Shared:** the 3.3 V supply, the processor and the parts list.

**Separate on purpose:** SPI port, reset, supply filter and 32 MHz clock. One radio can hang or reset without stopping the other. A short on the 3.3 V supply would still stop both. The clock is powered by its own radio chip, so sharing it would tie control to the video radio, and splitting one clock could leave each chip with too weak a signal. A second one costs $0.51.

**Filters:** `FL21`, `FL31`, `FL421` and `FL431` keep each radio's transmitter out of the other's receiver when they use different bands, by about 40 dB (datasheets). They cost 0.3 dB at 900 MHz and 1.0 dB at 2.4 GHz. Keep the antennas apart as well. How well both radios work together has to be measured.

**Surge diodes:** `D21`, `D31`, `D421` and `D431` guard the antenna jacks against static. Semtech fits the same `RClamp2271ZC` on its board. It adds at most 0.2 pF. The board works without them.

## Parts

| Job | Part | Why |
|---|---|---|
| Radio | Semtech `LR2021` | Semtech's newest LoRa chip. The SX1262 in revision 1 has no FLRC and no 2.4 GHz |
| Clock | Epson `TG2016SMN` TCXO, 32 MHz | Semtech recommends a TCXO for long or continuous transmission |
| Processor | `STM32F407VET6` | Replaces the scarce STM32H563. Two free SPI ports and Ethernet |
| Ethernet | NXP `TJA1101BHN/0Z` | Replaces the scarce DP83TC814 |
| 5 V converter | `LMR16010PDDAR` | Replaces the scarce LMR36510 |
| Antenna jacks | Molex `73415-1471` MMCX, upright | Tougher than U.FL: a snap lock, 500 connections (Amphenol's MMCX series sheet) and five legs soldered through the board. Fit right-angle MMCX plugs to the antennas, or use MMCX to SMA panel cables with the SMA end bolted to the frame or case. Clamp the cables all the same |
| Board connector | Hirose `DF40`, 40 pins, 4 mm | 16 signals, 6 pins of 3.3 V, 18 of ground |

[astra_lora_bom.csv](astra_lora_bom.csv) and [astra_lora_rf_bom.csv](../astra_lora_rf/astra_lora_rf_bom.csv) list every part with stock, price, seller and date. The second has a column for the extra parts radio B needs.

**The flight computer needs no change for the new Ethernet chip.** 100BASE-T1 is a standard, so the TJA1101B should link with the flight computer's `LAN9374`. Prove it on the bench early.

### Second sources

| Part | Backup |
|---|---|
| `STM32F407VET6` | `STM32F407VGT6`: same pins, more flash. JLCPCB also stocks GigaDevice's `GD32F407VET6` (8,432). It is sold as pin-compatible, but we have not checked it and the firmware may differ |
| `TJA1101BHN/0Z` | `TJA1101AHN/0Z`, the older version. Check NXP's migration notes first |
| `LMR16010PDDAR` | `LMR16010PDDA`, the same chip in a tube |
| `LR2021IMLTRT` | None. Semtech is the only maker, so buy spares |
| `3TJ480000FWLBC` (`Y101`) | `ECS-80-8-33-JGN-TR3`: same size, pins and 8 pF load. JLCPCB does not stock it |
| `LQP03TN24NH02D` (`L26`) | `LQP03HQ24NH02D`, Semtech's own part, with a little less receive loss. JLCPCB does not stock it |
| `LPD5030-223MRC` (`L301`) | `LPD5030-223MRB`. JLCPCB stocks neither, so use its Global Sourcing or solder it by hand |

## The RF values are Semtech's

The matching parts and values come from Semtech's LR2021 module `e788v01a` ([LR2021 page](https://www.semtech.com/products/wireless-rf/lora-plus/lr2021), 868/915 MHz and 2.4 GHz reference design). They only hold if the layout is copied too. We added the filters after them.

[rf_match.py](../astra_lora_rf/rf_match.py) calculates what each part does, to learn from. Change a value and run it again.

## Speed, video and range

Distances are calculated for free space with 0 dBi antennas, 15 dB in reserve and the filter losses. Trees, the ground and the airframe cut them a lot. Sensitivities are from the LR2021 datasheet, rev 2.1. FLRC is measured there with 10 byte packets at 900 MHz, so expect a little less with long ones.

| Mode | Data rate | Sensitivity | Distance |
|---|---|---|---|
| 915 MHz LoRa, SF7, 500 kHz | 22 kb/s | -122 dBm | 69 km |
| 915 MHz FLRC 0.65 Mb/s | 488 kb/s | -107 dBm | 12 km |
| 915 MHz FLRC 1.3 Mb/s | 975 kb/s | -104.5 dBm | 9 km |
| 915 MHz FLRC 2.6 Mb/s | 1950 kb/s | -100.5 dBm | 6 km |
| 2.4 GHz LoRa, SF7, 800 kHz | 36 kb/s | -116.5 dBm | 3.7 km |
| 2.4 GHz FLRC 1.3 Mb/s | 975 kb/s | -101.5 dBm | 0.7 km |

FLRC rates include 3/4 error correction. LoRa rates use 4/5.

**720p H.265 at about 0.5 Mb/s fits in FLRC 1.3 Mb/s.** With 255 byte packets, a channel change every packet, a quarter extra for repair data and 10% of the time for the return link, about 0.6 Mb/s is left for video (calculated). FLRC 2.6 Mb/s roughly doubles that for 4 dB less range. The board does not encode video. A camera or encoder sends it compressed over Ethernet.

**The processor keeps up (calculated).** Each radio has its own 15 Mb/s SPI port, and the fastest FLRC mode carries 1.95 Mb/s, so the port is busy about 13% of the time. The chip's buffer holds 256 bytes, about 1 ms at that speed, so firmware must refill or empty it in time. `DIO7` can signal that. Changing channel takes about 0.1 ms.

## Metal shield

Semtech calls a metal shield over the radio mandatory for FCC certification (AN1200.66, rev 1.3). Each radio has solder pads for a stock Wurth frame, `36103205S`, 20 x 20 mm. The cover is `36003200`. Both start unfitted, so the first boards stay open for probing. Semtech's own shield is custom and smaller, about 21 x 14.5 mm. Ours is 1 mm shorter along the antenna path, so the filters sit just outside it.

With a shield, Semtech expects up to 1.5 dB less sensitivity in 900 MHz FLRC at 1.3 Mb/s and faster, and no loss at 2.4 GHz.

## US rules for each mode

This is a reading of [15.247](https://www.law.cornell.edu/cfr/text/47/15.247), not legal advice. Measure before relying on it.

| Mode | Rule it uses | Notes |
|---|---|---|
| FLRC 1.3 Mb/s and faster | Digital modulation: at least 500 kHz wide, 1 W, no more than 8 dBm in any 3 kHz | Hopping is allowed but not required. The 500 kHz per channel hopping limit does not apply on this route |
| FLRC 0.65 Mb/s | The same | Close to the 500 kHz minimum. Measure the width |
| FLRC 0.52 Mb/s and slower | Hopping, if each channel is at most 500 kHz wide at 900 MHz | 25 channels or more for up to 0.25 W |
| LoRa 500 kHz | Digital modulation | Close to the minimum. Measure it |
| LoRa 800 kHz at 2.4 GHz | Digital modulation | Wide enough |

The 900 MHz band is 26 MHz wide. That gives about 12 channels at FLRC 1.3 Mb/s with 2 MHz spacing, or 6 at 2.6 Mb/s. Hopping over 12 wide channels helps against fading and interference, but it is not a high-count hopping radio.

## Hopping plan for the firmware

- **Control and telemetry on 900 MHz:** 40 channels, 600 kHz apart, 903.3 to 926.7 MHz, LoRa 500 kHz. Change channel every packet, in an order both ends know.
- **Video on 900 MHz:** 12 channels, 2 MHz apart, 904 to 926 MHz, FLRC 1.3 Mb/s, with repair packets.
- **Control on 2.4 GHz:** LoRa 800 kHz, channels 2 MHz apart, skipping any that Wi-Fi is using.
- With only radio A fitted, send control first in every time slot, then video. If FLRC packets stop arriving, both ends go back to LoRa.

## Firmware notes

- Set VTCXO to 3.0 V and start the TCXO before anything else (`SetTcxoMode`, tune 6).
- Use the power tables in datasheet rev 2.2: 7-19 for 915 MHz and 7-21 for 2.4 GHz. Semtech changed these values in July 2026, so do not copy older ones. Other amplifier settings can damage the chip.
- Run the processor at 120 MHz. That gives 48 MHz for USB and 15 MHz for both SPI ports. The LR2021 allows 16 MHz.
- Turn off USB VBUS sensing on PA9. USB presence is on PA3.
- The Ethernet chip starts in managed mode, address 0. Firmware starts the link over MDIO.
- At start-up, read the chip version on each SPI port. No answer from radio B means it is not fitted.

| Function | Radio A | Radio B |
|---|---|---|
| SPI | SPI3: PC10 clock, PC11 in, PC12 out | SPI2: PB10 clock, PB14 in, PB15 out |
| Chip select (firmware) | PC8 | PA4 |
| Busy | PD2 | PA15 |
| Reset | PC9 | PC13 |
| DIO8, packet timing | PB8 | PA6 |
| DIO7, buffer level | PB0 | PB1 |

USB is on PA11 and PA12, the sense lines on PA3 (USB), PC3 (5 V), PC0 (input) and PC2 (PoDL), and the radio LED on PB9. Free pins: PA0, PA8, PA9, PA10, PC14 and PC15.

## Power

About 1.9 W with one radio transmitting and 2.0 W with both, or 0.07 A from the 28 V link (estimated). On the quad, power comes from the flight computer through `J2`. On the ground, USB runs everything. For a bench supply, solder wires to `TP5` (28 V) and `TP2` (ground), limited to 0.4 A.

The 5 V converter has a flat 1.8 mm inductor to save height. It saturates at 0.9 A and sees peaks of about 0.55 A (calculated).

## Flying before the flight computer is ready

`TP103` (serial out), `TP104` (serial in), `TP7` (5 V in) and `TP2` (ground) can be wired to a stock flight controller. The radio would then act as a control receiver, once its firmware speaks the CRSF protocol. Video would still need the Ethernet cable.

## Layout

Lay out the radio board first. JLCPCB makes and assembles both boards.

| | Radio board | Main board |
|---|---|---|
| [JLCPCB stackup](https://jlcpcb.com/impedance) | `JLC04101H-1080B`, 1.0 mm | `JLC041611-7628`, 1.6 mm |
| Gap from layer 1 to 2 | 0.160 mm (Semtech has 0.15 mm) | 0.203 mm |
| 50 ohm line, 0.2 mm to ground | 0.25 mm wide | none |
| 90 ohm USB pair, 0.2 mm apart | none | 0.265 mm wide |
| 100 ohm cable pair, 0.2 mm apart | none | 0.215 mm wide |

The stackups are published. The widths are calculated, so check them in JLCPCB's impedance calculator before routing. Order Standard assembly, which needs panels of at least 70 x 70 mm.

**Radio board: four layers, 1.0 mm thick, the same as Semtech's.**

1. Copy the placement and layer spacing of Semtech's `e788v01a` module for each band. Its Altium files and Gerbers are in the reference design download.
2. Keep layer 2 solid ground. The back holds only `J11`, so the ground vias can go where Semtech has them.
3. Give radio B the same layout as radio A, 22 mm to the left. Only its lines to the jacks differ, because `J405` has to clear `H1`. Keep tall parts out of the strip between the top edge and `J404` and `J5`, 3.5 mm toward the middle from each: their plugs turn that way on the quad.
4. 50 ohm lines from the filters to the jacks, all along one long edge. The width is in the table above. The jacks go through the board, so open the ground around each center leg on layers 2 to 4, and join each jack's four outer legs to every ground layer.
5. The matching parts and the resistors on the radio control lines are 0201 size (0.6 x 0.3 mm). Have the board shop fit them. The radio supply capacitors are 0402, the same as on Semtech's board, so its positions fit.

**Main board: four layers, 1.6 mm thick.**

1. Put the flat parts on top, facing the radio board, and nothing over 3.5 mm tall there. The antenna jacks' legs come through the radio board, so trim them to about 1 mm and keep parts under them below 1.5 mm. `J2` (4.05 mm) and `J20` go underneath.
2. Put the 5 V converter underneath too, with solid ground on layer 2 between it and the radios.
3. Put `J10` directly under `J11`, with the same turn. `H1` and `H2` must line up on both boards.

Send the schematic and layout to Semtech. They offer a design review.

## Bring-up

1. **USB only.** Check 3.3 V, load firmware, read the LR2021 version. For a debugger, press a Tag-Connect `TC2030-CTX-NL-STDC14` cable ($43) onto `J101`. Holding `TP102` at 3.3 V during reset loads firmware over USB.
2. **Clock.** Send an unmodulated carrier into a 50 ohm load or attenuator. Check the frequency on a spectrum analyzer or a cheap SDR.
3. **Power.** Start low, then go up to 22 dBm at 900 MHz and 12 dBm at 2.4 GHz. Measure output, supply current and harmonics. The datasheet gives 105 mA and 23 mA for the radio.
4. **Two boards on the bench**, joined through at least 60 dB of attenuators. Count lost packets in LoRa, then FLRC. Then add hopping.
5. **Ethernet and PoDL**, as in the [astra_radio tests](../astra_radio/README.md#tests), including a link to the flight computer's `LAN9374`.
6. **Radio B.** Fit it, then measure how much sensitivity each radio loses while the other transmits on the other band.
7. **Outside**, on the ground first.

Useful tools: a NanoVNA, MMCX to SMA adapter cables, a set of SMA attenuators, a 50 ohm load and a cheap SDR receiver.

Never transmit on a band without its antenna or a 50 ohm load. For the first flights, keep control on an ExpressLRS receiver.

## Check before ordering

1. **Stock.** Look again on the day. The counts are from 26 and 27 December 2026, and some pages were stored copies.
2. **Footprints.** `Epson_TG2016SMN`, `Semtech_DFN_0.6x0.3mm` and the two TDK filters are drawn from datasheets. Compare them with real parts.
3. **Pin functions.** Confirm the STM32F407 pin map in CubeMX.
4. **Leader jumper.** Leave `JP201` open with a flight computer, which is always the leader.
5. **The pair fits.** Print both boards at full size, or export both to 3D, and check `J10` against `J11` and the two shared screw holes.
