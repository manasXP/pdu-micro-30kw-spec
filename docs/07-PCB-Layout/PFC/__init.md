---
tags: [PDU, PCB, PFC, Vienna, SiC, power-electronics]
created: 2026-02-24
status: draft
aliases: [PFC Board, Vienna PFC Board]
---

# PFC Board — Vienna Rectifier PFC Stage

## 1. Overview

- Board **PFC-01**, ~250 x 180 mm, 6-layer, 3 oz outer / 2 oz inner / 1 oz signal
- Migrated from AC-Entry board (AC-ENTRY-01) zones B, C, D during the 5-board restructure
- Mounts horizontally on the single heatsink (~400 x 280 mm) in the 3U rack enclosure
- Contains the complete Vienna PFC power stage, DC bus energy storage, and DC output contactor

## 2. Board Summary

| Parameter | Value |
|-----------|-------|
| Board designation | PFC-01 |
| Function | Vienna PFC, DC bus capacitors, DC output contactor |
| Dimensions | ~250 x 180 mm |
| Layer count | 6 |
| Copper weight | L1/L6: 3 oz (outer power), L2: 2 oz (continuous GND), L3/L4: 1 oz (signal), L5: 2 oz (inner power) |
| Surface finish | ENIG |
| Material | FR-4 Tg170 |
| Board thickness | 1.6 mm |

## 3. Functional Zones

Three zones with PCB slots between voltage domains:

### Zone B — Vienna PFC

- MSCSM120VR1M16CTPAG SiC Vienna module (1200 V, 171 A, 16 mOhm)
- 3x MCP14700 isolated gate drivers (one per half-bridge leg)
- 1× Mornsun QA2403C-R3S isolated DC-DC (24V → +18V/−5V, 3W, 5000 VAC isolation, SIP package)
- 1× LM393 UV comparator on +18V rail (threshold ~13V, open-collector → FAULT_PFC on S1 pin 11)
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

### PCB Slots

- **Slot 1:** Between Zone B and Zone C (AC switching node to DC bus isolation)
- No slot between C and D (same voltage domain, DC bus)

## 4. Connectors

| ID | Signal | Rating | Type | From / To |
|----|--------|--------|------|-----------|
| P1b | 3-phase AC input from AC-Entry board | 530 VAC, 60 A | Short bus bar ~80-120 mm, M6 bolted | From [[AC-Entry Board]] |
| P2 | DC bus output to DC-DC board | 920 VDC, 40 A | Laminated bus bar, M4 bolted | To [[DC-DC Board]] |
| P3a | DC input from DC-DC board (pre-contactor) | 150-1000 VDC, 100 A | M8 stud / bus bar | From [[DC-DC Board]] |
| P3b | DC output external (post-contactor) | 150-1000 VDC, 100 A | M8 stud / Anderson SB175 | External |
| S1 | PFC control harness from Controller | Signal | Molex Pico-Lock 12-pin (PWM, analog sense, fault) | From [[Controller Board]] |
| S5 | Contactor control from Controller | Signal | Molex Micro-Fit 3.0 4-pin (contactor drive, aux feedback, +24V coil, GND) | From [[Controller Board]] |
| P6 | 24V DC input from DIN-rail PSU | Power | Molex Micro-Fit 3.0 2-pin (24V + GND) | From WDR-120-24 via 24V bus |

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

## 6. Thermal Considerations

- Module baseplate bolts directly to heatsink via 4x M4 through PCB
- Shared single heatsink with DC-DC board
- Heatsink Rth_sa approximately 0.035 C/W (combined 400 x 280 mm)
- PFC zone heat load: ~363 W
- Combined heatsink temperature: Ths approximately 55 + 1054 x 0.035 = 91.9 C
- PFC module Tj: ~107 C (improved vs dual-heatsink — larger shared heatsink)
- Mornsun QA2403C-R3S module dissipates <0.5 W (negligible vs 363 W PFC losses)

## 7. Design Constraints

- PCB Slot 1 required between Zone B (AC switching) and Zone C (DC bus)
- MSCSM120VR1M16CTPAG module requires cutout or edge-mount with 62 mm baseplate clearance
- P1b input from AC-Entry board enters from board edge nearest to rear panel (AC-Entry is at rear)
- Output contactor (TE EV200) requires ≥15 mm creepage from DC output copper to PE

## 8. Document Index

Future sub-documents (placeholders):

1. Stack-Up and Layer Assignment — 6-layer, same as DC-DC board
2. Power Loop Analysis — Vienna PFC commutation loop, snubber strategy
3. Gate Driver Layout — 3x MCP14700, Kelvin source, isolation slots
4. Thermal Layout — Module heatsink mounting, thermal vias, capacitor thermal management
5. EMI-Aware Layout — Switching node area, P1b EMI considerations
6. Creepage and Clearance — 3 voltage domains, PCB slot, DRC net classes

## 9. Related Documents

- [[00-Board Partitioning]] — 5-board architecture, connector definitions
- [[AC-Entry Board]] — Former home of zones B/C/D; now carries zones P+A+MCB only
- [[Merger Rationale]] — Original merge decision + un-merger addendum
- [[01-Topology Selection]] — Vienna PFC topology
- [[04-Thermal Budget]] — Loss allocation, heatsink sizing
- [[05-EMI Filter Design]] — EMI filter on AC-Entry board, upstream of P1b
- [[10-Mechanical Integration]] — Single heatsink mounting, 3U rack layout

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-24 | Manas Pradhan | Initial draft — PFC board split from AC-Entry zones B/C/D for 5-board 3U rack architecture |
| 0.2 | 2026-02-24 | Manas Pradhan | Aux PSU eliminated: replaced P4a gate drive connector with on-board Mornsun QA2403C-R3S (24V→+18V/−5V) fed from 24V DC bus via new P6 connector. Added LM393 UV comparator for gate drive fault detection. |
