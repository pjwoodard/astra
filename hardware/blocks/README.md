# Shared blocks

Circuits that several Astra boards use, drawn once. Each board places them as hierarchical sheets that point to these files. Edit a block here and every board that uses it changes.

**Status: draft. KiCad's electrical checks pass on all three boards. Nobody else has reviewed them and nothing has been built.**

| Block | What it does | Used by |
|---|---|---|
| `mcu_stm32h563` | STM32H563RIT6 with its clock, supplies, status LED and debug connector. The Ethernet pins have fixed names and every other free pin comes out under its port name | `astra_core`, `astra_radio` |
| `t1_phy` | DP83TC812 Ethernet PHY with its straps, clock and supplies | `astra_core`, `astra_radio` |
| `podl_line` | Choke, DC blocking, termination, PoDL inductor, ESD part and TVS. The same circuit serves the feeding and the powered end | `astra_core`, `astra_radio`, `astra_flight` twice |
| `podl_source` | 28 V switch, limited to 0.45 A, with a fault output and a current monitor | `astra_core`, `astra_flight` twice |

The four ESC ports on the flight computer are not a block. They carry no power and use a different termination.

## Adding a block to a board

1. In the board's schematic, add a hierarchical sheet with the file `../blocks/<block>.kicad_sch`, then import its sheet pins.
2. Add `astra_blocks.kicad_sym` to the board's symbol libraries and `Astra_Blocks.pretty` to its footprint libraries. Name them `astra_blocks` and `Astra_Blocks`.
3. Supply `+3V3` and `GND`. The blocks use those power symbols directly.
4. Put no-connect flags on the processor pins you leave unused.

## Part numbers

| Block | Numbers |
|---|---|
| `mcu_stm32h563` | 101 up |
| `t1_phy` | 201 up |
| `podl_line` | 301 up, second copy 501 up |
| `podl_source` | 401 up, second copy 601 up |

So U201 is the Ethernet PHY on every board that has one. If you re-annotate a board, leave these numbers alone.

## Changing a block

- Run the electrical checks on every board in the table, not only the one you have open.
- A finished layout does not follow by itself. Run "Update PCB from Schematic" on each board.
- After renaming or removing a sheet pin, update the sheet symbol on each board.
