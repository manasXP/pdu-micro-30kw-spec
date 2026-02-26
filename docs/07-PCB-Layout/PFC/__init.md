---
tags: [PDU, PCB, PFC, Vienna, SiC, power-electronics, PIM]
created: 2026-02-24
status: draft
aliases: [PFC Board, Vienna PFC Board]
---

# PFC Board — Vienna Rectifier PFC Stage + PFC PIM

## 1. Overview

- Board **PFC-02**, ~250 x 180 mm, 6-layer, 3 oz outer / 2 oz inner / 1 oz signal
- Mounts horizontally on the single heatsink (~400 x 280 mm) in the 3U rack enclosure
- Contains the complete Vienna PFC power stage, DC bus energy storage, DC output contactor
- **New:** Hosts the **PFC PIM** (custom PIM-equivalent #1) via Samtec card-edge socket, plus CAN-FD transceiver, fan buck converter, and aux voltage dividers (all relocated from the eliminated CTRL-01 board)

## 2. Board Summary

| Parameter | Value |
|-----------|-------|
| Board designation | PFC-02 |
| Function | Vienna PFC, DC bus caps, DC output contactor, PFC PIM socket, CAN transceiver, fan buck, aux dividers |
| Dimensions | ~250 x 180 mm |
| Layer count | 6 |
| Copper weight | L1/L6: 3 oz (outer power), L2: 2 oz (continuous GND), L3/L4: 1 oz (signal), L5: 2 oz (inner power) |
| Surface finish | ENIG |
| Material | FR-4 Tg170 |
| Board thickness | 1.6 mm |

## 3. Functional Zones

Four zones with PCB slots between voltage domains:

### Zone B — Vienna PFC

- MSCSM120VR1M16CTPAG SiC Vienna module (1200 V, 171 A, 16 mOhm)
- 3x MCP14700 isolated gate drivers (one per half-bridge leg)
- 1× Mornsun QA2403C-R3S isolated DC-DC (24V → +18V/−5V, 3W, 5000 VAC isolation)
- 1× LM393 UV comparator on +18V rail (threshold ~13V, open-collector → FAULT_PFC to PFC PIM FLT1)
- Snubber capacitors (C0G 100 nF + X7R 1 uF per phase)
- Current sense shunts or hall sensors (3 phases)
- Heatsink-mounted via module baseplate + TIM (Bergquist GP3000S)

### Zone C — DC Bus Capacitors

- 4x Nichicon UBY 450 V 470 uF 125 C electrolytic (2 series per rail)
- 2x EPCOS B32778 500 V 20 uF film snubber
- 2x 100 uF 450 V midpoint balance
- Bus voltage sense divider

### Zone D — DC Output / Contactor

- TE EV200HAANA output contactor (1000 VDC, 200 A, 24 VDC coil)
- Output current sensor (LEM HTFS 200-P or shunt + isolator)
- Pre-charge circuit
- **Contactor coil driver:** N-channel MOSFET, driven by PFC PIM GPIO (on-board, no harness needed)

### Zone E — PIM + Signal Conditioning (New)

- **Samtec MECF-30-01-L-DV-WT** card-edge socket for PFC PIM (51 × 38.5 mm, stands ~47 mm above board: 8 mm socket + 38.5 mm PIM vertical height)
- **MCP2562FD** CAN-FD transceiver + CAN connector (rear panel, external CAN input)
- **R-78E5.0-0.5** (24V→5V, 0.5A) — powers PIM VDD and CAN transceiver
- **K7812MT-500R3** (24V→12V, 0.5A) — fan power supply (relocated from CTRL-01)
- Aux voltage dividers: AN9 (V_12V), AN10 (V_3V3), AN11 (V_5V), AN12 (V_24V_bus)
- Anti-alias filters: 1kΩ + 10nF per channel (fc ≈ 16 kHz), 0402 passives
- 3-bit DIP switch for module ID (read by PFC PIM)
- S4' connector to AC-Entry board (4-pin Micro-Fit 3.0: 3× relay drives + GND)
- 120Ω CAN termination (solder-jumper selectable)

### PCB Slots

- **Slot 1:** Between Zone B and Zone C (AC switching node to DC bus isolation)
- No slot between C and D (same voltage domain, DC bus)

## 4. Connectors

| ID | Signal | Rating | Type | From / To |
|----|--------|--------|------|-----------|
| P1b | 3-phase AC input from AC-Entry board | 530 VAC, 60 A | Short bus bar ~80-120 mm, M6 bolted | From [[AC-Entry Board]] |
| P2 | DC bus output to DAB board | 920 VDC, 40 A | Laminated bus bar, M4 bolted | To [[DAB Board]] |
| P3a | DC input from DAB board (pre-contactor) | 150-1000 VDC, 100 A | M8 stud / bus bar | From [[DAB Board]] |
| P3b | DC output external (post-contactor) | 150-1000 VDC, 100 A | M8 stud / Anderson SB175 | External (front panel) |
| P6 | 24V DC input from DIN-rail PSU | Power | Molex Micro-Fit 3.0 2-pin | From WDR-120-24 |
| CAN_EXT | External CAN input (rear panel) | Signal | Molex Micro-Fit 3.0 4-pin (CANH/CANL/GND/Shield) | External (rear panel) |
| CAN_INT | Internal CAN to DAB board | Signal | Twisted pair wire ~200-250mm (CANH/CANL/GND) | To DAB board |
| S4' | Relay drives to AC-Entry board | Signal | Molex Micro-Fit 3.0 4-pin (3× relay + GND) | To [[AC-Entry Board]] |
| PIM | PFC PIM card-edge socket | Signal + Power | Samtec MECF-30-01-L-DV-WT (60-pin) | Custom PIM-equiv #1 |
| ICSP | PIM debug/programming | Signal | On-PIM 6-pin header | PICkit / debugger |

## 5. Key Design Parameters

| Parameter | Target |
|-----------|--------|
| Vienna PFC loop inductance | ≤10 nH |
| Gate loop inductance | <5 nH |
| Switching node area | ≤1 cm² (with module) |
| DC bus bus bar inductance P2 | <5 nH |
| Creepage DC bus to PE | 14 mm |
| Creepage DC output to PE | 15 mm |
| Creepage AC to DC bus | ≥20 mm (PCB Slot 1) |
| PIM socket to switching node clearance | ≥30 mm |

## 6. Thermal Considerations

- Module baseplate bolts directly to heatsink via 4x M4 through PCB
- Shared single heatsink with DAB board
- Heatsink Rth_sa approximately 0.035 C/W (combined 400 x 280 mm)
- PFC zone heat load: ~363 W
- Combined heatsink temperature: Ths approximately 55 + 1054 x 0.035 = 91.9 C
- PFC module Tj: ~107 C
- PIM dissipation: ~0.5W — negligible; cooled by forced airflow across heatsink
- K7812MT fan buck: ~0.5W — negligible

## 7. PIM Integration Details

The PFC PIM (custom PIM-equivalent #1, same board as DAB PIM) controls the Vienna PFC stage and serves as the system master within each module:

| PIM Function | Details |
|-------------|---------|
| **Slave core** | PFC dq-frame current control (PG1–PG3, 140 kHz) |
| **Master core** | PFC system FSM, bus voltage outer loop, relay/contactor control, fan PWM, CAN-FD (inter-module master + intra-module to DAB), diagnostics, aux voltage monitoring |
| **CAN role** | Module master (lowest Module_ID PFC PIM = system master) |
| **ADC channels** | AN0–AN6 (PFC fast), AN7–AN12 (slow monitoring) |
| **PWM generators** | PG1–PG3 (Vienna 3-phase); PG4–PG8 available for fans/test/future |

## 8. Document Index

Future sub-documents (placeholders):

1. Stack-Up and Layer Assignment — 6-layer, same as DAB board
2. Power Loop Analysis — Vienna PFC commutation loop, snubber strategy
3. Gate Driver Layout — 3x MCP14700, Kelvin source, isolation slots
4. Thermal Layout — Module heatsink mounting, thermal vias, capacitor thermal management
5. EMI-Aware Layout — Switching node area, P1b EMI considerations, PIM placement away from switching nodes
6. Creepage and Clearance — 3 voltage domains, PCB slot, DRC net classes

## 9. Related Documents

- [[MA330049-PIM-Evaluation]] — PIM evaluation and pinout verification
- [[00-Board Partitioning]] — Board architecture with dual PIMs, connector definitions
- [[AC-Entry Board]] — Former home of zones B/C/D; AC-ENTRY-04 carries zones P+A only (MCB moved to cabinet backplane)
- [[07-PCB-Layout/DAB/__init|DAB Board]] — DAB converter + DAB PIM (DAB-02)
- [[01-Topology Selection]] — Vienna PFC topology
- [[04-Thermal Budget]] — Loss allocation, heatsink sizing
- [[05-EMI Filter Design]] — EMI filter on AC-Entry board, upstream of P1b
- [[06-Firmware Architecture]] — PFC PIM firmware (pdu-pfc-firmware)
- [[10-Mechanical Integration]] — Single heatsink mounting, 3U rack layout

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-24 | Manas Pradhan | Initial draft — PFC board split from AC-Entry zones B/C/D |
| 0.2 | 2026-02-24 | Manas Pradhan | Aux PSU eliminated: on-board Mornsun QA2403C-R3S + LM393 UV |
| 0.3 | 2026-02-26 | Manas Pradhan | **Dual-PIM architecture:** added Zone E (PIM + Signal Conditioning) — Samtec card-edge socket for PFC PIM, MCP2562FD CAN transceiver, R-78E5.0-0.5 (5V for PIM), K7812MT fan buck (relocated from CTRL-01), aux voltage dividers (AN9–AN12), DIP switch, S4' relay harness to AC-Entry, CAN external/internal connectors. Removed S1/S5 connectors. Board redesignated PFC-02. |
