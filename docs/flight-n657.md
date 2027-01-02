# Astra Flight • STM32N657 feasibility

**Decision proposed for Rev A, 2027-01-01.** Prototype the STM32N657X0H3Q on the STM32N6570-DK and in a layout trial. Keep the H753 schematic as the baseline until the tests below pass. The N657 is a plausible way to combine deterministic control with one modest camera workload on our custom board. A second board with an independent processor is still preferable for heavy perception or failure isolation.

Scope is the 10-inch quad at [07e2506](https://github.com/pjwoodard/astra/tree/07e250619cd8f645cbe1b442fe0723f3b4efbeaf). All flight software is ours. Keep the commercial DShot ESC, CRSF, GNSS/compass and DJI FPV system for first flights. Retain J2 and J6 data-only 100BASE-T1, a separately powered radio, integrated ESC power distribution and the 52 mm Flight outline. No PCB, pinout or BOM release is implied.

## What changes the decision

| Candidate | Best use | Constraint on Astra |
|---|---|---|
| [STM32H753VI](https://www.st.com/en/microcontrollers-microprocessors/stm32h753vi.html) | Lowest redesign cost for flight control, 480 MHz M7, internal flash | 1 MB RAM, no native CSI-2 or NPU |
| [i.MX RT1170](https://www.nxp.com/products/i.MX-RT1170) | Separate control work across M7 and M4, camera capture | 2 MB on-chip RAM, no comparable NPU, new MCU ecosystem |
| **[STM32N657X0H3Q](https://www.st.com/en/microcontrollers-microprocessors/stm32n657x0.html)** | Single-board embedded vision with a two-lane camera, ISP and 600 GOPS peak accelerator | One CPU, external boot, power sequencing, high-speed layout and contention |
| H753 plus [VOXL 2 Mini](https://docs.modalai.com/voxl2-mini-feature-matrix/) | Linux-class workloads and independent camera processing | 42 mm square module requires separate volume, cooling and [3.8 V supply](https://docs.modalai.com/voxl2-mini-power/). Current center stack has 1.9 mm spare |

Astra's intended first vision workload for this study is a single camera with a 320 × 320 quantized detector or visual landing aid at 15 updates/s while flying. This is a proposed benchmark. Stereo SLAM, dense depth, simultaneous high-resolution detectors and operation without independent flight control after an MCU failure have no feasibility claim here. Custom firmware can use the ST boot formats and generated inference runtime without adopting an autopilot stack. If the whole toolchain must also be independently implemented, reassess NPU integration first.

## Pin assignment study

[Candidate signal-to-ball CSV](n657-pins.csv) covers 117 unique package balls. This is a signal reservation list. The remaining balls include supplies, grounds, special pins and unused pins. See DS14791 tables 18 and alternate functions. I compared the candidate mux functions to the package pin descriptions and checked ball uniqueness. The eight planned GPIO interrupts occupy different EXTI line numbers. Numeric AF selectors, DMA requests, privilege attribution, boot defaults, drive strength and simultaneous peripheral operation still need a CubeMX and firmware check.

| Path | Candidate selection | Integration check |
|---|---|---|
| LAN9374 | PF7 and PF10–15 RMII, PH5 MDC, PD12 MDIO, SPI4, PG13 TIM4_CH1 capture | One 50 MHz reference driver. Confirm LAN9374 strap values, reset and I/O voltage. Preserve the PPS input direction only after verifying switch configuration |
| Sensors | SPI1 ICM-42688-P, SPI2 BMI088 with separate chip selects and IRQs, I2C2 LPS22DF | Keep the two sensor buses independent. Timestamp samples in the acquisition path |
| Actuation | TIM1 CH1–4 PE9/11/13/14, UART7 RX, ADC1 INP4 | Verify timer burst DMA, motor order, telemetry levels, disarmed states during reset and ESC current scaling |
| Navigation and RC | USART3 GNSS, I2C4 compass, UART8 CRSF | Keep CRSF away from ROM download UARTs. A separate GNSS PPS wire is not in J30 |
| Service | FDCAN1, OTG1, SWD/SWO, UART4 | Isolate UART4 from external traffic during recovery. PA12 reserved for conditioned VBUS indication. Check OTG1 sensing and tuning separately |
| Vision | Dedicated CSI pins, I2C1 and controls following UM3300 table 19 | Reserve PC8 and PD2 for the camera. Keep module IRQs separate from Flight IMUs |

The switch still needs its full timing and strap information. The DK uses RGMII, so it cannot prove Astra RMII. DS14791 table 122 gives 2 ns receive setup and 1.5 ns hold for RXD. Budget both directions with reference clock skew, series resistors and trace delay. Check link establishment across resets with actual hardware and independent endpoints. Confirm whether the LAN9374 reset is held through both rail ramps. No PoDL or raw camera stream on the pair.

## Compute, clocks and storage

Start at 600 MHz. Treat 800 MHz as VOS-high CPU overdrive and qualify it under heat and simultaneous traffic. Follow the DK 48 MHz HSE approach, confirm crystal loading, PLL input and ROM USB recovery. Reserve PC14/15 for optional LSE. Keep independent watchdog timing on LSI. Give camera, memory, Ethernet and motor timers explicit clocks and verify them after switching performance modes.

- Put critical code and data in the 64 KiB ITCM and 128 KiB DTCM within their capacity. Map DMA buffers to accessible SRAM with explicit cache ownership. Plan around bank accessibility within the 4.2 MB on-chip SRAM. Keep control code, state, ISR vectors and stacks independent of external memory during flight.
- Mirror the DK's 1.8 V 1-Gbit (128 MiB) octal NOR on XSPIM P2, PN0–6 and PN8–11. ROM uses XSPI1 routed to P2 for serial NOR. Distinguish controller number from physical port. Load an ST-format first-stage bootloader, set up power, clocks and memory, validate the application and copy the real-time image internally. Reserve recovery, A/B firmware, model and redundant settings regions. Prove interrupted-update rollback and USB/UART recovery before production provisioning. Expose BOOT0, PA6 BOOT1, PG10 BOOTFAIL, NRST and SWD. Check OTP124 and voltage selection before any irreversible settings.
- Use 1.8 V 256-Mbit (32 MiB) x16 PSRAM on P1, PO0/2/3/4 and PP0–15. Use it for frames, scratch and optional burst logs. It is volatile. No continuous writes to boot NOR during flight. A persistent flight recorder remains a separate requirement.
- Procurement starting points are the Macronix MX66UW1G45G family and AP Memory APS256XXN x16 variant. Confirm exact ordering codes, package, reset wiring, boot compatibility and DQS timing against the actual DK revision before assigning footprints. A similarly named x8 device is not interchangeable. At 200 MHz DDR the raw ceilings are 400 MB/s and 800 MB/s respectively. Start slower, then measure throughput, refresh stalls and timing margins across temperature. Apply ES0620 §2.4 by silicon revision, especially DQS wrap boundaries, read corruption, refresh and deadlock cases.

## Vision path and software acceptance

Keep DJI O4 Pro for pilot video. No supported onboard raw feed is assumed. Start with the DK's MB1854 camera via the 22-pin CN14 interface. Check cable contact orientation, module supply on pin 22, I/O levels and regulator enable before applying power. Reserve a switched camera supply. Choose the airborne sensor after measuring rolling-shutter distortion, vibration and low-light performance. A global-shutter replacement needs its own ISP and driver validation.

| Example | Calculated traffic or storage |
|---|---|
| 1280 × 720 RAW10 at 30 fps | 276.48 Mbit/s active payload, 138.24 Mbit/s per lane before protocol overhead |
| Same image at RGB565 | 1.76 MiB per frame, 5.27 MiB triple buffered |
| RGB565 frame write plus one full read at 30 fps | 110.59 MB/s before inference, cache traffic or copies |
| 320 × 320 RGB888 model input | 300 KiB per frame, 600 KiB double buffered |

The CSI receiver supports up to 2.5 Gbit/s per lane. Verify the actual sensor clock and blanking. Use ISP crop/scale into smaller buffers to avoid unnecessary copies. Compile the intended model with ST Edge AI, inspect unsupported operators, memory placement and CPU fallbacks. Check numerical accuracy after quantization. Peak GOPS cannot predict end-to-end latency.

Proposed stress test with propellers removed: run our 1 kHz control loop and sensor acquisition with DShot DMA, both Ethernet links, cold-cache traffic and image inference for 30 minutes (1.8 million periods). Measure with cycle counters and a GPIO trace. Target zero missed deadlines, worst observed control completion under 700 µs, and at least 15 fresh results/s with p99 exposure-to-result latency below 100 ms. These are provisional acceptance criteria. Test camera unplug, stale frames, accelerator timeout, PSRAM stress and thermal throttling. Drop stale frames first. Demonstrate continued manual stabilization with vision disabled. A fabric deadlock can still stop both workloads. Provide hardware-safe motor outputs and independent watchdog recovery. No finite bench run establishes worst-case timing.

## Electrical feasibility

The H753 supplies cannot be reused unchanged. Proposed starting point is AN5967 figure 6 with the integrated SMPS on the Q package. Confirm the exact pin straps and all supply pins from the latest ST design files.

| Domain | Plan |
|---|---|
| Main | 3.3 V VDD and VBAT if no backup cell, coordinated 1.8 V VDDA18AON. Keep the main group independent of PWR_ON |
| Memory | 1.8 V VDDIO2 for RAM and VDDIO3 for NOR with matching device supplies. Use 3.3 V I/O elsewhere where required, including VDDIO4 for camera controls if compatible. Follow AN5967 and DS14791 voltage settings for each bank |
| Auxiliary | Enable the auxiliary regulator from PWR_ON. Supply VDDSMPS and VDDA18PMU at 1.8 V. Provide filtered PLL, CSI, ADC and USB analog supplies, 3.3 V USB supply, correct PDR_ON bias and reference decoupling |
| Core | 0.81 V nominal or 0.89 V high via internal SMPS. Tie camera core VDDCSI to VDDCORE when using CSI. Keep LAN9374 1.1 V separate |

**Order matters.** AN5967 §3.5 constrains the rising AON threshold to within 250 µs after VDD and limits AON overshoot relative to VDD. Establish main rails first. Release auxiliary supplies on PWR_ON. On shutdown actively discharge auxiliary rails below 0.6 V before losing main rails. Design early loss detection, discharge paths and hold-up for abrupt battery removal, USB removal and source transitions. Size hold-up from measured load, discharge time and permitted droop. Scope all three cases. Avoid back-power through serial, debug and camera pins.

AN5967 specifies a 1 µH internal converter inductor with saturation above 3 A and DCR below 60 mΩ, a 2 Ω / 2.2 nF network, four 15 µF capacitors and additional local bypassing. Reserve these before routing. Use ST's actual connections and per-pin capacitor counts. Verify effective capacitance at bias and temperature.

**Analog redesign.** Current R15/R16 gives 25.2 × 10/110 = 2.29 V. With a 1.8 V reference, full scale would occur at 19.8 V. A candidate 300 kΩ / 10 kΩ yields 0.813 V at 25.2 V and 1.465 V at 45.4 V. The latter is an illustrative transient, not a maximum post-filter voltage. With C33 = 100 nF the pole is about 164 Hz. Check resistor voltage rating, acquisition time, leakage, injection with rails off and pack measurement accuracy. Also rescale ESC current, check USB sense thresholds and protect every externally driven I/O. Never apply a 5 V UART directly.

### Screening budget, not a load specification

AN6000 puts worst running core power on the order of 1.5 W. At 0.89 V this represents 1.69 A. The integrated converter has a 2.2 A output limit in DS14791. At assumed 85% efficiency, 1.5 W from the core requires about 0.98 A at 1.8 V just for that converter. Separate the main AON and switched 1.8 V loads for sequencing. The following deliberately tests a demanding simultaneous load, without claiming measured device currents.

| Assumption | Output power |
|---|---:|
| 1.8 V loads including internal converter input, both memories and analog, 1.50 A aggregate | 2.70 W |
| 3.3 V loads including switch I/O, sensors, CPU I/O and camera, 0.65 A | 2.145 W |
| LAN9374 1.1 V, 0.90 A provisional | 0.99 W |
| External GNSS, RC and CAN budget, 0.45 A at 5 V | 2.25 W |

At 88% assumed downstream efficiency and 5 V, (2.70 + 2.145 + 0.99) / (5 × 0.88) + 0.45 = **1.78 A**. At 4.6 V and constant peripheral current this reaches 1.89 A. The 2 A U2 has little room for inrush, tolerance or peak CAN loads in this scenario. A 25% allowance gives 2.22 A at 5 V. Evaluate a 3 A class primary converter and revise the connector, fuse, magnetics and thermal design as a system. Recalculate with measured load data before selecting one. At 90% primary efficiency and 9 V the 5 V scenario draws about 1.10 A from the pack.

Resolve the existing Schottky drop for GPS and isolate external loads from USB. Default USB to a limited debug profile with camera and nonessential loads off. Check whether the switch can be safely held off without I/O injection. Do not count on a laptop to supply the full test load. Check startup and stability of the remaining TPS62A02 outputs with the final decoupling network.

**Thermal check.** DS14791 table 140 gives 30.4 °C/W junction-to-ambient for VFBGA264 under its test conditions. An illustrative sustained 2 W total package dissipation implies a 61 °C rise, roughly 111 °C junction at 50 °C local ambient. This is a screening estimate. Peak core power alone does not predict sustained die temperature. Measure stationary heat soak with the enclosure, ESC, VTX and switch warm. Log junction temperature, IMU bias and regulator temperatures with and without airflow. Reduce inference duty cycle before allowing any timing degradation.

## Board fit and JLCPCB

![Proposed N657 keepouts over existing bottom courtyards](n657-fit.svg)

The current 207-footprint KiCad draft has 107 front and 100 back placements. Summed rectangular courtyard bounds are about 1400 and 847 mm² respectively on 2704 mm² per side. These sums cannot establish routability. U10 and U20 occupy coincident 17.4 mm square bounds on opposite sides. U10's exposed-pad via field and local bypassing compete with the new MCU.

For this trial, remove U20 only. In KiCad mm coordinates the board runs from 56.5 to 108.5 along both axes. Reserve 8 mm squares at each combination of 67.25 and 97.75 for mounting. Intersect axis-aligned bounds of transformed B.CrtYd geometry with each trial rectangle. No additional margin was added. The dimensions reserve space and are not verified footprints.

| Reservation | X range | Y range | Existing bottom items to move |
|---|---|---|---|
| MCU 16 × 16 | 73–89 | 74.5–90.5 | C72, C67, C63 |
| PSRAM 10 × 10 | 90–100 | 72–82 | R25, R35 |
| NOR 10 × 10 | 90–100 | 83–93 | R29, FB6 |
| FFC 6 × 16 | 57–63 | 79.5–95.5 | None in 2D |

Keep the port N/O/P ball edge facing the memories. Try shifting U10 before committing the MCU escape. Relocate bypasses close to their pins. The FFC has only 0.25 mm to a mounting reservation. Check its latch, stiffener, cable bend and frame opening. Verify the [stack study](../mechanical/fit/README.md) again with the populated 3D models. Preserve the 4 mm underside and 10.5 mm upper component envelopes. The trial excludes the new converters, their passives, clearance rules, copper, thermal paths and connectors in use.

### Manufacturing and routing trial

- Use Standard double-sided assembly. [JLCPCB C42418080](https://jlcpcb.com/partdetail/STMicroelectronics-STM32N657X0H3Q/C42418080) is a catalog listing only. Confirm sourcing for all three BGAs, moisture handling and inspection before release. Request X-ray review and retain the images.
- DS14791 table 139 recommends 0.400 mm lands and stencil openings, 0.470 mm mask openings and a 0.100 mm stencil for this 0.8 mm pitch. A 0.40 mm inter-land gap leaves 0.10 mm nominal spare after a single 0.10 mm trace with 0.10 mm clearance each side. A centered 0.40 mm via land leaves 0.166 mm edge clearance to adjacent BGA copper on the diagonal. These local checks do not prove an escape. Confirm drill, annular rings, mask rules and plane antipads in the selected process.
- Start with 1.6 mm eight-layer ENIG and compare to the manufacturer's impedance stack. Proposed L1–8 roles are signal, ground, signal, power, power, signal, ground, signal. Keep L3 and L6 closely referenced to ground. Avoid split crossings. Budget grounded stitching vias at layer changes. Get stack-specific widths for 100 Ω CSI and T1 and 90 Ω USB differential pairs.
- Route a real trial of all supply fanout, both memory buses, HSE, CSI, USB and RMII before full placement. Use short point-to-point XSPI groups with DQS and clock matching from the device timing budgets. Verify read and write margins over voltage and temperature. Start with conventional vias, use filled and capped via-in-pad if needed. Compare ten layers or HDI if the via field blocks returns or bypasses. Require clean DRC and fabricator DFM before order.

## Decision gates

1. **DK first.** Boot our own image and verify blank-board recovery with peripherals attached. Run memory and concurrent inference tests above. Record model, firmware, current, temperature, latency distributions and any resets.
2. **Electrical trial.** Complete CubeMX/AF and DMA review. Verify LAN9374 documentation, both clock paths, memory variants and worst-case loads. Demonstrate power sequencing including abrupt loss. Check the ADC range and disarmed motor states before connecting ESC hardware.
3. **Fit trial.** Close the escape, thermal and assembly checks. If the current board cannot accommodate the camera safely, prototype a separate vision computer while retaining the H753 flight baseline. If the N657 meets the control deadlines only with reduced vision rate, decide against the actual target workload.
4. **Release.** Only then replace the flight schematic and synchronize the PCB. Manufacture a small bring-up run with rail isolation links, accessible reset, boot, UART and test points. Validate flight control without the vision workload before enabling it.

## Primary references

- [ST DS14791](https://www.st.com/resource/en/datasheet/stm32n657x0.pdf) for pin assignments, supply limits, RMII timing, ADC, CSI, package and thermal data.
- [ST AN5967](https://www.st.com/resource/en/application_note/an5967-getting-started-with-hardware-development-for-stm32n6-mcus-stmicroelectronics.pdf) and [AN6000](https://www.st.com/resource/en/application_note/an6000-how-to-build-the-discrete-power-supply-for-stm32n6-mcus-stmicroelectronics.pdf) for sequencing, decoupling and core estimates.
- [ST UM3300](https://www.st.com/resource/en/user_manual/um3300-discovery-kit-with-stm32n657x0-mcu-stmicroelectronics.pdf) for reference memory, clock and camera interfaces. [UM3234](https://www.st.com/resource/en/user_manual/um3234-how-to-proceed-with-boot-rom-on-stm32n6-mcus-stmicroelectronics.pdf) for ROM mapping and recovery. [ES0620](https://www.st.com/resource/en/errata_sheet/es0620-stm32n6xxxx-device-errata-stmicroelectronics.pdf) for silicon limitations.
- [Microchip LAN9374 checklist](https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DesignChecklist/LAN9374-Hardware-Design-Checklist-DS00005591.pdf), [JLCPCB fabrication](https://jlcpcb.com/capabilities/pcb-capabilities) and [assembly](https://jlcpcb.com/capabilities/pcb-assembly-capabilities).
