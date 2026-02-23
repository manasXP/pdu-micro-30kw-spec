---
tags: [pdu, pcb-layout, ac-entry, vienna-pfc, power-entry, contactor, relay, emi]
created: 2026-02-23
status: draft
aliases: [AC-Entry Board, AC-ENTRY-01, Merged PFC Board]
---

# AC-Entry Board — Merged Power Entry + Vienna Rectifier PFC

## 1. Overview

The AC-Entry board (AC-ENTRY-01) consolidates the former [[__Workspaces/PDU-ST/docs/07-PCB-Layout/Power-Entry/__init|Power Entry board]] and [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/__init|AC-DC board]] into a single PCB. It handles the complete AC-side power path: mains entry, inrush protection, EMI filtering, Vienna Rectifier PFC, DC bus capacitors, and DC output contactor.

This merger eliminates the P1b internal harness (3-phase, 60 A), reduces assembly complexity, shortens the AC current path, and moves the PDU from a 5-board to a **[[00-Board Partitioning|4-board architecture]]**. See [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/00-Merger Rationale|00-Merger Rationale]] for the full trade-off analysis.

## 2. Board Summary

| Parameter | Value |
|-----------|-------|
| Board designation | AC-ENTRY-01 |
| Function | AC input protection + EMI filter + Vienna PFC + DC bus + DC output contactor |
| Board dimensions | **300 mm × 180 mm** |
| Layer count | 6 |
| Copper weight | L1/L6: **3 oz** (power); L2/L5: 2 oz (GND/power); L3/L4: 1 oz (signal) |
| Minimum trace/space | 0.15 mm / 0.15 mm (signal); power per IPC-2152 |
| Minimum via drill | 0.3 mm |
| Surface finish | ENIG (for SiC soldering reliability) |
| Board thickness | ~1.8 mm (6-layer, 3 oz outer) |
| Material | FR-4 Tg 170°C minimum |

> [!note] 3 oz Outer Copper
> The 3 oz outer layers (L1, L6) handle 60 A AC input in Zone P with ~25 mm pour width per IPC-2152. This is heavier than the original AC-DC board (2 oz) to accommodate the merged power entry current paths without increasing board size. See [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/01-Stack-Up and Layer Assignment|01-Stack-Up and Layer Assignment]] for the full stack-up.

## 3. Functional Zones

The board is organized into five zones arranged along the power flow path:

```
                         AC-ENTRY-01 — 300 × 180 mm
┌────────┬──────────┬──────────────────┬───────────┬───────────┐
│ Zone P │  Zone A  │     Zone B       │  Zone C   │  Zone D   │
│ Power  │  EMI     │  Vienna PFC      │  DC Bus   │  DC Out   │
│ Entry  │  Filter  │  Power Stage     │  Caps     │  Contactor│
│ ~55mm  │  ~45mm   │  ~100mm          │  ~50mm    │  ~50mm    │
│        │          │                  │           │           │
│ P1a AC │ CM choke │ MSCSM120VR1M16   │ Bulk caps │ TE EV200  │
│ studs  │ X/Y caps │ + 6 gate drivers │ Film snub │ P3b DC out│
│ NTCs   │          │                  │           │ P2 busbar │
│ Relays │          │                  │           │ P3a input │
│ S4 conn│          │ S1 conn          │           │           │
└────────┴──────────┴──────────────────┴───────────┴───────────┘
  ↑ P1a                                                ↑ P3b
  AC mains                                        DC to vehicle
```

### 3.1 Zone P — Power Entry (~55 mm)

Houses the AC mains entry point, inrush limiting, and bypass relays. Formerly the standalone Power Entry board.

| Component | Specification | Qty | Reference |
|-----------|--------------|-----|-----------|
| AC input connector (P1a) | 3P+PE, 60 A, panel mount (M6 stud) | 1 | [[00-Board Partitioning]] |
| NTC thermistors | 10 Ω @ 25°C, disc ≥15 mm, 150 J rated | 3 | [[08-Power-On Sequence and Inrush Management]] §3.2 |
| Bypass relays | 60 A, 600 VAC, N.O. (e.g., Panasonic HE1AN) | 3 | [[08-Power-On Sequence and Inrush Management]] §3.3 |
| RC snubbers | 100 Ω + 47 nF, 630 VAC, across each relay | 3 sets | [[08-Power-On Sequence and Inrush Management]] §3.5 |
| Relay coil drivers | N-channel MOSFET + flyback diode, 24 VDC | 3 | — |
| Signal connector (S4) | Molex Micro-Fit 3.0, 8-pin | 1 | To Controller board |

**Current path:** Mains → P1a → NTC → relay contact (bypasses NTC when closed) → **copper pour on L1/L5** → Zone A EMI filter.

