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

## Ethernet termination
TI's PoDL reference design [TIDA-020060](https://www.ti.com/tool/TIDA-020060) puts the common-mode termination on the cable side of the DC-blocking capacitors, with two 1k resistors into one shared 4.7 nF capacitor. On a 25.2 V rail that pair of resistors draws 12.6 mA continuously and each one dissipates 0.16 W.

This board keeps TI's position but gives each 1k resistor its own 2.2 nF C0G capacitor, so no DC flows. By calculation the common-mode impedance matches TI's within 2% from 100 kHz to 66 MHz. TI's 100k bleed resistor is left out because the PoDL inductor already ties the pair to the supply. This is our change, not a published circuit, so confirm it on the bench.

## PHY sourcing
Checked 2026-12-26. Stock moves, and some of these pages were stored copies, so look again before ordering.

| Part | Where | Stock |
| :--- | :--- | :--- |
| `DP83TC812RRHARQ1` | LCSC / JLCPCB `C3225810` | 374 / 220 |
| `DP83TC814SRHARQ1` | Mouser, as listed by Findchips | 474 |
| `DP83TC814SRHARQ1` | DigiKey | 0, with 2,407 expected 2026-12-28 |

TI lists the `DP83TC814` as pin-for-pin compatible. It drops only the TC-10 sleep and wake feature, which we don't use. Its pins 8 and 10 must float, so leave off `R8` (WAKE) and `R9` (INH) when fitting it. The RMII leader straps are the same.

## Check before layout
1. **Pin functions:** confirm the STM32 pin map in CubeMX.
2. **Input filter:** the corner is an estimate. Check it against the ESC switching frequency.
3. **Reverse battery:** only the keyed XT30 protects against it. The eFuse's own protection is off because its `RTN` pin is tied to ground.
4. **Choke layout:** TI says to keep all metal out from under `FL1`.
5. **No isolation:** both ends share ground through the cable. The ESC still needs its isolated supply, which this board does not test.

`Astra_Core.pretty` holds the footprints for `FL1` and `L1`, drawn from the TDK and Coilcraft land patterns. Compare them with the real parts before ordering boards.
