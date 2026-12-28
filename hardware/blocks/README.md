# Shared blocks

Circuits that several Astra boards use, drawn once. Each board places them as hierarchical sheets that point to these files. Edit a block here and every board that uses it changes.

**Status: draft. KiCad's electrical checks pass on all three boards. Nobody else has reviewed them and nothing has been built.**

| Block | What it does | Used by |
|---|---|---|
| `mcu_stm32h563` | STM32H563RIT6 with its clock, supplies, status LED and debug connector. The Ethernet pins have fixed names and every other free pin comes out under its port name | `astra_radio` |
| `mcu_stm32f407` | The same job with an STM32F407VET6, which is far easier to buy. Debug is on Tag-Connect pads | `astra_lora` |
| `t1_phy` | DP83TC814 Ethernet PHY with its straps, clock and supplies | `astra_radio` |
| `t1_phy_tja1101` | The same job with an NXP TJA1101B, which is far easier to buy. Same sheet pins as `t1_phy` | `astra_lora` |
| `podl_line` | Choke, DC blocking, termination, PoDL inductor, ESD part and TVS. The same circuit serves the feeding and the powered end | `astra_radio`, `astra_lora`, `astra_flight` twice |
| `podl_source` | 28 V switch, limited to 0.45 A, with a fault output and a current monitor | `astra_flight` twice |

The four ESC ports on the flight computer are not a block. They carry no power and use a different termination.

## Adding a block to a board

1. In the board's schematic, add a hierarchical sheet with the file `../blocks/<block>.kicad_sch`, then import its sheet pins.
2. Add `astra_blocks.kicad_sym` to the board's symbol libraries and `Astra_Blocks.pretty` to its footprint libraries. Name them `astra_blocks` and `Astra_Blocks`.
3. Supply `+3V3` and `GND`. The blocks use those power symbols directly.
4. Put no-connect flags on the processor pins you leave unused.

## Part numbers

| Block | Numbers |
|---|---|
| `mcu_stm32h563`, `mcu_stm32f407` | 101 up |
| `t1_phy`, `t1_phy_tja1101` | 201 up |
| `podl_line` | 301 up, second copy 501 up |
| `podl_source` | 401 up, second copy 601 up |

So U201 is the Ethernet PHY on every board that has one. If you re-annotate a board, leave these numbers alone.

## Changing a block

- Run the electrical checks on every board in the table, not only the one you have open.
- A finished layout does not follow by itself. Run "Update PCB from Schematic" on each board.
- After renaming or removing a sheet pin, update the sheet symbol on each board.

## Part numbers to buy

The parts in the processor, Ethernet and `podl_line` blocks carry exact part numbers in the `MPN` and `Manufacturer` fields. `podl_source` does not yet.

`D302` in `podl_line` must be the bidirectional `SMAJ30CA`. A plain `SMAJ30A` would be fitted backwards and short the 28 V.

## PoDL current

The radio needs about 0.09 A from the 28 V link while sending video (estimated). The parts allow more:

- **`podl_source` limit:** 0.45 A nominal, about 0.41 to 0.49 A with tolerance (estimated between the datasheet's 0.1 A and 1 A points).
- **`LPD5030-223`:** loses 10% of its inductance at 0.445 A per cable and 30% at 0.49 A. Its heating limit is 0.70 A.
- **JST GH contacts:** 1 A.

## Ethernet termination
TI's PoDL reference design [TIDA-020060](https://www.ti.com/tool/TIDA-020060) puts the common-mode termination on the cable side of the DC-blocking capacitors, with two 1k resistors into one shared 4.7 nF capacitor. On a 25.2 V rail that pair of resistors draws 12.6 mA continuously and each one dissipates 0.16 W.

The `podl_line` block keeps TI's position but gives each 1k resistor its own 2.2 nF C0G capacitor, so no DC flows. By calculation the common-mode impedance matches TI's within 2% from 100 kHz to 66 MHz. TI's 100k bleed resistor is left out because the PoDL inductor already ties the pair to the supply. This is our change, not a published circuit, so confirm it on the bench.

## PHY sourcing
Checked 2026-12-26. Stock moves, and some of these pages were stored copies, so look again before ordering.

| Part | Where | Stock |
| :--- | :--- | :--- |
| `DP83TC812RRHARQ1` | LCSC / JLCPCB `C3225810` | 374 / 220 |
| `DP83TC814SRHARQ1` | Mouser, as listed by Findchips | 474 |
| `DP83TC814SRHARQ1` | DigiKey | 0, with 2,407 expected 2026-12-28 |

TI lists the `DP83TC814` as pin-for-pin compatible. It drops only the TC-10 sleep and wake feature, which we don't use. The block now uses it, because it is the one US distributors stock. Its pins 8 and 10 must float, so `R204` (WAKE) and `R205` (INH) are marked do-not-fit. Fit both if you use a `DP83TC812R`. The RMII leader straps are the same.

### The easier parts

`mcu_stm32f407` and `t1_phy_tja1101` were drawn for `astra_lora` because the STM32H563 and DP83TC814 are hard to buy. Seen on 2026-12-26 and 27, some on stored pages:

| Part | Stock |
| :--- | :--- |
| `STM32F407VET6` | Newark 11,472, Mouser 2,282, JLCPCB 657 |
| `TJA1101BHN/0Z` | Mouser 4,482, NXP direct 6,973, Avnet 32,000 (4,000 minimum) |

`t1_phy_tja1101` can replace `t1_phy` on another board without changing its sheet pins. The firmware driver differs, and the link LED goes away because the chip has no LED pin. The processors differ more: `mcu_stm32f407` offers PB9, PB10 and PB15 where `mcu_stm32h563` offers PB2, PB4 and PB13, and it is slower.

## Check before layout

1. **Pin functions:** confirm the STM32H563 and STM32F407 pin maps in CubeMX.
2. **Choke:** TI says to keep all metal out from under `FL301`.
3. **Footprints:** `Astra_Blocks.pretty` was drawn from the TDK and Coilcraft land patterns. Compare `FL301` and `L301` with the real parts before ordering boards.
