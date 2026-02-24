---
tags: [pdu, pcb-layout, controller, power-distribution, decoupling, ldo, dc-dc]
created: 2026-02-22
status: draft
---

# Power Distribution

This document describes the power distribution network (PDN) for the Controller Board. The board receives **24 VDC** from the centralized Meanwell WDR-120-24 DIN-rail PSU via a 2-pin Molex Micro-Fit 3.0 connector (P6). On-board isolated DC-DC and buck converters derive all required rails. An LDO provides clean analog supply.

## 1. Power Rails Summary

| Rail | Voltage | Source | Max current | Purpose |
|---|---|---|---|---|
| 24 V input | 24 V ±5% | WDR-120-24 via P6 connector | 3 A | Input bus — all rails derived from this |
| 5 V isolated | 5.0 V ±3% | On-board isolated DC-DC (Mornsun B2405S-2WR3), 24V→5V | 400 mA | CAN transceiver (MCP2562FD), digital ICs |
| 3.3 V digital (VDD) | 3.3 V ±3% | LDO from 5 V (TPS7A2033) | 300 mA | MCU, W5500, QCA7000, EEPROM |
| 3.3 V analog (AVDD) | 3.3 V ±1% | LDO from 5 V (TPS7A20, existing) | 50 mA | ADC VREF, op-amps (OPA2376) |
| 12 V | 12.0 V ±5% | On-board buck converter (Mornsun K7812MT-500R3), 24V→12V | 1.5 A | Fan supply (3× front exhaust fans only) |

## 2. P6 Power Input Connector (24V DC Bus)

The P6 connector is a Molex Micro-Fit 3.0 2-pin, placed at the **southeast corner** of the board.

### 2.1 P6 Pinout

| Pin | Signal | Wire gauge | Notes |
|---|---|---|---|
| 1 | +24V | 20 AWG | From WDR-120-24 DIN-rail PSU |
| 2 | GND_24V | 20 AWG | Power return |

> [!tip] SELV Input
> The 24 VDC bus is Safety Extra-Low Voltage (SELV) per IEC 62368-1. No creepage/clearance concerns for the input connector or 24V traces on the board.

### 2.2 On-Board Power Conversion

```
P6 (24V) ──┬── Isolated DC-DC (B2405S-2WR3) ──→ +5V ──┬── LDO (TPS7A2033) ──→ +3.3V digital (VDD)
            │                                            │
            │                                            └── LDO (TPS7A20) ──→ +3.3V analog (AVDD)
            │
            └── Buck (K7812MT-500R3) ──→ +12V ──── Fan connectors (F1-F3)
```

> [!note] Isolation
> The Mornsun B2405S-2WR3 provides galvanic isolation (1 kV) between the 24V bus and the 5V logic domain. This maintains the same isolation architecture as the former Aux PSU P5 connection. The buck converter (24V→12V) does NOT provide isolation — the 12V and 24V share a common ground.

## 3. Power Entry Filtering

Each power rail on the board passes through a filter stage before reaching the distribution network:

### 3.1 24V Input Filter

```
P6 pin 1 ──── FB0 ──┬── 24V_BUS on L3 (or L4 trace)
                      │
                    100µF/35V
                      │
                     GND
```

| Component | Value | Package | Purpose |
|---|---|---|---|
| FB0 (ferrite bead) | BLM18PG221SN1 (220 ohm @ 100 MHz) | 0603 | HF noise rejection from 24V harness |
| C_24V_bulk | 100 µF / 35 V electrolytic or polymer | Radial 6.3 mm | Input energy storage for DC-DC modules |
| C_24V_mlcc | 4.7 µF / 50 V MLCC | 0805 | Mid-frequency decoupling |

### 3.2 5V Isolated DC-DC Output Filter

```
B2405S-2WR3 Vout ──┬── FB1 ──┬── 5V island on L3
                     │         │
                   22µF/10V   4.7µF
                     │         │
                    GND       GND
```

| Component | Value | Package | Purpose |
|---|---|---|---|
| FB1 (ferrite bead) | BLM18PG221SN1 (220 ohm @ 100 MHz) | 0603 | HF noise from DC-DC switching |
| C_5V_bulk | 22 µF / 10 V MLCC or polymer | 0805/1206 | Post-regulator bulk storage |
| C_5V_dec | 4.7 µF / 10 V MLCC | 0805 | Mid-frequency decoupling |

