# astra_radio, revision 2

Long-range radio for the Astra avionics set. It transmits up to 1 W in the 902 to 928 MHz band and connects with one cable that carries 100BASE-T1 data and 28 V power. The same board works as the ground station.

**Status: draft schematic. KiCad's electrical checks pass. Nobody else has reviewed it, nothing has been simulated or measured, and there is no layout.**

`astra_radio.kicad_pcb` and the older sheets (`mcu`, `mcu_io`, `mcu_power`, `connectors`, `power_connectors`, `power_generation`, `sensing_rf`) belong to the ESP32-C3 revision and are not part of this one. That revision's root sheet is in the history at commit `08c39b8`.

Open `astra_radio.kicad_pro` in KiCad 10. The choke and PoDL inductor footprints come from `../blocks`, along with the shared processor, Ethernet and PoDL circuits. See [its README](../blocks/README.md).

## Parts

| Job | Part | Why |
|---|---|---|
| Radio | Ebyte `E80-900M2213S`, an LR1121 module | 850 to 930 MHz matching, TCXO and RF switch are already on it, behind one 50 ohm port |
| Amplifier | Skyworks `SE2435L` | 1 W transmit amplifier, receive amplifier and two antenna ports in one part |
| Processor | `STM32H563RIT6` | Shared block |
| Ethernet and PoDL | `DP83TC812RRHARQ1`, `LPD5030-223` | Shared blocks. The flight computer uses the same line block |
| Amplifier supply | `LMR36520`, 4.16 V | The amplifier allows 4.8 V |
| 3.3 V | `LD39050PU33R` | Runs from the 4.2 V rail or USB |

A bare LR1121 would save board area, but its 915 MHz matching values are not in the public datasheet. It can replace the module in a later revision.

## Transmit power

| Point | Level |
|---|---|
| Module output, set in firmware | about +16 dBm |
| After the 12 dB pad | about +4 dBm |
| Amplifier output at 915 MHz | about +30 dBm (1 W) |

The amplifier's input limit is +10 dBm and the module can put out +22 dBm. The pad keeps a wrong firmware setting at about that limit. It costs roughly 3 dB of receive sensitivity, by calculation.

The +30 dBm figure is the datasheet's typical value at 900 to 930 MHz. At 860 to 870 MHz with the matching network for that band it gives +27 dBm.

In the US, FCC rule 15.247 limits this band to 1 W with an antenna of 6 dBi or less. It also requires either at least 50 hopping channels, or a signal at least 500 kHz wide. Other countries differ.

## Power

- At 1 W out, the board draws about 4 W, or 0.14 A from the 28 V link (estimated from datasheet currents). The flight computer's port allows 0.45 A.
- J3 takes 12 to 28 V for ground use without a flight computer.
- USB alone runs everything except the amplifier. The firmware should read the 4.2 V rail before it drives the amplifier's control pins.

## Processor pins

| Function | Pins |
|---|---|
| LR1121 SPI3 | PC10 SCK, PC11 MISO, PC12 MOSI, PA15 CS |
| LR1121 control | PD2 busy, PB8 interrupt, PC9 reset |
| Amplifier | PA8 CSD, PA9 CPS, PA10 antenna select, PB1 reads CTX |
| USB | PA11, PA12, PA3 VBUS sense |
| Sensing | PC3 4.2 V rail, PB0 amplifier temperature, PC0 input, PC2 PoDL |
| Transmit LED | PB14 |
| Ethernet data | PA1 clock, PA5 TX_EN, PA7 CRS_DV, PB12 and PB15 TXD, PC4 and PC5 RXD |
| Ethernet control | PA2 MDIO, PC1 MDC, PC6 reset, PC7 interrupt, PB5 1588 pulse |
| Debug | PA13, PA14, PB3, PB6 TX and PB7 RX, on the STDC14 pinout |
| Status LED | PC8 |

The module's DIO7 turns the amplifier on, so firmware must add it to the LR1121's RF switch table for transmit. DIO5 and DIO6 already drive the switch inside the module.

## Proving the link with two radios

Two of these boards test the Ethernet link, the 28 V on the pair and the radio link, with no flight computer. They later become the aircraft radio and the ground station.

1. **Each board alone.** Power it from USB. Check 3.3 V and load firmware. USB does not power the amplifier.
2. **Ethernet.** Fit jumper `JP201` on one board only, join the `J2` connectors with a twisted pair, pin 1 to pin 1, and run both from USB. Count errors for an hour.
3. **Power on the pair.** Remove both USB cables. With the supply off, connect it to `J6` of one board, then turn it on at 28 V, limited to 0.4 A. The other board should start from the cable. Repeat the error count, reading it through the debug connector.
4. **Radio link.** Fit an antenna or a 50 ohm load to every antenna connector. Start at low power, then check the output on a power meter before going up to 1 W.
5. **Everything at once.** Transmit at 1 W into a load while counting Ethernet errors.

Use `J6` at one end only. This does not test the flight computer's 28 V boost or its `podl_source` switch, because the bench supply replaces both.

## Check before layout

1. **Module antenna path.** Ebyte's manual lists both a connector and pad 15 for the sub-GHz antenna. Confirm that parts ship with the signal routed to pad 15.
2. **Amplifier layout.** The matching values come from Skyworks' 915 MHz evaluation board and depend on its layout. Ask Skyworks for the Gerbers.
3. **Added parts.** The 100 pF and 100 nH parts at each antenna connector and the 100 pF at the amplifier input are not on the evaluation board. Check the match with a network analyzer.
4. **Heat.** About 3 W stays in the board while it transmits. The amplifier needs vias and a path to the case.
5. **3.3 V margin.** The regulator has roughly 0.2 V of headroom in the worst case.
6. **Module supply.** Ebyte sells it directly. LCSC no longer had a working page for it on 2026-12-26.
