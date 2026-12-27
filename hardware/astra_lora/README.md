# astra_lora, revision 1

A small LoRa radio for control and telemetry at 902 to 928 MHz, up to 22 dBm (160 mW). It is the first radio in the Astra set and a board to learn RF on. Video goes over a bought transmitter.

One cable to the flight computer carries 100BASE-T1 data and 28 V. The same board is the ground station: plug it into a laptop by USB-C. **Build two.**

**Status: draft schematic. KiCad's electrical checks pass. Nobody else has reviewed it, nothing has been built or measured, and there is no layout.**

Open `astra_lora.kicad_pro` in KiCad 10. The processor, Ethernet and PoDL circuits are the [shared blocks](../blocks/README.md). `astra_radio` is a separate, larger design and is unchanged.

## Parts

| Job | Part | Why |
|---|---|---|
| Radio | Semtech `SX1262` | Has its own 22 dBm amplifier, so no external one. About 12,000 at LCSC |
| Antenna switch | pSemi `PE4259` | The one in Semtech's reference design. Its package can be soldered by hand |
| Clock | Epson `TG2016SMN` TCXO, 32 MHz | Stays on frequency as the chip warms up, so the layout needs no thermal cut-outs |
| Processor | `STM32H563RIT6` | Shared block |
| Ethernet and PoDL | `DP83TC814SRHARQ1` | Shared blocks |
| Power | `LMR36510ADDAR`, then `TLV1117LV33DCYR` | Same circuit as `astra_radio` |

[astra_lora_bom.csv](astra_lora_bom.csv) is the parts list for a shop.

**Why a bare chip and not a module:** a module hides the matching network, which is the part worth learning. The chip is easy to buy and its circuit is well documented. If the RF section fails, an SX1262 module can use the same processor pins, supply and firmware.

## The RF values are ours

The circuit is Semtech's SX1262 reference design ([AN1200.40](https://cdn-reichelt.de/documents/datenblatt/A200/SX1262REFERENCE.pdf)). Semtech leaves the RF values off the published schematic, so the values here are calculated by [rf_match.py](rf_match.py). ST's [AN5457](https://www.st.com/resource/en/application_note/dm00690797-.pdf) teaches the method step by step.

| Calculated at 915 MHz, without the board | Result |
|---|---|
| Load the amplifier sees | 12.8 + j5.8 ohm, target 11 + j6.5 |
| Loss in the transmit network | about 0.6 dB, plus 0.35 dB in the switch |
| 2nd, 3rd, 4th, 5th harmonic rejected by | 53, 60, 75, 70 dB |
| Source the receiver sees | 73 + j123 ohm, target 74 + j134 |

The transmit target is the least certain number. It sits between Semtech's figure for the smaller SX1261 and ST's for the STM32WL. The real board will shift all of these, so expect to change parts. `R30`, `C23` and `C33` are spare tuning pads.

## Range

At SF7 and 500 kHz the receiver works down to -117 dBm (datasheet). With 21 dBm out, 0 dBi antennas and 15 dB in reserve, that is about 34 km in free space. This is a calculation. Trees, the ground and the airframe cut it a lot, but it leaves plenty of room for the 500 m goal.

## Hopping plan for the firmware

- 40 channels, 600 kHz apart, from 903.3 to 926.7 MHz. Change channel every packet, in an order both ends know.
- 500 kHz LoRa bandwidth. A 16 byte packet takes 12.9 ms at SF7 or 4.2 ms at SF5 (calculated). That allows roughly 30 exchanges a second in both directions at SF7, or 100 at SF5 with less range.
- US rule [15.247](https://www.law.cornell.edu/cfr/text/47/15.247) allows 1 W for digital modulation at least 500 kHz wide, with no more than 8 dBm in any 3 kHz. LoRa at 500 kHz sits close to that width, so measure it. This is a reading of the rule, not legal advice.

## Firmware notes

- Set DIO3 to 3.0 V for the TCXO, and allow it 2 ms to settle.
- Turn on `SetDio2AsRfSwitchCtrl`. DIO2 goes high while transmitting. `TP8` shows it on a scope.
- Apply the datasheet's fixes in section 15 (rev 2.1): 0x0889 for 500 kHz, and the transmit clamp fix that otherwise costs 5 to 6 dB into a poor match.
- DIO1 goes to PB8 for packet timing.

| Function | Pins |
|---|---|
| SX1262 SPI3 | PC10 SCK, PC11 MISO, PC12 MOSI, PC8 chip select (driven by firmware) |
| SX1262 control | PD2 busy, PB8 DIO1, PC9 reset |
| USB | PA11, PA12, PA3 VBUS sense |
| Sensing | PC3 5 V rail, PC0 input, PC2 PoDL |
| Link LED | PB14 |

Ethernet and debug pins are fixed in the shared block.

## Power

About 1.6 W while transmitting, or 0.06 A from the 28 V link (estimated). The radio takes about 120 mA at 3.3 V at 22 dBm. USB runs the whole board. `J3` takes 12 to 28 V.

## Layout

1. Four layers, with solid ground on layer 2 under the RF parts.
2. Copy the placement in AN1200.40 figure 6. The order from chip to switch matters more than looks.
3. 50 ohm lines from the switch to the SMA connector. Get the width from the board maker's calculator.
4. Give every ground pad in the RF path its own via, and fill under the SX1262 with vias.
5. Keep the 5 V converter and the Ethernet parts at the other end of the board.

## Bring-up

1. **USB only.** Check 3.3 V, load firmware, read an SX1262 register.
2. **Clock.** Send an unmodulated carrier into a 50 ohm load or attenuator. Check the frequency on a spectrum analyzer or a cheap SDR.
3. **Match.** Start at low power, then go up to 22 dBm and measure output, supply current and harmonics. Change `L23`, `C25` and `R30` for the most power per milliamp. ST measured about 109 to 118 mA at full power on the related chip.
4. **Two boards on the bench**, joined through at least 60 dB of attenuators. Count lost packets. Then add hopping.
5. **Ethernet and PoDL**, as in the [astra_radio tests](../astra_radio/README.md#tests).
6. **Outside**, on the ground first.

Useful tools: a NanoVNA, a set of SMA attenuators, a 50 ohm load and a cheap SDR receiver. Buy the tuning parts in a spread of values.

Never transmit without an antenna or a 50 ohm load. For the first flights, keep control on an ExpressLRS receiver.

## Check before ordering

1. **Scarce shared parts:** `STM32H563RIT6` and `DP83TC814SRHARQ1`. The `STM32H563RGT6` has the same pins and less flash.
2. **TCXO footprint.** `Epson_TG2016SMN` is drawn from the datasheet. Compare it with a real part.
3. **Switch supply.** The PE4259 is specified up to 3.3 V, with a 4.0 V absolute limit. The 3.3 V rail can sit slightly above 3.3 V. Semtech runs it the same way.