### 3.3 12V Buck Output Filter (Fans Only)

```
K7812MT-500R3 Vout ──── Polyfuse (2.0A) ──┬── J1 Fan connector
                                            │
                                          100µF/25V
                                            │
                                           GND
```

| Component | Value | Purpose |
|---|---|---|
| PTC fuse (Polyfuse) | 2.0 A hold, 4 A trip | Overcurrent protection for fan circuit |
| C_12V | 100 µF / 25 V electrolytic | Inrush limiting, decoupling |

> [!warning] Fan drive routing
> Route 12 V traces on L4 with 0.5 mm (20 mil) minimum width to handle 1.5 A peak. Keep 12 V traces away from the analog section (minimum 5 mm clearance). Relay coil power is now supplied locally on the AC-Entry board from its own P6 24V bus drop — no +12V_COIL on S4.

### 3.4 Auxiliary Rail Voltage Sense Network

Four resistor dividers scale the +3.3V, +5V, +12V_FAN, and +24V_BUS rails (from on-board converters and the input bus) to the dsPIC33CH master ADC input range (0–3.3V). Each divider feeds a dedicated ADC channel for per-rail UV/OV fault detection (see [[06-ADC Pipeline and DMA Configuration]] §3.3 for thresholds and C macros).

**Divider Specifications:**

| Rail | R_top | R_bot | Ratio (V_adc/V_rail) | V_adc at nominal | ADC Channel |
|------|-------|-------|------|-----|-------------|
| +3.3V | 10kΩ ±1% | 100kΩ ±1% | 0.909 | 3.000V | AN10 |
| +5V | 27kΩ ±1% | 22kΩ ±1% | 0.449 | 2.245V | AN11 |
| +12V_FAN | 68kΩ ±1% (existing) | 22kΩ ±1% (existing) | 0.244 | 2.933V | AN9 (existing) |
| +24V bus | 150kΩ ±1% | 22kΩ ±1% | 0.128 | 3.070V | AN12 (new) |

> [!note] +12V_FAN Divider
> The +12V_FAN divider (AN9) already exists on the board. Only the +3.3V (AN10) and +5V (AN11) dividers are new additions. The +12V OV threshold is added in firmware using the existing divider.

**Circuit — +3.3V Sense (AN10):**

```
3.3V_DIGITAL ──── R51 (10k) ──┬── R52 (1k) ──┬── AN10 (dsPIC pin)
                               │               │
                           R53 (100k)      C51 (10nF)
                               │               │
                              GND             GND
```

**Circuit — +5V Sense (AN11):**

```
5V (from on-board DC-DC) ──── R54 (27k) ──┬── R55 (1k) ──┬── AN11 (dsPIC pin)
                                │               │
                            R56 (22k)      C52 (10nF)
                                │               │
                               GND             GND
```

**Circuit — +12V Sense (AN9, existing):**

```
12V (from on-board buck) ──── R_top (68k) ──┬── R_aa (1k) ──┬── AN9 (dsPIC pin)
                                   │               │
                               R_bot (22k)     C_aa (10nF)
                                   │               │
                                  GND             GND
```

**Circuit — +24V Bus Sense (AN12):**

```
24V_BUS ──── R57 (150k) ──┬── R58 (1k) ──┬── AN12 (dsPIC pin)
                            │               │
                        R59 (22k)       C53 (10nF)
                            │               │
                           GND             GND
```

**New Component Table (0402, ±1%, X7R):**

| Ref | Value | Package | Qty | Purpose |
|-----|-------|---------|-----|---------|
| R51 | 10kΩ ±1% | 0402 | 1 | +3.3V divider top |
| R53 | 100kΩ ±1% | 0402 | 1 | +3.3V divider bottom |
| R54 | 27kΩ ±1% | 0402 | 1 | +5V divider top |
| R56 | 22kΩ ±1% | 0402 | 1 | +5V divider bottom |
| R57 | 150kΩ ±1% | 0402 | 1 | +24V divider top |
| R59 | 22kΩ ±1% | 0402 | 1 | +24V divider bottom |
| R58 | 1kΩ ±1% | 0402 | 1 | +24V anti-alias series |
| C53 | 10nF / 50V X7R | 0402 | 1 | +24V anti-alias filter cap |
| R52, R55 | 1kΩ ±1% | 0402 | 2 | Anti-alias series (fc ≈ 16 kHz with 10nF) |
| C51, C52 | 10nF / 16V X7R | 0402 | 2 | Anti-alias filter caps |

