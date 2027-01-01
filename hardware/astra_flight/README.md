# astra_flight, revision 2

**Next revision:** [Data-only 100BASE-T1 with separate radio power](../../docs/ethernet.md). The checked-in circuit and the details below still describe the 28 V PoDL prototype. Do not interconnect different power variants without reviewing both ends.

The flight computer connects one data-only 4-in-1 ESC port and one powered radio port through the LAN9374 switch.

**Unrouted 52 × 52 mm spacing study.** Four locked 3.2 mm grounded holes remain on 30.5 mm centers. All other 246 footprints are distributed across both faces. The USB connector uses its PCB edge mark. Reference silkscreen is hidden for the study.

The trial uses rectangular courtyard bounds (bounding box for NT301), 0.2 mm extra separation, 0.5 mm nominal edge setback except USB and an 8 mm square reservation around each hole on each face. Center J2 and J1 on opposite edges. Removing J3–J5 and their passives released about 267 mm² of underside courtyard bounds across 27 footprints. See the [fit study](../../mechanical/fit/README.md).

KiCad 10.0.8 reported zero schematic parity issues, no courtyard overlaps and no shorts. The original 43 copper clearance and four hole clearance violations remain, plus 499 unconnected items. Review the U10 thermal pad annular rings against fabrication limits. No rules were relaxed.

Check frame and cable access, component heights, mounting isolation, thermal paths and routing space before adopting this outline. Placement is geometric. Rework bypass capacitors, regulator loops, sensor isolation and Ethernet pairs before routing.

Open `astra.kicad_pro` in KiCad 10, the version `astra_esc` uses. The choke and PoDL inductor footprints come from `../blocks`, along with the shared circuit for the radio port. See [its README](../blocks/README.md).

## Sheets

| Sheet | What is on it |
|---|---|
| `flight_power` | 3S to 6S input, 28 V boost, 5 V buck or USB, 3.3 V, 1.1 V |
| `flight_mcu` | STM32H753VIT6, USB-C, STDC14 debug |
| `flight_switch` | LAN9374 with two 100BASE-T1 links and processor RMII |
| `flight_ports_esc` | One data-only ESC port |
| `flight_ports_podl` | Radio port with 28 V on the pair |
| `flight_sensors` | ICM-42688-P, BMI088, LPS22DF, GPS and compass, CAN |
| `flight_starter` | Four DShot outputs and a receiver input, for the starter quad |

## Ports

| Connector | Use | Switch port | Power on the pair |
|---|---|---|---|
| J2 | Shared 4-in-1 ESC | 1 | No |
| J6 | Radio | 5 | 28 V, limited to 0.45 A |

J2 and J6 use JST GH 2-pin connectors. Only J6 carries power.

DJI video is external. Switch ports 2, 3, 4 and 6 and the second RMII interface are unused.

## Flying it on the starter quad

`J40` provides commercial DShot and `J41` takes an ExpressLRS receiver. The wiring below applies to the earlier 5-inch starter only. Review the [10-inch harness](../../docs/propulsion.md) separately. Use J2 instead of J40 for the future custom ESC. Keep commercial RC until the radio is qualified.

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

The board takes 9 to 25.2 V from the pack, tapped ahead of the 4-in-1 ESC. The PoDL eFuse needs about 15 V to turn on, so 3S and 4S cannot feed it directly. An LM5158 boost makes 28 V from any pack.

| Quantity | Value | Basis |
|---|---|---|
| 28 V rail | 28.3 V, 27.4 to 29.1 V | Reference and 1% resistor tolerance |
| Switching frequency | 435 kHz | RT = 49.9k |
| Turns on / off | 8.6 V / 7.9 V | UVLO divider, typical |
| Duty | 68% at 9 V, 12% at 25.2 V | Calculated |
| Switch peak current | 1.9 A at 9 V and 12 W | Minimum limit is 3.26 A |

- The radio eFuse stays off until firmware enables it. With the boost off, its output sits one diode drop below pack voltage.
- A second LC stage (about 30 kHz) filters the 28 V rail before it reaches the radio pair.
- USB runs the processor, switch and sensors. It does not power the PoDL port.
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
| Boost good, battery voltage | PE15, PC0 |
| LEDs | PD3 status, PD4 error |
| Starter ESC, TIM1 | PE9, PE11, PE13, PE14 for motors 1 to 4, PB1 current, PA8 telemetry (UART7) |
| Receiver, USART2 | PD5 TX, PD6 RX |

PC8 to PC12 and PD2 are free for an SD card logger.

## Check before layout

1. **LAN9374 datasheet.** The pinout and land pattern come from the public product brief and hardware checklist. The full datasheet needs a Microchip login. It is needed for the RMII mode strap values, the strap pulls on LED_2 (IBA_DIS) and SDO (SWITCH_EN), the 1.1 V current and the supply order. The four mode strap resistors are marked DNP until then. The 3.3 V and 1.1 V supplies start together.
2. **28 V boost loop.** The compensation is a hand calculation (about 3 kHz crossover at 9 V). Run TI's LM5158 calculator with the real inductor and capacitors.
3. **Boost noise on the radio pair.** This needs a measurement. Two radios can test the link first, but they use a bench supply, so that does not test this boost or the `podl_source` block.
4. **LAN9374 supply.** DigiKey showed 18 in stock and a 21 week lead time on 2026-12-26.
5. **GPS pin order** on J30, against the module you choose.
6. **Unused switch ports.** Verify termination and configuration for unused ports 2, 3, 4 and 6 and the second RMII interface before layout.
7. **Reverse battery.** There is no protection beyond the keyed connector and the fuse.
