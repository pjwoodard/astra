# Astra Quad - Stage 1 Rev 1 Single-Channel 6S FOC ESC

## Architecture Summary
- **MCU:** `STM32G431CBU6` (UFQFPN-48, 7×7 mm, 170 MHz Cortex-M4F + CORDIC + FDCAN + USB FS)
- **Gate Driver:** `L9908TR` (TQFP-48, AEC-Q100, 4.5–75 V, 3× integrated current sense monitors)
- **Power Stage:** 6× `BSC014N04LS` (40 V, <2 mΩ N-channel MOSFETs) + 3× `0.5 mΩ` (2512, 3 W) shunts
- **6S Input & Protection:** Heavy 60 A solder pads (`J4`) + `SMDJ28A` TVS + `470 µF / 35 V` low-ESR bulk electrolytic + 4× `10 µF / 50 V` X7R 1206 MLCCs
- **Power Tree:** `LMR36506M5` (65 V Buck → `+5V` for L9908 VDD) + `MBR0520L` Schottky diode-OR (`+5V` & `VBUS_USB`) → `LD39050PU33R` (`+3V3` for MCU, CAN-FD transceiver & L9908 VIO — allows bench USB-C power without 6S battery)
- **Communications & Debug:**
  - **CAN-FD (5 Mbps):** `FDCAN1` (`PB8`/`PB9`) → TI `TCAN330G` (boot-safe `SHDN` pull-up on `PB7` keeps `RXD` Hi-Z at reset so `PB8-BOOT0` is always pulled LOW by `R3`) + selectable `120 Ω` termination (`R4` + `JP1`) + `PESD2CANFD24V-T` (5.2 pF) ESD → DroneCAN 4-pin JST-GH (`J3`, Pin 1 `+5V` NC on ESC)
  - **USB-C 2.0 FS:** `PA11`/`PA12` → `USBLC6-2SC6` ESD + dual `5.1 kΩ` CC1/CC2 pull-downs → 16-pin USB-C (`J5`, GCT `USB4105-GF-A`)
  - **Debug:** 14-pin `STDC14` (`J2`, 1.27 mm) with SWD (`PA13`/`PA14`), `NRST` (`PG10`), and `USART3` Virtual COM Port (`PB10`/`PB11`)
- **Board Stackup:** 4-layer, 2 oz copper (`0.07 mm` per layer), `64 × 52 mm` Rev-1 single-sided flat-bottom SMD bench layout, unified `GND` (`In1.Cu` solid `GND`, `In2.Cu` split `+VBAT` / `+3V3`)

## Pin Mapping: STM32G431CBU6 (UFQFPN-48)
| Function | STM32G431CBU6 Pin | Target / Peripheral | Notes |
| :--- | :--- | :--- | :--- |
| `PWM_INH1` (HS Ph1) | `PA8` (30) `TIM1_CH1` | `L9908 INH1` (44) | Active-HIGH PWM (AF6) |
| `PWM_INH2` (HS Ph2) | `PA9` (31) `TIM1_CH2` | `L9908 INH2` (43) | Active-HIGH PWM (AF6) |
| `PWM_INH3` (HS Ph3) | `PA10` (32) `TIM1_CH3` | `L9908 INH3` (42) | Active-HIGH PWM (AF6) |
| `PWM_INL1` (LS Ph1) | `PB13` (26) `TIM1_CH1N` | `L9908 INL1` (47) | Complementary `TIM1` (AF6), hw dead-time |
| `PWM_INL2` (LS Ph2) | `PB14` (27) `TIM1_CH2N` | `L9908 INL2` (46) | Complementary `TIM1` (AF6), hw dead-time |
| `PWM_INL3` (LS Ph3) | `PB15` (28) `TIM1_CH3N` | `L9908 INL3` (45) | Complementary `TIM1` (AF4), hw dead-time |
| `SPI1_NCS` | `PA4` (12) `SPI1_NSS` | `L9908 NCS` (1) | 32-bit, ≤ 10 MHz |
| `SPI1_SCLK` | `PA5` (13) `SPI1_SCK` | `L9908 SCLK` (2) | 32-bit, ≤ 10 MHz |
| `SPI1_MISO` | `PA6` (14) `SPI1_MISO` | `L9908 SDO` (4) | 32-bit, ≤ 10 MHz |
| `SPI1_MOSI` | `PA7` (15) `SPI1_MOSI` | `L9908 SDI` (3) | 32-bit, ≤ 10 MHz |
| `L9908_EN_BR` | `PA15` (38) | `L9908 EN_BR` (11) | Bridge Enable (Active High) |
| `L9908_NDIS` | `PB3` (41) | `L9908 NDIS` (12) | Safe-Off (Active Low) |
| `L9908_FS_FLAG` | `PB6` (44) | `L9908 FS_FLAG` (48) | Fault Flag (Active Low) |
| `VBUS_SENSE` | `PA0` (8) `ADC1_IN1` | 169 kΩ / 18 kΩ divider | 6S VBAT voltage monitor |
| `CSO1_ADC` | `PA1` (9) `ADC1_IN2` | `L9908 CSO1` (8) | Via 1 kΩ + 220 pF RC |
| `CSO2_ADC` | `PA2` (10) `ADC1_IN3` | `L9908 CSO2` (7) | Via 1 kΩ + 220 pF RC |
| `CSO3_ADC` | `PA3` (11) `ADC1_IN4` | `L9908 CSO3/PVM` (6) | Via 1 kΩ + 220 pF RC |
| `TEMP_NTC` | `PB0` (17) `ADC1_IN15` | 10 kΩ NTC + 10 kΩ pull-up | Board temperature |
| `USB_DM` / `USB_DP` | `PA11` (33) / `PA12` (34) | `U8 USBLC6-2SC6` → `J5` | Native USB 2.0 FS (USB-C) |
| `CAN1_RX` / `CAN1_TX` | `PB8` (46) / `PB9` (47) | `U7 TCAN330G` → `J3` | `FDCAN1` (AF9), 5 Mbps CAN-FD |
| `CAN_SHDN` | `PB7` (45) | `U7 TCAN330G SHDN` (5) | 10 kΩ pull-up keeps RXD Hi-Z at reset (`BOOT0` safe); drive LOW in firmware |
| `SWDIO` / `SWCLK` / `NRST` | `PA13` (36) / `PA14` (37) / `PG10` (7) | `J2 STDC14` | ST-Link V3 SWD debug |
| `STLINK_VCP_RX` / `TX` | `PB10` (22) / `PB11` (24) | `J2 STDC14` (13 / 14) | `USART3` (AF7) Virtual COM Port |
| `LED_STAT` | `PB4` (42) | `R7 (1 kΩ)` → `D2` | Status LED (Green) |

## Shunt Configuration (0.5 mΩ)
- **Peak Drop @ 60 A:** `30 mV` → Configure L9908 `CS_INRANGE_CFG = 010` (`±36 mV`).
- **Heat Dissipation:** `1.25 W` @ 50 A cont., `1.80 W` @ 60 A burst.
- **Kelvin Routing:** Route `ISn+`/`ISn-` as tight differential pairs from inner shunt pads with `10 nF` at shunt and `220 nF` at L9908.
