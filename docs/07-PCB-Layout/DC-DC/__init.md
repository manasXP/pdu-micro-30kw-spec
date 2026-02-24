---
tags: [pdu, pcb-layout, dc-dc, dab, power-electronics]
created: 2026-02-22
status: draft
aliases: [DC-DC Board Layout, DAB Board]
---

# DC-DC Converter Board — 3-Phase Interleaved Dual Active Bridge (DAB)

## 1. Overview

This subfolder documents the PCB layout design for the **DC-DC stage** of the 30 kW PDU. The board implements a **3-phase interleaved Dual Active Bridge (DAB) converter** that converts the 920 VDC bus (from the [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|PFC board]]) down to the 150–1000 VDC output required for EV battery charging.

> [!note] Single Heatsink Mounting
> The DC-DC board shares a single ~400x280mm heatsink with the PFC and Aux PSU boards. The P2 bus bar from the PFC board (DC bus) connects at the board input zone, replacing the former connection from the AC-Entry board.

> [!note] Per-Phase Gate Drive Power
> Each DAB phase has its own Mornsun QA2403C-R3S isolated DC-DC module (24V → +18V/−5V, 3W) powering 4× MCP14700 gate drivers. This provides per-phase fault isolation — one module failure only affects one phase. An LM393 UV comparator on each +18V rail feeds the FAULT_DAB line (S2 pin 15).

The DC-DC board is the most layout-critical board in the PDU due to:
- **24 active SiC MOSFETs** across 6 H-bridges (4 per H-bridge × 2 bridges × 3 phases)
- **High-frequency transformer mounting** with 4 kV isolation requirements
- **Three interleaved phases** requiring symmetric layout for current sharing
- **Dual high-voltage domains** (920V primary, up to 1000V secondary) with reinforced insulation between them

> [!tip] DAB ZVS Advantage
> The DAB topology achieves Zero Voltage Switching (ZVS) through phase-shift control between primary and secondary H-bridges. ZVS eliminates need for mandatory snubber; optional TVS for protection. This relaxes the primary switching node voltage margin compared to hard-switched topologies and simplifies the power loop layout.

## 2. Board Summary

| Parameter | Value |
|-----------|-------|
| **Board Dimensions** | 250 mm × 180 mm |
| **Layer Count** | 6 layers |
| **Copper Weights** | L1/L2/L5/L6: 2 oz; L3/L4: 1 oz |
| **Topology** | 3-phase interleaved Dual Active Bridge (DAB) |
| **DC Bus Input** | 920 VDC (from PFC board via bus bar, P2 connector) |
| **Output** | 150–1000 VDC, 0–100 A (33 A per phase) |
| **Primary Switches** | 12× MSC080SMA120B 1200V SiC MOSFETs (TO-247), 4 per H-bridge × 3 phases |
| **Secondary Switches** | 12× MSC080SMA120B 1200V SiC MOSFETs (TO-247), 4 per H-bridge × 3 phases |
| **Gate Drivers** | Microchip-compatible isolated gate driver (both primary and secondary) |
| **Gate Drive Modules** | 3× Mornsun QA2403C-R3S (24V→+18V/−5V, 3W each, one per phase) |
| **Gate Drive UV Detect** | 3× LM393 comparator (threshold ~13V, OR'd to FAULT_DAB) |
| **Transformers** | 3× planar/wound, mounted through PCB cutout or on-board |
| **Switching Frequency** | ~100–200 kHz (phase-shift modulated) |
| **Peak Efficiency Target** | >98% (SiC-based) |

## 3. Key Design Targets

| Metric | Target | Criticality |
|--------|--------|-------------|
| Primary H-bridge loop inductance | ≤8 nH (PCB contribution) | **CRITICAL** |
| Total primary loop inductance | ~34 nH (incl. package + cap) | **CRITICAL** |
| Primary overshoot (ZVS mitigated) | Reduced by DAB ZVS operation | High |
| Secondary H-bridge loop inductance | ≤12 nH (PCB contribution) | **CRITICAL** |
| Secondary overshoot (ZVS mitigated) | Reduced by DAB ZVS operation | High |
| Switching node area | ≤1.5 cm² per phase | High |
| Gate loop inductance | <5 nH | High |
| Primary–secondary creepage | Per 4 kV reinforced insulation | **CRITICAL** |
| DC bus to PE clearance | 8 mm clearance, 14 mm creepage | High |
| Output to PE clearance | 8.5 mm clearance, 15 mm creepage | High |
| Phase current symmetry | ≤2% imbalance at full load | Medium |
| Board temperature rise | ≤40°C above ambient (forced air) | Medium |

## 4. 6-Layer Stack-Up

The DC-DC board uses the **same standardized stack-up** as the [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry board]] to simplify fabrication and reduce cost:

| Layer | Function | Weight | Notes |
|-------|----------|--------|-------|
| L1 | Top Power | 2 oz | Primary H-bridge, secondary H-bridge, bus bars |
| L2 | Continuous GND | 2 oz | Unbroken ground reference plane |
| L3 | Signal | 1 oz | Gate drive signals, control, sensing |
| L4 | Signal / Power Return | 1 oz | Auxiliary power, additional signal routing |
| L5 | Power Plane | 2 oz | DC bus distribution, output power |
| L6 | Bottom Power | 2 oz | Return current paths, additional power |

> [!tip] Stack-Up Standardization
> Using the identical 6-layer stack-up across both AC-Entry and DC-DC boards enables a single PCB fabrication order with shared layer specifications, reducing lead time and cost.

## 5. Board Zone Map (Top View)

```
┌───────────────────────────────────────────────────────────┐
│  DC Bus Input Zone (~40mm)                                 │
│  [P2 Bus Bar] [C_bus ×N] [C_bus ×N] [C_bus ×N]           │
│              Phase A     Phase B     Phase C               │
├───────────────────────────────────────────────────────────┤
│  DAB Primary H-Bridge Zone (~80mm)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Q1A-Q4A (4×) │  │ Q1B-Q4B (4×) │  │ Q1C-Q4C (4×) │    │
│  │ Drivers A    │  │ Drivers B    │  │ Drivers C    │     │
│  │ QA2403C-R3S  │  │ QA2403C-R3S  │  │ QA2403C-R3S  │     │
│  │ LM393 UV     │  │ LM393 UV     │  │ LM393 UV     │     │
│  │ Ls_A         │  │ Ls_B         │  │ Ls_C         │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│  ═══════════ ISOLATION BARRIER (PCB SLOT) ════════════════ │
├───────────────────────────────────────────────────────────┤
│  Transformer Mounting Zone (~60mm)                         │
│  ┌─────┐      ┌─────┐      ┌─────┐                       │
│  │ TX_A│      │ TX_B│      │ TX_C│                       │
│  │[cut]│      │[cut]│      │[cut]│                       │
│  └─────┘      └─────┘      └─────┘                       │
├───────────────────────────────────────────────────────────┤
│  DAB Secondary H-Bridge Zone (~50mm)                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Q5A-Q8A (4×) │  │ Q5B-Q8B (4×) │  │ Q5C-Q8C (4×) │    │
│  │ Drivers A    │  │ Drivers B    │  │ Drivers C    │     │
│  │ C_out_A      │  │ C_out_B      │  │ C_out_C      │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
├───────────────────────────────────────────────────────────┤
│  Output Zone (~30mm)                                       │
│  [C_out combined] [Output Bus Bar / P3a] [Sense/Ctrl]     │
│  DC output → P3a → AC-Entry board Zone D (contactor) → P3b│
└───────────────────────────────────────────────────────────┘
```

> [!note] DC Output Routing
> The DC-DC board output connects to the [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry board]] via P3a (internal bus bar / cable). The output contactor (TE EV200) resides on the AC-Entry board and isolates the vehicle-facing DC output connector (P3b). See [[00-Board Partitioning]] for the complete power interface chain.

