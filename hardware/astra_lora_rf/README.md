# astra_lora_rf

The radio half of [astra_lora](../astra_lora/README.md): two LR2021 radios, their filters and four antenna jacks, on a 44 x 32 mm board that stacks on the main board. Everything about it is in that README.

- Open `astra_lora_rf.kicad_pro` in KiCad 10. It uses the symbols in `../astra_lora`.
- [astra_lora_rf_bom.csv](astra_lora_rf_bom.csv) is its parts list.
- `astra_lora_rf.kicad_pcb` is a starting point for the layout: the 44 x 32 mm outline and every part in a rough place, with nothing routed. `H1`, `H2` and `J11` are locked because they must line up with the main board. The parts around `U7` and `U407` sit at Semtech's positions. Everything else can move.
- `TP11` (3.3 V) and `TP12` (ground) power it on its own for tests.

**Status: draft schematic. KiCad's electrical checks pass. Nobody else has reviewed it, nothing has been built, and the board is not routed.**
