# Astra V0 verification and procurement gates

**Status:** all items below are open until documented as checked. Product pages were reviewed for selected component identities and published compatibility, not physical integration. This is a checklist for a recreational engineering platform, not flight authorization.

## Procurement and architecture

- [ ] Confirm all candidate SKUs, revisions, vendor authenticity, stock, shipping and current prices (especially DJI availability, standard BLITZ E55, and H7 controller).
- [ ] Review frame mounting drawings and physical clearances for the intended motors, props, flight controller, central ESC, battery, DJI camera, air unit and antennas.
- [ ] Obtain manufacturer documentation and confirm the intended motor/propeller combination is within published ratings; reject combinations with missing or incompatible data.
- [ ] Verify ESC revision and supported command protocol against the actual selected flight firmware. Review the [overlay](../mechanical/fit/esc-overlay.svg) and check [the E55 gates](propulsion.md) including all-channel thermal loading and the additional capacitor.
- [ ] Confirm iFlight Borg H7 firmware support, accessible independent motor outputs, receiver input, navigation interfaces and OSD support.
- [ ] Confirm Holybro M10 GPS connector option, electrical compatibility and firmware support.
- [ ] Select exact auxiliary regulator, power connectors, battery and auxiliary components after qualified electrical review.
- [ ] Verify the DJI air unit and goggles firmware compatibility against DJI's [official support page](https://www.dji.com/support/product/o4-air-unit).
- [ ] Check applicable FAA rules, airspace, registration, Remote ID and visual-observer requirements before flying FPV; consult [FAA recreational flyers guidance](https://www.faa.gov/uas/recreational_flyers).

## Before installation and operation

- [ ] Record datasheets, purchase links, exact SKU, receipt date and inspected condition for each assembly.
- [ ] Check the actual harnesses and board interfaces against their current manufacturer documentation. Never assume a connector is wired the same because it physically fits.
- [ ] Have the overall mechanical and electrical design reviewed; validate power and controls on a safe bench with props removed.
- [ ] Demonstrate appropriate failsafe behavior and verify control and video independently before operating.
- [ ] Use a suitable guarded fixture for any custom rotating propulsion tests; never fly unqualified custom propulsion.
- [ ] Obtain a safe operating location and follow applicable local rules.

## Existing-project integration issues

- [ ] Implement the [data-only radio link](ethernet.md) on the radio. Flight J6 is already data-only. Verify no DC injection, separate radio supply, USB isolation and link recovery before connecting revisions.

- [ ] Verify J40 DShot wiring against the exact E55 revision before an Astra Flight swap.
- [ ] Implement the custom 4-in-1 Ethernet endpoint and test shared-link failures. The CAN-FD board remains a bench reference.
- [ ] Record the DJI overlay interface decision before attempting an Astra flight board swap; current Rev 2 README does not specify a dedicated video overlay port.
- [ ] Keep Astra experimental radios, ESC hardware and flight code out of flight-critical use until they have satisfied independent reviews and validation.

Record pass/fail, evidence link, date and exact applicable hardware/software revisions for each closed check. Do not mark a candidate verified based solely on nominal specs.
