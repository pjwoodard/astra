# astra_radio, revision 3

Radio for the Astra avionics set. It has two radios on one board and one cable to the flight computer, which carries 100BASE-T1 data and 28 V power.

- **Control and telemetry:** a frequency hopping radio at 902 to 928 MHz.
- **Video:** a 5 GHz Wi-Fi radio that sends raw packets and changes channel many times a second.

**Status: draft schematic. KiCad's electrical checks pass. Nobody else has reviewed it, nothing has been simulated or measured, and there is no layout.**

`astra_radio.kicad_pcb` and the older sheets (`mcu`, `mcu_io`, `mcu_power`, `connectors`, `power_connectors`, `power_generation`, `sensing_rf`) belong to the ESP32-C3 revision and are not part of this one.

The Wi-Fi HaLow version of this board is in the history at commit `406c439`. To get it back: `git checkout 406c439 -- hardware/astra_radio`.

Open `astra_radio.kicad_pro` in KiCad 10. The processor, Ethernet and PoDL circuits are the shared blocks. See [their README](../blocks/README.md).

## Parts

| Job | Part | Why |
|---|---|---|
| Control radio | Ebyte `E80-900M2213S` (LR1121) and Skyworks `SE2435L` | Changes frequency in firmware, on the processor. Up to 1 W |
| Video radio | B-Link `BL-M8812EU2` (RTL8812EU) | 5.15 to 5.85 GHz, 27 to 29 dBm at low data rates. An open driver sends raw packets and changes channel quickly |
| Video processor | Luckfox `Core1106` (RV1106) | Small Linux module with the USB host the Wi-Fi module needs |
| Main processor | `STM32H563RIT6` | Shared block. Runs the control radio and the Ethernet cable |
| Control supply | `LMR36520ADDAR` at 4.16 V, then `LD39050PU33R` | Runs from the cable or `J3` |
| Video supply | `LMR36520ADDAR` at 5 V, two `TPS2553` switches | Separate, with a current limit for each module |

[astra_radio_bom.csv](astra_radio_bom.csv) is the parts list for a shop.

## What each radio can do