> [!tip] P1b Eliminated
> The former P1b connector/harness between Power Entry and AC-DC boards is replaced by on-board copper pours. Phase A and B route on L1; Phase C routes on L5 (40 mm pour width for 60 A internal layer derating). This saves ~$15–20 per unit and ~1.5 W of contact loss.

### 3.2 Zone A — EMI Filter (~45 mm)

| Component | Specification | Qty |
|-----------|--------------|-----|
| CM choke (stage 1) | 3.3 mH nanocrystalline | 1 |
| CM choke (stage 2) | 1.0 mH MnZn ferrite | 1 |
| X-capacitors | 2.2 µF X2, metallized film | 3 |
| Y-capacitors | 10 nF Y2 ceramic | 6 |

### 3.3 Zone B — Vienna PFC Power Stage (~100 mm)

| Component | Specification | Qty |
|-----------|--------------|-----|
| SiC PFC module | MSCSM120VR1M16CTPAG triple Vienna | 1 |
| Isolated gate drivers | Microchip-compatible, SO-8W | 6 |
| Snubber caps C_snub1 | 100 nF C0G 630V, 1206/1210 | 12–24 |
| Snubber caps C_snub2 | 1 µF X7R 630V, 1812/2220 | 6 |
| Boost inductors | PFC inductor (board- or chassis-mounted) | 3 |

### 3.4 Zone C — DC Bus Capacitors (~50 mm)

| Component | Specification | Qty |
|-----------|--------------|-----|
| Bulk electrolytics | 470 µF 450V, series pairs for 900V | 4–6 |
| Film snubbers | EPCOS B32778 500V 20 µF | 2 |
| Balancing resistors | 100 kΩ–470 kΩ across each electrolytic | 4–6 |

### 3.5 Zone D — DC Output / Contactor (~50 mm)

| Component | Specification | Qty |
|-----------|--------------|-----|
| Output contactor | TE EV200HAANA, 1000 VDC, 200 A, 24 VDC coil | 1 |
| Contactor coil driver | N-channel MOSFET + flyback diode, 24 VDC | 1 |
| Pre-charge resistor (Rev 2) | 100–500 Ω, 50 W (optional) | 1 |
| DC input connector (P3a) | 2P, 100 A, from DC-DC board | 1 |
| DC output connector (P3b) | 2P+PE, 100 A, panel mount | 1 |
| P2 bus bar pads | M4 bolted, to DC-DC board | 1 pair |

**Current path:** DC-DC board → P3a → contactor → P3b → vehicle connector.

## 4. Connectors

### 4.1 Eliminated

| Connector | Was | Replaced By |
|-----------|-----|-------------|
| **P1b** | Power Entry → AC-DC, 3-phase 60 A, Molex MegaFit | Copper pours on L1 (Phases A, B) and L5 (Phase C) |

### 4.2 Retained (Unchanged)

| Connector | Function | Rating |
|-----------|----------|--------|
| P1a | AC mains input (external) | 3P+PE, 530 VAC, 60 A, M6 stud |
| P2 | DC bus to DC-DC board (bus bar) | 920 VDC, 40 A, M4 bolted |
| P3a | DC-DC output to contactor (internal) | 150–1000 VDC, 100 A, M8 stud |
| P3b | DC output to vehicle (external) | 150–1000 VDC, 100 A, M8 stud |
| S1 | Controller → PFC (PWM, ADC, fault) | 12-pin Pico-Lock |
| S4 | Controller → relays/contactor | 8-pin Micro-Fit 3.0 |
| PE stud | Chassis bond (single, was two) | M4, bonded to chassis |

## 5. PCB Slots (Voltage Domain Separation)

Two routed PCB slots provide reinforced insulation between voltage domains:

| Slot | Location | Purpose | Creepage Around Slot |
|------|----------|---------|---------------------|
| Slot 1 | Zone A ↔ Zone B boundary | AC input domain vs. DC bus domain (920 V) | ≥20 mm |
| Slot 2 | Zone C ↔ Zone D boundary | DC bus (920 V) vs. DC output (1000 V, independent source) | ≥20 mm |

No slot is needed between Zone P and Zone D — they are 245 mm apart (creepage trivially satisfied).

See [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/06-Creepage and Clearance|06-Creepage and Clearance]] for the full analysis.

## 6. Key Design Parameters