### Connectors

| ID | Signal | Rating | Type | From / To |
|----|--------|--------|------|-----------|
| P2 | DC bus input from PFC board | 920 VDC, 40 A | Laminated bus bar, M4 bolted | From [[PFC Board]] |
| P3a | DC output to PFC board (contactor) | 150–1000 VDC, 100 A | M8 stud / bus bar | To [[PFC Board]] |
| S2 | DAB control harness from Controller | Signal | Molex Pico-Lock 16-pin (PWM, analog sense, fault) | From [[Controller Board]] |
| P6 | 24V DC input from DIN-rail PSU | Power | Molex Micro-Fit 3.0 2-pin (24V + GND) | From WDR-120-24 via 24V bus |

## 6. Design Document Index

| # | Document | Description |
|---|----------|-------------|
| 1 | [[07-PCB-Layout/DC-DC/01-Stack-Up and Layer Assignment|Stack-Up and Layer Assignment]] | 6-layer stack-up details, zone map, IPC-2152 trace sizing |
| 2 | [[07-PCB-Layout/DC-DC/02-Power Loop Analysis|Power Loop Analysis]] | Primary and secondary H-bridge loop inductance analysis, ZVS voltage margins |
| 3 | [[07-PCB-Layout/DC-DC/03-Gate Driver Layout|Gate Driver Layout]] | Isolated gate driver placement, gate loop optimization, isolation barrier |
| 4 | [[07-PCB-Layout/DC-DC/04-Thermal Layout|Thermal Layout]] | Heatsinking, thermal vias, airflow path, transformer thermal |
| 5 | [[07-PCB-Layout/DC-DC/05-EMI-Aware Layout|EMI-Aware Layout]] | Switching node area, phase symmetry, CM current |
| 6 | [[07-PCB-Layout/DC-DC/06-Creepage and Clearance|Creepage and Clearance]] | Isolation barrier design, DRC net classes, IPC-2221B |

## 7. Cross-References

### 7.1 Topology and Component Selection
- [[01-Topology Selection]] — DAB converter topology rationale and trade-offs
- [[02-Magnetics Design]] — Transformer and series inductor (Lr) design parameters
- [[04-SiC Device Thermal Parameters]] — MOSFET Rth_jc, power loss budgets

### 7.2 Companion Board Layout
- [[07-PCB-Layout/PFC/__init|PFC Board Layout]] — Shares same 6-layer stack-up, similar gate driver approach
- [[07-PCB-Layout/Controller/04-Power Distribution|Controller Power Distribution]] — 24V bus and on-board converter details

### 7.3 System-Level
- [[10-Mechanical Integration]] — Enclosure, heatsink mounting, bus bar routing between boards
- [[09-Protection and Safety]] — OVP, OCP, OTP requirements that influence layout

## 8. Open Issues

- [ ] Transformer mounting method: through-board cutout vs. surface-mount planar — affects zone sizing
- [ ] Series inductor (Lr) integration: discrete inductor vs. integrated into transformer leakage
- [ ] Output bus bar routing: direct to connector or through current sensor first
- [ ] Exact switching frequency range affects EMI filter component sizing on output

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to DAB topology with MSC080SMA120B MOSFETs: updated device references, active secondary bridge, gate driver count |
| 0.3 | 2026-02-24 | Manas Pradhan | Updated for 5-board / single heatsink restructure: P2 bus bar now from PFC board (was AC-Entry), shared ~400x280mm heatsink context |
| 0.4 | 2026-02-24 | Manas Pradhan | Aux PSU eliminated: added 3× per-phase Mornsun QA2403C-R3S gate drive modules (24V→+18V/−5V) fed from 24V DC bus via P6 connector. Added 3× LM393 UV comparators for per-phase fault detection. Updated zone map, cross-references. |