**Layout Placement:**

- Place dividers in the **analog zone** (west side) near the existing NTC and V_aux_12V sense circuits
- Keep anti-alias R+C within 5mm of the respective dsPIC ADC input pin
- Route sense traces on L1 with guard ground on L2 beneath
- Divider ground returns via dedicated vias to L2 GND plane (not through power plane splits)

## 4. Local LDO: Analog 3.3 V Supply

The analog circuits (op-amps, ADC reference) require a cleaner 3.3 V supply than the on-board DC-DC converters can provide. A low-noise LDO generates 3.3 V analog (AVDD) from the 5 V isolated rail.

### 4.1 LDO Selection: TPS7A20

| Parameter | Value |
|---|---|
| Part number | TPS7A2033DBVR |
| Package | SOT-23-5 |
| Output voltage | 3.3 V (fixed) |
| Input voltage range | 3.4–6.0 V (fed from 5 V isolated rail, ~1.7 V headroom) |
| Dropout voltage | 100 mV typical at 50 mA |
| Output noise | 6.5 µV RMS (10 Hz–100 kHz) |
| PSRR | 75 dB at 1 kHz |
| Max output current | 200 mA (only 50 mA needed) |

> [!tip] LDO headroom
> With the 5 V isolated input (from B2405S-2WR3), the TPS7A20 has 1.7 V of headroom — well above the 100 mV dropout. This eliminates the headroom concern that existed with the former 3.3V-to-3.3V LDO configuration.

### 4.2 LDO Circuit and Layout

```
5V (from B2405S) ──── FB3 ──┬──── TPS7A20 ──┬──── 3.3V_ANALOG (AVDD)
                              │    IN    OUT   │
                             1µF              1µF + 100nF
                              │               │
                             GND             AGND (star point)
```

| Component | Value | Placement |
|---|---|---|
| FB3 (ferrite bead) | BLM18PG221 (220 ohm @ 100 MHz) | Between 5 V rail and LDO input |
| C_in | 1 µF / 10 V MLCC | Within 2 mm of LDO input pin |
| C_out | 1 µF / 10 V MLCC | Within 2 mm of LDO output pin |
| C_out2 | 100 nF / 10 V MLCC | Adjacent to C_out |

LDO placement rules:
- Place the LDO on the **west side** of the board, within the analog zone
- Route AVDD to the analog power island on L3 via a dedicated via
- The LDO GND pin connects to the analog star-ground point on L2

## 5. dsPIC33CH512MP506 Decoupling Strategy

The dsPIC33CH512MP506 (TQFP64) has multiple VDD and VSS pins. Each VDD pin requires local decoupling.

### 5.1 MCU Power Pins

| Pin name | Pin number (TQFP64) | Rail | Decoupling |
|---|---|---|---|
| VDD_1 | 1 | 3.3 V digital | 100 nF |
| VDD_2 | 17 | 3.3 V digital | 100 nF |
| VDD_3 | 32 | 3.3 V digital | 100 nF |
| VDD_4 | 48 | 3.3 V digital | 100 nF |
| VDDA | 13 | 3.3 V analog | 1 µF + 100 nF |
| VREF+ | 14 | 3.3 V analog | 100 nF |
| VBAT | 1 | 3.3 V (or battery) | 100 nF |

### 5.2 Decoupling Capacitor Placement

Each 100 nF capacitor must be placed according to these rules:

| Rule | Specification |
|---|---|
| Distance from VDD pin | Within 1.5 mm, ideally directly adjacent |
| Via to L3 power plane | Dedicated via within 1 mm of cap pad |
| Via to L2 GND plane | Dedicated via within 1 mm of cap pad |
| Capacitor package | 0402 preferred (small size, close placement) |
| Capacitor type | MLCC, X7R or X5R, 10 V rating minimum |

