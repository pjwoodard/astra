# Astra Core: shared Ethernet and PoDL node, link test board

**Status: first draft (rev 0.1).** It passes KiCad's electrical rules check. Nobody has reviewed it, there is no layout, and nothing has been built.

`core_node.kicad_sch` is the block that every Astra module except the flight computer reuses: processor, 100BASE-T1 PHY and PoDL coupling. `core_supply.kicad_sch` is its 5 V and 3.3 V supply. The root sheet wraps both in a small board for proving the link before any module is laid out.

## How the test works
Build two identical boards and join them with one 2-wire cable.

- **Source end:** plug a 6S battery into `J2`. Its eFuse feeds the cable through the PoDL inductor.
- **Powered end:** no battery. It runs from the cable.
- **There is no role jumper.** Each eFuse turns on only when its own battery input is present, and it blocks reverse current.
- **Fit `JP1` on one board only.** It makes that end the 100BASE-T1 leader.
- **`J4`** takes a load resistor to bring the powered end up to the 3 W class 5 limit.

Pass when the link runs without errors for an hour at full load, with an ESC running from the same battery.

## Main parts
| Function | Part | Notes |
| :--- | :--- | :--- |
| Processor | `STM32H563RIT6` | Pins leave TIM1 and FDCAN1 free, so the ESC can reuse the block |
| PHY | `DP83TC812R-Q1` | RMII leader: the PHY supplies the 50 MHz clock from a 25 MHz crystal |
| PoDL inductor | `LPD5030-223` | Windings add for the data signal, about 88 uH |
| Source switch | `TPS26600PWP` | 0.40 A limit, automatic retry, current monitor to the processor |
| Supplies | `LMR36506R5RPER`, `LD39050PU33R` | Same parts as `astra_esc` |
| Cable connector | JST GH 2-pin, `SM02B-GHS-TB` | Pin 1 positive, pin 2 return |

## Pin map (STM32H563RIT6)
| Function | Pins |
| :--- | :--- |
| RMII | `PA1` clock, `PA5` TX_EN, `PA7` CRS_DV, `PB12` TXD0, `PB15` TXD1, `PC4` RXD0, `PC5` RXD1 |
| PHY management | `PA2` MDIO, `PC1` MDC, `PC6` reset, `PC7` interrupt |
| 1588 pulse output | `PB5` |
| Analog | `PC0` node supply, `PC2` PoDL rail, `PC3` source current |
| Source switch | `PC13` fault, `PB8` enable (open drain only, never drive high) |
| Debug | `PA13`, `PA14`, `PB3`, `PB6` TX, `PB7` RX, on the same STDC14 pinout as `astra_esc` |
| LED | `PC8` |

## Check before layout
1. **Footprints missing:** `FL1` (common-mode choke) and `L1` (PoDL inductor) have none yet. Confirm the winding pin numbers of `FL1` against the TDK drawing.
2. **Common-mode termination:** TI's figure puts it on the cable side of the DC-blocking capacitors. Here it is on the PHY side, because the PoDL voltage would otherwise drive about 12 mA through the two 1k resistors. Ask TI or confirm on the bench.
3. **PHY pad:** check the 4.1 mm exposed pad of the stock KiCad footprint against TI's drawing.
4. **Pin functions:** confirm the STM32 pin map in CubeMX.
5. **Input filter:** the corner is an estimate. Check it against the ESC switching frequency.
6. **Reverse battery:** only the keyed XT30 protects against it. The eFuse's own protection is off because its `RTN` pin is tied to ground.
7. **PHY supply:** DigiKey showed none of the `DP83TC812RRHARQ1` until June 2027 when checked on 2026-12-25.
8. **No isolation:** both ends share ground through the cable. The ESC still needs its isolated supply, which this board does not test.
