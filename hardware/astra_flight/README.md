# astra_flight, revision 2

Flight computer for the Astra avionics set. It holds the processor, the Ethernet switch, the sensors and the 28 V supply for the radio and air data links.

**Status: draft schematic. KiCad's electrical checks pass. Nobody else has reviewed it, nothing has been simulated, and there is no layout.**

`astra.kicad_pcb` is still the revision 1 board and does not match this schematic. Revision 1's schematic is in the history at commit `08c39b8`.

Open `astra.kicad_pro` in KiCad 10, the version `astra_esc` uses. The choke and PoDL inductor footprints come from `../blocks`, along with the shared circuit for the two PoDL ports. See [its README](../blocks/README.md).

## Sheets

| Sheet | What is on it |
|---|---|
| `flight_power` | 3S to 6S input, 28 V boost, 5 V buck or USB, 3.3 V, 1.1 V |
| `flight_mcu` | STM32H753VIT6, USB-C, STDC14 debug |
| `flight_switch` | LAN9374, six 100BASE-T1 ports, RMII to the processor and to the camera port |
| `flight_ports_esc` | Four data-only ESC ports |
| `flight_ports_podl` | Radio and air data ports, with 28 V on the pair |
| `flight_sensors` | ICM-42688-P, BMI088, LPS22DF, GPS and compass, CAN |
| `flight_camera` | LAN8720A PHY, transformer and connector for an Ethernet camera |
| `flight_starter` | Four DShot outputs and a receiver input, for the starter quad |

## Ports

| Connector | Use | Switch port | Power on the pair |
|---|---|---|---|
| J2 | ESC1 | 1 | No |
| J3 | ESC2 | 2 | No |
| J4 | ESC3 | 4 | No |
| J5 | ESC4 | 6 | No |
| J6 | Radio | 5 | 28 V, limited to 0.45 A |
| J7 | Air data | 3 | 28 V, limited to 0.45 A |

All six are JST GH 2-pin. Pin 1 is positive for both data and power.

`J42` is an ordinary 100BASE-TX port for a camera that compresses its own video and has Ethernet. It uses the switch's second RMII port. JST GH 4-pin: TX+, TX-, RX+, RX-. It carries no power, so feed the camera from its own regulator. The switch passes the video on to the radio.

## Flying it on the starter quad

`J40` drives a stock 4-in-1 ESC and `J41` takes an ExpressLRS receiver, so this board can fly before the Astra ESCs and radio exist. Leave `J40` off once the Astra ESCs exist. Keep the receiver for control until the Astra radio has proved itself.

| Pin | J40, JST SH 8-pin |
|---|---|
| 1 | ESC telemetry in |
| 2 | Current sensor in |
| 3 to 6 | Motor 4, 3, 2, 1 |
| 7 | Battery, not connected on this board |
| 8 | Ground |