> [!tip] Via-in-pad for decoupling
> For optimal performance, use via-in-pad design for decoupling capacitors: place vias directly on the capacitor pads, connecting one pad to L2 GND and the other to L3 VDD. This eliminates trace inductance between the cap and the planes. Requires the fab to fill and cap the vias (VIPPO process), which adds cost. For a cost-sensitive design, standard pad-to-via traces of < 1 mm are acceptable.

### 5.3 Bulk Decoupling Per Rail Section

In addition to per-pin 100 nF caps, place bulk capacitors at strategic points:

| Location | Capacitor | Value | Purpose |
|---|---|---|---|
| Near MCU (center) | C_bulk_MCU | 4.7 µF / 10 V MLCC, 0805 | Bulk storage for MCU transients |
| Near W5500 | C_bulk_ETH | 10 µF / 10 V MLCC, 0805 | Ethernet controller bursts |
| Near QCA7000 | C_bulk_PLC | 10 µF / 10 V MLCC, 0805 | PLC modem TX bursts |
| Near P6 entry | C_bulk_entry | 100 µF / 35 V polymer | Board-level energy reservoir (24V input) |

## 6. Power Plane Partitioning on L3

The L3 power plane is divided into regions as described in [[__Workspaces/PDU-Micro/docs/07-PCB-Layout/Controller/01-Stack-Up and Layer Assignment]]:

### 6.1 Plane Region Table

| Region | Rail | Area (approx) | Source | Connected ICs |
|---|---|---|---|---|
| Main digital | 3.3 V | 60% of L3 | TPS7A2033 LDO output | dsPIC33CH, W5500, QCA7000, EEPROM |
| Analog island | 3.3 V analog | 15% of L3 | TPS7A20 LDO output | OPA2376 x3, VREF+, VDDA |
| 5 V island | 5.0 V | 10% of L3 | B2405S-2WR3 output | MCP2562FD, LDO inputs |
| 24 V / 12 V traces | 24 V, 12 V | Traces on L4 | P6 input, K7812MT buck output | DC-DC modules, fan connector J1 |

### 6.2 Plane Partition Implementation

- Partition gaps on L3: 0.5 mm (20 mil) clearance between islands
- Ferrite bead bridges: each island connects to its source through a ferrite bead
- No signal trace on L4 should cross an L3 partition gap without a nearby GND stitching via to L2

```
L3 Power Plane Map
┌──────────────────────────────────────────────────┐
│                                                  │
│   ┌───────────┐                                  │
│   │ 3.3V      │  FB3                             │
│   │ ANALOG    │◀════════╗                        │
│   │ (AVDD)    │         ║                        │
│   └───────────┘         ║                        │
│                    ┌────╨────────────────────┐   │
│                    │     3.3V DIGITAL        │   │
│   ┌──────────┐    │  (TPS7A2033 output)     │   │
│   │ 5V       │    │     (main region)       │   │
│   │ (CAN)    │    │                         │   │
│   └──────────┘    └─────────────────────────┘   │
│        ▲ FB1                ▲ TPS7A2033           │
│        │                    │                    │
│   B2405S output       B2405S output              │
│                                                  │
│   L4: P6 (24V) ──→ B2405S / K7812MT ──→ 12V trace to J1 (fans)
└──────────────────────────────────────────────────┘
```

## 7. Power Distribution Routing Rules

| Rule | Detail |
|---|---|
| 24 V input distribution | Trace on L4, 0.5 mm minimum width, from P6 to DC-DC modules |
| 3.3 V digital distribution | Via L3 plane — from TPS7A2033 LDO output |
| 3.3 V analog distribution | Via L3 analog island — route from TPS7A20 LDO output to island via |
| 5 V distribution | Via L3 5 V island — from B2405S-2WR3 output through FB1 to island |
| 12 V distribution | Trace on L4, 0.5 mm minimum width, from K7812MT output to J1 fan connectors |
| GND distribution | Via L2 plane — universal ground, no routing needed |
| GND returns from caps | Each cap GND pad gets a dedicated via to L2 |

