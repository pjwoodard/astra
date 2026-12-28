# How we draw schematics

Follow this for every new or reworked sheet. The model is [`astra_lora_rf/lr2021_core.kicad_sch`](astra_lora_rf/lr2021_core.kicad_sch).

1. **Put the chip in the middle and draw each part beside the pin it serves.** Join them with wires. The sheet should show how the board will be placed.
2. **Use a name instead of a wire only when the wire would hurt:** between sheets, for power and ground, or for a long bus.
3. **Let signals run left to right.** Inputs and control on the left, outputs on the right, ground pointing down where it fits.
4. **Show where the circuit came from.** Blue box: copied from a maker's board. Green: from a datasheet. Orange: our own choice. Do not overlap boxes, because KiCad may draw either one on top. Name the board or the datasheet figure in a legend, and list the maker's part numbers beside ours.
5. **Keep it readable.** No text on symbols or wires. Use the smallest paper that fits, because the sheet then shows larger on screen. Notes are at least 1.4 mm high on A4 and 1.6 mm on A3.
6. **Keep notes short.** Say what someone placing or testing the board must know.

When you redraw a sheet, keep part numbers, values, footprints and net names the same. Compare the exported netlist before and after, and put any circuit change in its own commit.
