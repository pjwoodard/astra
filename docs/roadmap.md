# Astra — Ship of Theseus roadmap

**Goal:** a modular recreational 10-inch FPV quad, replacing purchased assemblies with Astra-designed assemblies while retaining the DJI FPV ecosystem. This is a proposed sequencing plan, not a statement of component readiness.

| Milestone | Deliverable | Review gate |
| --- | --- | --- |
| V0 | COTS reference build and ground equipment | Confirm BOM compatibility, document baseline and safe operating setup |
| V1 | Integrated distribution and harness validation | Check the [E55](propulsion.md), extra capacitor, auxiliary supplies and connector ratings on the bench |
| V2 | Astra flight controller | Schematic/layout review, mechanical fit, isolated sensor and interface validation |
| V3 | Custom flight firmware | Simulation, repeatable tests, independent review before flight |
| V4 | Astra 4-in-1 with integrated distribution and one 100BASE-T1 endpoint | Verify all four channels and shared link fault handling on a guarded bench |
| V5 | Custom navigation/sensor carrier | Calibrated sensor checks and comparison with reference module |
| V6 | Custom RC hardware and software | Bench/regulatory review and independent safety validation; keep commercial RC until approved |
| V7 | Custom frame | CAD, material and structural review |
| V8 | Custom motors | Independent mechanical/electrical qualification on guarded test fixtures |
| V9 | Custom propellers | Materials and structural qualification; no unqualified rotating parts in flight |
| V10 | Custom battery assembly/monitoring | Use approved commercial cells; qualified pack assembly and safety review |
| V11 | Integrated custom recreational quad | Repeat the baseline acceptance review; document remaining commercial parts |

## Working rules

- One subsystem change at a time; keep the previous known-good commercial part for rollback.
- Log part revision, software revision, configuration, mass and measured behavior for each milestone.
- Keep DJI camera, VTX and goggles as permanent COTS assemblies.
- Define scratch-built as designing and assembling the functional subsystems; commodity materials and components are exempt.
- Keep this 10-inch reference build separate from the 5-inch starter design until a deliberate decision is recorded.
- Do not treat the experimental RF, motor controller or flight-computer designs as flight-ready merely because they exist in the repository.

The next action is to close the open checks in [verification](verification.md), then freeze the [V0 BOM](../bom/v0-cots.csv).