| Parameter | Target | Reference |
|-----------|--------|-----------|
| AC input voltage | 260–530 VAC (750 Vpk) | [[__init]] |
| AC input current | Up to 60 A per phase | [[__init]] |
| DC bus voltage | Up to 920 VDC | [[__init]] |
| DC bus current | Up to 40 A | [[__init]] |
| DC output voltage | 150–1000 VDC | [[__init]] |
| DC output current | Up to 100 A | [[__init]] |
| PFC switching frequency | 48–65 kHz | [[01-Topology Selection]] |
| Power loop inductance | ≤10 nH PCB contribution | [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/02-Power Loop Analysis|02-Power Loop Analysis]] |
| Gate loop inductance | <5 nH total | [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/03-Gate Driver Layout|03-Gate Driver Layout]] |
| Switching node area | ≤1 cm² per phase | [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/05-EMI-Aware Layout|05-EMI-Aware Layout]] |
| Creepage AC→PE | 10 mm (reinforced, PD2, IIIb) | [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/06-Creepage and Clearance|06-Creepage and Clearance]] |
| Creepage DC bus→PE | 14 mm | [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/06-Creepage and Clearance|06-Creepage and Clearance]] |
| Creepage DC out→PE | 15 mm | [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/06-Creepage and Clearance|06-Creepage and Clearance]] |

## 7. Thermal Considerations

| Zone | Heat Source | Power (W) | Duty | Cooling |
|------|-----------|----------|------|---------|
| P | NTC thermistors (3×) | ~200 W peak (transient) | ~3 s at startup | Self-heating; bypassed after pre-charge |
| P | Bypass relay coils (3×) | 3 W total | Continuous after T2 | Intake airflow (coolest air) |
| P | Contactor contact I²R | 3–10 W | Load-dependent | — |
| A | EMI filter | <5 W | Continuous | Intake airflow |
| B | MSCSM120VR1M16CTPAG module | 400–600 W total | Continuous | Heatsink + TIM + forced air |
| B | Gate drivers (6×) | ~2 W total | Continuous | PCB copper pour + thermal vias |
| C | Electrolytic caps ESR | 5–10 W | Continuous | Downstream airflow |
| D | Output contactor coil | 4–5 W | Continuous after T5 | Natural convection |

Zone P steady-state (~18 W) is cooled by intake airflow (coolest air in the enclosure). NTCs in Zone P are ≥30 mm from the CM choke in Zone A — negligible thermal coupling through FR-4.

See [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/04-Thermal Layout|04-Thermal Layout]] for the complete thermal design.

## 8. Design Constraints

> [!warning] Critical Layout Constraints
> - L2 (inner ground plane) must remain **continuous and unbroken** across the entire board — no routing, no splits, no thermal relief.
> - EMI filter zone (A) must be separated from the power stage (B) by **≥20 mm** plus a **double-row stitching via fence**.
> - All switching node copper must be confined to **L1 only** with an area **≤1 cm²** per phase.
> - Zone P and Zone D are at opposite ends of the board (245 mm apart) — no slot required, but each must maintain creepage to the DC bus zones.
> - 3 oz outer copper requires adjusted trace/space rules (larger minimum features than 2 oz).

## 9. Document Index

1. **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/00-Merger Rationale|00-Merger Rationale]]** — Trade-off analysis: why Power Entry and AC-DC boards were merged.

2. **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/01-Stack-Up and Layer Assignment|01-Stack-Up and Layer Assignment]]** — 6-layer, 3 oz outer stack-up; zone copper assignments; Phase C routing on L5.

3. **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/02-Power Loop Analysis|02-Power Loop Analysis]]** — Vienna PFC commutation loop analysis, parasitic inductance budget, decoupling strategy. Zone P does not participate in power loops.

4. **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/03-Gate Driver Layout|03-Gate Driver Layout]]** — Isolated gate driver placement for MSCSM120VR1M16CTPAG module, gate loop analysis, Kelvin source routing.

5. **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/04-Thermal Layout|04-Thermal Layout]]** — Module heatsink mounting, thermal vias, IPC-2152 pour sizing, Zone P thermal budget.

6. **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/05-EMI-Aware Layout|05-EMI-Aware Layout]]** — CM current budget, switching node area, EMI filter zone separation, Zone P EMI containment.

7. **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/06-Creepage and Clearance|06-Creepage and Clearance]]** — Expanded analysis with DC output domain, 2 PCB slots, 4 voltage domain creepage matrix.

## 10. Related Documents

- [[00-Board Partitioning]] — 4-board architecture overview
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/__init|DC-DC Board]] — Receives DC bus from this board via P2 bus bar
- [[08-Power-On Sequence and Inrush Management]] — NTC, relay, and contactor specifications
- [[05-EMI Filter Design]] — EMI filter component selection
- [[01-Topology Selection]] — Vienna PFC topology rationale
- [[SiC Device Thermal Parameters]] — MOSFET and module thermal data
- [[10-Mechanical Integration]] — Enclosure layout, board mounting, airflow

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial draft — merged Power Entry + AC-DC into AC-ENTRY-01 |