## 8. Power Consumption Estimate

| Subsystem | Rail | Current (mA) | Power (mW) |
|---|---|---|---|
| dsPIC33CH512MP506 (200 MHz / 100 MIPS per core, all peripherals active) | 3.3 V | 120 | 396 |
| OPA2376 x 3 (dual op-amp, 6 channels) | 3.3 V analog | 6 | 20 |
| W5500 Ethernet controller | 3.3 V | 132 | 436 |
| QCA7000 PLC modem | 3.3 V | 300 | 990 |
| MCP2562FD CAN transceiver | 5 V | 70 | 350 |
| Misc (LEDs, pull-ups, EEPROM) | 3.3 V | 30 | 99 |
| **Total (excl. fans/relays)** | — | **658** | **2,291** |
| Fans (3× front exhaust, from K7812MT buck) | 12 V | 1500 | 18,000 |

> [!tip] Thermal note
> Total board dissipation (excluding fan pass-through) is approximately 2.3 W. This is easily handled by natural convection in an enclosed PDU, but the board will also benefit from forced airflow from the fans it controls. No heatsinks are required on any controller board component.

## 9. Cross-References

- [[__Workspaces/PDU-Micro/docs/07-PCB-Layout/Controller/01-Stack-Up and Layer Assignment]] — L3 power plane partitioning details
- [[02-Signal Integrity]] — analog supply noise requirements, star-ground
- [[05-EMC and Grounding]] — ferrite bead filtering, power entry EMC
- [[Components/07-Total Component Cost|Total Component Cost]] — BOM rollup including distributed power modules
- [[__Workspaces/PDU-Micro/docs/07-PCB-Layout/Controller/__init|Controller Board Overview]] — P6 connector location and board zoning
- [[08-Power-On Sequence and Inrush Management]] — startup sequencing

## 10. Design Checklist

| Item | Check |
|---|---|
| 100 nF cap within 1.5 mm of each MCU VDD pin | |
| 1 µF + 100 nF on VDDA pin | |
| Ferrite bead between digital and analog 3.3 V | |
| LDO for analog 3.3 V placed in analog zone | |
| Bulk cap (100 µF/35V) at P6 power entry | |
| 5 V island isolated on L3 with ferrite bead | |
| 12 V routed on L4, not on L3 plane | |
| 24 V routed on L4, not on L3 plane | |
| No L4 signal crosses L3 plane split without GND stitch | |
| PTC fuse on 12 V fan circuit | |
| Isolated DC-DC (B2405S-2WR3) placed near P6 entry, input/output caps within 3mm | |
| Buck converter (K7812MT-500R3) placed near P6 entry, output to fan connectors | |
| +3.3V sense divider (10k/100k) placed in analog zone, AA filter within 5mm of AN10 pin | |
| +5V sense divider (27k/22k) placed in analog zone, AA filter within 5mm of AN11 pin | |
| +12V sense divider AA filter (1k + 10nF) within 5mm of AN9 pin | |
| +24V sense divider (150k/22k) placed in analog zone, AA filter within 5mm of AN12 pin | |

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to dsPIC33CH512MP506: updated MCU references, debug interface, peripheral names |
| 0.3 | 2026-02-24 | Manas Pradhan | Added §3.4 auxiliary rail voltage sense network (+3.3V AN10, +5V AN11 dividers, AA filters), 3 checklist items |
| 0.4 | 2026-02-24 | Manas Pradhan | Major rewrite: Aux PSU eliminated; Controller now receives 24V from WDR-120-24 DIN-rail PSU via P6 connector. Added on-board isolated DC-DC (B2405S-2WR3, 24V→5V), LDO (TPS7A2033, 5V→3.3V), and buck (K7812MT-500R3, 24V→12V). Removed P5 connector, PGOOD signal. Added 24V bus monitoring (AN12). Updated filtering, plane partitioning, checklist. |
| 0.5 | 2026-02-24 | Manas Pradhan | Relay coils reverted to 24V on AC-Entry board: removed S4 +12V_COIL branch from 12V rail. K7812MT buck now fans only (1.5A max). Polyfuse derated from 3.5A to 2.0A. Removed relay coils from power budget. |
