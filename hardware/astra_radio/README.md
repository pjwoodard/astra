# astra_radio, revision 2

> **Set aside in December 2026. Do not build this board.** The current radio is [astra_lora](../astra_lora/README.md), the main board, plus [astra_lora_rf](../astra_lora_rf/README.md), the radio board that stacks on it. You need both for one radio.
>
> This folder is kept so the design can be picked up again. It holds the Wi-Fi HaLow version. A later redraw, with a hopping control radio and separate 5 GHz video, is in [PR 9](https://github.com/pjwoodard/astra/pull/9), closed without merging, on the branch `astra-radio-hopping`.

Radio for the Astra avionics set. It carries control, telemetry and video over Wi-Fi HaLow (802.11ah, Wi-Fi in the 900 MHz band) and connects with one cable that carries 100BASE-T1 data and 28 V power.

**Status: draft schematic. KiCad's electrical checks pass. Nobody else has reviewed it, nothing has been simulated or measured, and there is no layout.**

`astra_radio.kicad_pcb` and the older sheets (`mcu`, `mcu_io`, `mcu_power`, `connectors`, `power_connectors`, `power_generation`, `sensing_rf`) belong to the ESP32-C3 revision and are not part of this one. That revision's root sheet is in the history at commit `08c39b8`.

An earlier version of revision 2 used an LR1121 with a 1 W amplifier. It could not carry video. It is in the history at commit `55432fc`.

Open `astra_radio.kicad_pro` in KiCad 10. The choke and PoDL inductor footprints come from `../blocks`, along with the shared processor, Ethernet and PoDL circuits. See [its README](../blocks/README.md).

## Parts

| Job | Part | Why |
|---|---|---|
| Radio | Morse Micro `MM8108-MF15457` | Complete FCC-approved module with its own amplifier and one 50 ohm antenna port, 11 x 10 mm |
| Processor | `STM32H563RIT6` | Shared block. Talks to the module over 4-bit SDIO |
| Ethernet and PoDL | `DP83TC814SRHARQ1`, `LPD5030-223` | Shared blocks. The flight computer uses the same line block |
| 5 V | `LMR36510ADDAR`, 65 V and 1 A | Runs from the cable or `J3` |
| 3.3 V | `TLV1117LV33DCYR`, 1 A | Runs from the 5 V rail or USB |

Every part has an exact part number in the schematic (`MPN` and `Manufacturer` fields). [astra_radio_bom.csv](astra_radio_bom.csv) is the parts list for a shop, with the stock seen on 2026-12-26.

## Speed and range

| Channel | Rate on air | Sensitivity | Power out | Calculated range |
|---|---|---|---|---|
| 8 MHz | 20 Mb/s | -87 dBm | 22 dBm | 1.3 km |
| 8 MHz | 9.8 Mb/s | -93 dBm | 22 dBm | 2.6 km |
| 4 MHz | 4.5 Mb/s | -97 dBm | 22.5 dBm | 4.4 km |

Sensitivity and power are typical values from the datasheet (v4). The range is free space with 0 dBi antennas and 15 dB in reserve. It is a calculation, not a measurement, and real results can be much shorter. Expect a bit over half the on-air rate as usable data.

Morse Micro measured 24 to 30 Mb/s of UDP with this chip on SDIO, using an STM32U5 against a Linux access point (MM-IoT-SDK 2.15).

- The camera has to lower its bit rate when the link slows down.
- Send control and telemetry ahead of video in the queue. They share one radio link.
- For the first flights, keep control on an ExpressLRS receiver (`J41` on the flight computer).
- USB on this board is full speed, 12 Mb/s, which is tight for video on the ground. A HaLowLink 2 has real Ethernet and avoids that.

## Power

- About 2.5 W while transmitting video, or 0.09 A from the 28 V link (estimated from datasheet currents). The flight computer's port allows 0.45 A.
- `J3` takes 12 to 28 V for ground use without a flight computer.
- USB runs the whole board, radio included, if the port supplies at least 0.6 A.

## Processor pins

| Function | Pins |
|---|---|
| Module SDIO (SDMMC1) | PC8 to PC11 data 0 to 3, PC12 clock, PD2 command |
| Module control | PB8 reset, PB0 wake, PB1 busy |
| USB | PA11, PA12, PA3 VBUS sense |
| Sensing | PC3 5 V rail, PC0 input, PC2 PoDL |
| Radio LED | PB14 |
| Ethernet data | PA1 clock, PA5 TX_EN, PA7 CRS_DV, PB12 and PB15 TXD, PC4 and PC5 RXD |
| Ethernet control | PA2 MDIO, PC1 MDC, PC6 reset, PC7 interrupt, PB5 1588 pulse |
| Debug | PA13, PA14, PB3, PB6 TX and PB7 RX, on the STDC14 pinout |
| Status LED | PB10 |

Drive the module's reset and wake pins push-pull. Its datasheet says open-drain outputs cause incorrect behavior.

## Firmware

- Morse Micro's STM32 software (MM-IoT-SDK) supports the STM32U5 best and the STM32H7 less well. **It has to be ported to this STM32H563.** Morse Micro has published the source.
- One end of a HaLow link is the access point and the other is the station. Station mode is the mature one, so use it on the aircraft.
- Access point mode is still an alpha in SDK 2.15. A [HaLowLink 2](https://www.morsemicro.com/2026/01/08/morse-micro-announces-general-availability-of-halowlink-2/) at the ground end runs Linux and avoids it.
- The bridge between Ethernet and HaLow needs 4-address frames, which Morse Micro says the SDK supports.

## Tests

Before any layout, test the radio link itself with two HaLowLink 2 boxes and an Ethernet camera. They use the same chip. Measure the range and the video delay where you will fly.

Then two of these boards test the rest, with no flight computer:

1. **Each board alone.** Power it from USB. Check 3.3 V and load firmware.
2. **Ethernet.** Fit jumper `JP201` on one board only, join the `J2` connectors with a twisted pair, pin 1 to pin 1, and run both from USB. Count errors for an hour.
3. **Power on the pair.** Remove both USB cables. With the supply off, connect it to `J6` of one board, then turn it on at 28 V, limited to 0.4 A. The other board should start from the cable. Repeat the error count, reading it through the debug connector.
4. **Radio link.** Fit an antenna or a 50 ohm load first. Connect one board to a HaLowLink 2 as its station.
5. **Everything at once.** Send full-rate data over the radio while counting Ethernet errors.

Use `J6` at one end only. This does not test the flight computer's 28 V boost or its `podl_source` switch, because the bench supply replaces both.

## Check before layout

1. **Range test.** Finish it first. It decides whether this module is the right one.
2. **Module supply.** On 2026-12-26 DigiKey had none (12 week lead time). Mouser had 433 on order, due from 2027-01-01.
3. **Module footprint.** Drawn from the datasheet's figures 1, 11 and 12. Compare it with a real part.
4. **Antenna.** The module has one port, so there is one antenna. The FCC approval covers the antenna types on the grant (`2A74O-737B5B`). Check it before choosing one.
5. **Antenna line.** The 100 pF and 100 nH at the connector drain static and are not in the datasheet circuit.
6. **Heat.** The 3.3 V regulator gives off about 0.5 W. Give its tab copper.
7. **Scarce parts.** Check these again before ordering boards: `STM32H563RIT6` (65 at Newark, none at DigiKey or Mouser), `DP83TC814SRHARQ1` (474 at Mouser) and `LMR36510ADDAR` (507 at DigiKey).
8. **Surge diodes.** `D4` and `D302` must be the bidirectional `SMAJ30CA`. A plain `SMAJ30A` would be fitted backwards here and short the supply.