- **Cable for the SkyStars KO50.** `J40` follows the SpeedyBee F405 V4 stack, which is discontinued. The starter quad uses the SkyStars F405 HD2 stack with the KO50 50A ESC instead. Its plug runs current, not connected, motor 4, 3, 2, 1, battery, ground, read from [the seller's diagram](https://www.racedayquads.com/products/skystarsrc-fly-stack-f405-hd2-3-6s-30x30-stack-combo-f405-fc-ko50-32bit-50a-4in1-esc). Swap the first two wires at one end of the cable, so the ESC's current signal reaches pin 2. Pin 1 stays unused.
- **Check the cable before plugging it in.** The diagram does not settle which end is pin 1 or whether the cable is mirrored. With the ESC powered and nothing plugged in at this end, confirm ground on pin 8 and pack voltage on pin 7. A reversed cable puts pack voltage on the current sensor input.
- **Power:** this board still needs its own lead from the pack. The ESC cable does not power it.
- **Current sensor:** the diagram gives a Betaflight scale of 290, or 29 mV per amp on the KO50, so the reading tops out near 110 A in total. The KO50 sends no telemetry on this plug.
- **J41**, JST GH 4-pin: 5 V, TX out, RX in, ground. The rail is about 4.6 V, so check that the receiver accepts it.
- **No video overlay port.** PE0 and PE1 (UART8) are free if you want one for the goggles.

## Power

The board takes 9 to 25.2 V from the pack, tapped ahead of the ESCs. The PoDL eFuse needs about 15 V to turn on, so 3S and 4S cannot feed it directly. An LM5158 boost makes 28 V from any pack.

| Quantity | Value | Basis |
|---|---|---|
| 28 V rail | 28.3 V, 27.4 to 29.1 V | Reference and 1% resistor tolerance |
| Switching frequency | 435 kHz | RT = 49.9k |
| Turns on / off | 8.6 V / 7.9 V | UVLO divider, typical |
| Duty | 68% at 9 V, 12% at 25.2 V | Calculated |
| Switch peak current | 1.9 A at 9 V and 12 W | Minimum limit is 3.26 A |
| Radio current on the pair | 0.09 A | Sending video, estimated |
| Board input at 9 V | 1.4 A | Estimated with an earlier, hungrier radio and air data fitted |

- With the boost off, its output sits one diode drop below the pack. The eFuses switch the ports, and both are held off until the firmware enables them.
- A second LC stage (about 30 kHz) filters the 28 V rail before it reaches the data pairs.
- USB runs the processor, switch and sensors. It does not power the PoDL ports.
- The +5V rail is about 4.6 V because it comes through a diode. Check that the GPS accepts that.

## Processor pins

| Function | Pins |
|---|---|
| Ethernet RMII | PA1 clock, PA7 CRS_DV, PC4 and PC5 RXD, PB11 TX_EN, PB12 and PB13 TXD |
| Switch management | PA2 MDIO, PC1 MDC |
| Switch SPI4 | PE2 SCK, PE4 CS, PE5 MISO, PE6 MOSI, PE3 IRQ, PC13 reset (open drain) |
| 1588 pulse | PB5 |
| IMU 1, SPI1 | PA5 SCK, PA6 MISO, PD7 MOSI, PA4 CS, PB0 INT |
| IMU 2, SPI2 | PB10 SCK, PB14 MISO, PB15 MOSI, PD10 accel CS, PD11 gyro CS, PE7 and PE8 INT |
| Barometer, I2C4 | PD12 SCL, PD13 SDA, PD14 INT |
| GPS, USART6 | PC6 TX, PC7 RX |
| Compass, I2C1 | PB8 SCL, PB9 SDA |
| CAN, FDCAN1 | PD0 RX, PD1 TX |
| USB | PA11, PA12, PA9 VBUS sense |
| Debug | PA13, PA14, PB3, PD8 and PD9 serial |
| PoDL radio | PD15 enable, PB2 fault, PA3 current |
| PoDL air data | PE10 enable, PE12 fault, PA0 current |
| Boost good, battery voltage | PE15, PC0 |
| LEDs | PD3 status, PD4 error |
| Camera PHY | PB7 reset, PE0 MDIO, PE1 MDC. Firmware drives this bus in software, at address 1 |
| Starter ESC, TIM1 | PE9, PE11, PE13, PE14 for motors 1 to 4, PB1 current, PA8 telemetry (UART7) |
| Receiver, USART2 | PD5 TX, PD6 RX |

PC8 to PC12 and PD2 are free for an SD card logger.

## Check before layout

1. **LAN9374 datasheet.** The pinout and land pattern come from the public product brief and hardware checklist. The full datasheet needs a Microchip login. It is needed for the RMII mode strap values, the strap pulls on LED_2 (IBA_DIS) and SDO (SWITCH_EN), the 1.1 V current and the supply order. The four mode strap resistors are marked DNP until then. The 3.3 V and 1.1 V supplies start together.
2. **28 V boost loop.** The compensation is a hand calculation (about 3 kHz crossover at 9 V). Run TI's LM5158 calculator with the real inductor and capacitors.
3. **Boost noise on the data pairs.** This needs a measurement. Two radios can test the link first, but they use a bench supply, so that does not test this boost or the `podl_source` block.
4. **LAN9374 supply.** DigiKey showed 18 in stock and a 21 week lead time on 2026-12-26.
5. **GPS pin order** on J30, against the module you choose.
6. **Camera port.** How to set LAN9374 port 1 to RMII with its clock output on is in the same Microchip datasheet.
7. **Reverse battery.** There is no protection beyond the keyed connector and the fuse.
