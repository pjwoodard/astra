# Astra Ethernet and radio power

## Target for the next board revision

Keep 100BASE-T1 on the flight computer. Supply peripherals separately. The quad has only one proposed powered Ethernet load, so the flight computer can omit the 28 V converter and line-power circuitry. A future larger aircraft can add a separate powered switch for multiple loads. The current KiCad files still implement the powered prototype.

| LAN9374 port | Flight connector | Role | Power source |
| --- | --- | --- | --- |
| 1 | J2 | One 100BASE-T1 link to the custom 4-in-1 | ESC battery input |
| 5 | J6 | One 100BASE-T1 link to the custom radio | Separate protected supply, voltage open |
| 2, 3, 4, 6 | None | Possible fixed-wing expansion | No power on Flight pairs |

Keep the existing processor RMII connection and the commercial DShot transition. Retain the LAN9374 for now. Unused PHYs are not accessible expansion ports until routed and qualified. No mezzanine connector has been selected. V0 uses commercial RC and is unaffected.

## Coordinated change

1. **Flight.** Convert J6 to a data-only port. Use J2 as a starting point for the line network. Review the coupling, common-mode termination, choke, ESD protection and 100 Ω differential path against the actual PHY requirements. Preserve J6 and the T5 pair. Do not simply delete the complete PoDL sheet.
2. **Power.** The Rev 2 netlist shows no other load on the +28V rail. Review removal of U1, L2, L3, D2, C9–C21, R1–R8, TP5, U401, C401–C403, R401–R404, R55, L301, C305, C306, D302 and NT301. Recheck shared input decoupling, filter damping and the 5 V buck before removing capacitors. Keep C5. Review BOOST_PG, RADIO_EN, RADIO_FLT_N and RADIO_IMON assignments. Preserve reusable blocks for other platforms.
3. **Radio.** The [Rev 3 radio](../hardware/astra_lora/README.md) currently draws aircraft power from J2. Replace the extraction network and define a separate, keyed input. Select the supply after checking voltage range, protection, inrush, transmit peaks, fault isolation, brownout recovery and USB backfeed. Decide where independent reset and fault monitoring belong. Do not assume the existing test points or flight 5 V rail are suitable.
4. **Acceptance.** Compare netlists, run ERC and PCB parity, update the fit gauge and measure both link ends for unintended line power. Test link start, loss and recovery across independent power cycles. Keep powered and data-only variants identified during the transition.

The 40 candidate footprints include about 451 mm² on the front and 131 mm² on the back in summed rectangular courtyard bounds, excluding NT301 from the area calculation. This is gross distributed area before replacement components. C5 remains 10.5 mm high, so retain the 52 mm board and existing height reservation for now.