| | Control | Video |
|---|---|---|
| Bands | 902 to 928 MHz | 5.15 to 5.25 and 5.725 to 5.85 GHz |
| Hopping | Every packet, 50 or more channels | Every 10 to 50 ms, about nine 20 MHz channels |
| Time to change channel | Set by the LR1121 and firmware | About 2 ms (measured by the driver's authors on other computers) |
| Data | Tens to hundreds of kb/s | About 7 to 10 Mb/s (estimated) |

- The video radio is not a per-packet hopper like ExpressLRS. It is a Wi-Fi chip changing channel on a schedule both ends know. In the driver authors' test, hopping over four channels with one of them jammed still delivered about 95% of the slots that a fixed channel lost entirely. See [devourer](https://github.com/OpenIPC/devourer).
- **That driver has not been shown on this Linux module.** Test it on the bench before layout.
- The LR1121 module also has a 2.4 GHz port on its own connector, up to 13 dBm. This board does not route it.
- 5.25 to 5.725 GHz is left out. Radar detection there means listening for 60 seconds before using a channel, which does not suit hopping. 5.925 GHz and above is not allowed on drones in the US.

## US rules, as read on 2026-12-22

This is a reading of the rules, not legal advice.

- **Control:** 47 CFR 15.247 allows 1 W when hopping over at least 50 channels at 902 to 928 MHz, at most 0.4 s on each.
- **Video at 5.725 to 5.85 GHz:** true hopping channels are limited to 1 MHz wide, which is too narrow. A 20 MHz signal qualifies as wideband digital modulation instead, up to 1 W total. I found no rule against changing channels.
- **Video at 5.15 to 5.25 GHz:** 15.407 limits a client device to 250 mW.
- **Home-built units:** 15.23 allows up to five for personal use without authorization, built to meet the limits as best you can.

## Power

One cable is enough, and the flight computer does not change. This is an estimate from datasheets, so measure it.

| | At 28 V |
|---|---|
| Average, about 7.4 W | 0.26 A |
| Peak | 0.33 to 0.39 A |
| Guaranteed by the flight computer port | 0.41 A |

It holds only with two firmware limits while on cable power:

1. **One Wi-Fi transmit chain.** Two chains draw up to 1.5 A at 5 V, and the current limit cuts them off.
2. **Control radio capped at 250 mW.**

If it turns out too tight, `J3` takes 12 to 28 V from the battery. It is rated 1 A, so use 16 V or more for full power on both radios. USB-C runs the processor and Ethernet only.

## If video or Linux crashes

The control radio, main processor and Ethernet do not depend on the video side. They have their own supply, and Linux never touches the control radio. The main processor can reset Linux, or cut power to Linux and the Wi-Fi module separately. Both switches are off until the processor turns them on.

A short on the video side is limited by its switches. A failed video converter could still pull down the shared 28 V input.

## Camera

Connect the camera to the flight computer's Ethernet camera port, not to this board. Video then reaches the radio over the same cable as everything else, for about 1 to 2 ms of extra delay (estimated). The camera has to encode its own video.

The Linux module does have camera pins. They are not brought out, because a camera there would need a second cable to the radio.

## Interference between the two radios

- Harmonics of 902 to 928 MHz miss both video bands. The 5th is 4.51 to 4.64 GHz and the 6th is 5.41 to 5.57 GHz.
- Each 900 MHz output has a low-pass filter.
- Keep the 900 MHz and 5 GHz antennas about 15 cm apart where the frame allows.

## Processor pins

| Function | Pins |
|---|---|
| LR1121 SPI3 | PC10 SCK, PC11 MISO, PC12 MOSI, PA15 CS |
| LR1121 control | PD2 busy, PB8 interrupt, PC9 reset |
| Amplifier | PA8 CSD, PA9 CPS, PA10 antenna select, PB1 reads CTX |
| Linux SPI2, processor is the slave | PB13 SCK, PC3 MOSI, PC2 MISO, PA3 CS, PC8 ready |
| Linux and Wi-Fi power | PC13 and PC14 enable, PB2 and PB4 fault, PC15 Linux reset |
| USB | PA11, PA12, PA6 VBUS sense |
| Sensing | PA0 4.16 V rail, PB0 amplifier temperature, PC0 input, PA4 PoDL |
| Control link LED | PB14 |

Keep MISO on PC2. On PB14 the processor's output is too slow for this link (33 ns against 11.5 ns, and 6 MHz against 43 MHz). Keep PC2 off while Linux has no power.

The module's DIO7 turns the 900 MHz amplifier on, so firmware must add it to the LR1121's RF switch table for transmit.

## Loading software on the Linux module

Plug a computer into `J21`. That switches the module's only USB port from the Wi-Fi module to the computer. For the first load, fit a jumper on `J23` and turn the board on. `J22` is the serial console.

## Check before layout

1. **Video hopping on the bench**, with a Luckfox RV1106 board and the real Wi-Fi modules.
2. **Wi-Fi module current** with one transmit chain, and the whole 28 V budget.
3. **SPI link speed** between the Linux module and the processor. It has to carry the full video rate.
4. **Control radio antenna path.** Ebyte's manual lists both a connector and pad 15. Confirm parts ship with the signal on pad 15.
5. **Amplifier layout.** Matching values come from Skyworks' 915 MHz evaluation board and depend on its layout.
6. **Flat cable to the Wi-Fi module.** The wrong cable type reverses the pins and puts 5 V on ground.
7. **Heat.** The Wi-Fi module must not go through a reflow oven and needs a thermal pad to the case. The 900 MHz amplifier needs vias to the case.
8. **Linux module footprint.** `Core1106-SMT` is the maker's own file. Compare it with a real part.
9. **Scarce parts:** `STM32H563RIT6`, `DP83TC814SRHARQ1`, `LMR36520ADDAR` and `E80-900M2213S`.

For the first flights, keep control on an ExpressLRS receiver (`J41` on the flight computer).
