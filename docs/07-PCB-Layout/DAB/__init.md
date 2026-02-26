---
tags: [pdu, pcb-layout, dc-dc, dab, power-electronics, PIM]
created: 2026-02-22
status: draft
aliases: [DAB Board Layout, DAB Board]
---

# DAB Board — 3-Phase Interleaved Dual Active Bridge (DAB) + DAB PIM

## 1. Overview

This subfolder documents the PCB layout design for the **DC-DC stage** of the 30 kW PDU. The board implements a **3-phase interleaved Dual Active Bridge (DAB) converter** that converts the 920 VDC bus (from the [[07-PCB-Layout/PFC/__init|PFC board]]) down to the 150–1000 VDC output required for EV battery charging.

> [!note] Single Heatsink Mounting
> The DAB board shares a single ~400x280mm heatsink with the PFC board. The P2 bus bar from the PFC board (DC bus) connects at the board input zone.

> [!note] Per-Phase Gate Drive Power
> Each DAB phase has its own Mornsun QA2403C-R3S isolated DC-DC module (24V → +18V/−5V, 3W) powering 4× MCP14700 gate drivers. An LM393 UV comparator on each +18V rail feeds the FAULT_DAB line to the DAB PIM FLT1 input.

> [!note] DAB PIM Integration
> The board hosts the **DAB PIM** via a Samtec MECF-30-01-L-DV-WT card-edge socket (PIM dimensions: 51 × 38.5 mm, stands ~47 mm above board), plus an MCP2562FD CAN-FD transceiver. The PIM controls all 6 DAB phase-shift legs (PG1–PG6) with no external harness — all PWM and ADC signals connect directly through the card-edge socket.

> [!note] Custom PIM-Equivalent
> Both PFC and DAB use the same custom PIM-equivalent board (51 × 38.5 mm), which routes all 8 slave PWM generators (PG1–PG8) to the gold-finger edge — including PG5 that the COTS MA330049 omits. The DAB PIM uses PG1–PG6; PG7–PG8 are available as spares. Custom PIM cost: ~$17.50 each @100. See [[MA330049-PIM-Evaluation]] §9 and [[04-Controller Board]].

The DAB board is the most layout-critical board in the PDU due to:
- **24 active SiC MOSFETs** across 6 H-bridges (4 per H-bridge × 2 bridges × 3 phases)
- **High-frequency transformer mounting** with 4 kV isolation requirements
- **Three interleaved phases** requiring symmetric layout for current sharing
- **Dual high-voltage domains** (920V primary, up to 1000V secondary) with reinforced insulation between them

## 2. Board Summary

| Parameter | Value |
|-----------|-------|
| **Board Designation** | DAB-02 |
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
| **Gate Drive UV Detect** | 3× LM393 comparator (threshold ~13V, OR'd to FAULT_DAB → DAB PIM FLT1) |
| **Transformers** | 3× planar/wound, mounted through PCB cutout or on-board |
| **Switching Frequency** | ~100–200 kHz (phase-shift modulated) |
| **PIM Socket** | Samtec MECF-30-01-L-DV-WT (60-pin card-edge) for DAB PIM (MA330049 #2) |
| **CAN Transceiver** | MCP2562FD (CAN-FD, 8 Mbps) |
| **5V Supply** | R-78E5.0-0.5 (24V→5V) for PIM + CAN transceiver |
| **Peak Efficiency Target** | >98% (SiC-based) |

## 3. Key Design Targets

| Metric | Target | Criticality |
|--------|--------|-------------|
| Primary H-bridge loop inductance | ≤8 nH (PCB contribution) | **CRITICAL** |
| Total primary loop inductance | ~34 nH (incl. package + cap) | **CRITICAL** |
| Secondary H-bridge loop inductance | ≤12 nH (PCB contribution) | **CRITICAL** |
| Switching node area | ≤1.5 cm² per phase | High |
| Gate loop inductance | <5 nH | High |
| Primary–secondary creepage | Per 4 kV reinforced insulation | **CRITICAL** |
| DC bus to PE clearance | 8 mm clearance, 14 mm creepage | High |
| Output to PE clearance | 8.5 mm clearance, 15 mm creepage | High |
| Phase current symmetry | ≤2% imbalance at full load | Medium |
| PIM socket to switching node clearance | ≥30 mm | Medium |

## 4. Board Zone Map (Top View)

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
│  Output Zone + PIM/Signal Zone (~30mm)                     │
│  [C_out combined] [Output Bus Bar / P3a]                   │
│  [DAB PIM Socket] [MCP2562FD] [R-78E5.0] [CAN connectors] │
│  DC output → P3a → PFC board (contactor) → P3b            │
└───────────────────────────────────────────────────────────┘
```

### Connectors

| ID | Signal | Rating | Type | From / To |
|----|--------|--------|------|-----------|
| P2 | DC bus input from PFC board | 920 VDC, 40 A | Laminated bus bar, M4 bolted | From [[PFC Board]] |
| P3a | DC output to PFC board (contactor) | 150–1000 VDC, 100 A | M8 stud / bus bar | To [[PFC Board]] |
| P6 | 24V DC input from DIN-rail PSU | Power | Molex Micro-Fit 3.0 2-pin | From WDR-120-24 |
| CAN_EXT | External CAN output (front panel) | Signal | Molex Micro-Fit 3.0 4-pin (CANH/CANL/GND/Shield) | External (front panel) |
| CAN_INT | Internal CAN to PFC board | Signal | Twisted pair wire ~200-250mm (CANH/CANL/GND) | To PFC board |
| PIM | DAB PIM card-edge socket | Signal + Power | Samtec MECF-30-01-L-DV-WT (60-pin) | Custom PIM-equiv #2 |
| ICSP | PIM debug/programming | Signal | On-PIM 6-pin header | PICkit / debugger |

## 5. DAB PIM Integration Details

The DAB PIM (MA330049 #2) controls all 6 DAB phase-shift legs:

| PIM Function | Details |
|-------------|---------|
| **Master core** | DAB phase-shift control (PG1–PG6, 100 kHz), CC/CV outer loop, DAB FSM, CAN-FD intra-module, diagnostics |
| **Slave core** | Available for high-priority DAB ISR (optional) or unused |
| **CAN role** | Intra-module slave (receives commands from PFC PIM) |
| **ADC channels** | AN0–AN4 (V_out, I_out, I_DAB_ph1/2/3) |
| **PWM generators** | PG1–PG6 (DAB 6 legs); PG7–PG8 available |

## 6. Design Document Index

| # | Document | Description |
|---|----------|-------------|
| 1 | [[07-PCB-Layout/DAB/01-Stack-Up and Layer Assignment\|Stack-Up and Layer Assignment]] | 6-layer stack-up details, zone map |
| 2 | [[07-PCB-Layout/DAB/02-Power Loop Analysis\|Power Loop Analysis]] | Primary and secondary H-bridge loop inductance, ZVS margins |
| 3 | [[07-PCB-Layout/DAB/03-Gate Driver Layout\|Gate Driver Layout]] | Isolated gate driver placement, gate loop optimization |
| 4 | [[07-PCB-Layout/DAB/04-Thermal Layout\|Thermal Layout]] | Heatsinking, thermal vias, airflow, transformer thermal |
| 5 | [[07-PCB-Layout/DAB/05-EMI-Aware Layout\|EMI-Aware Layout]] | Switching node area, phase symmetry, CM current |
| 6 | [[07-PCB-Layout/DAB/06-Creepage and Clearance\|Creepage and Clearance]] | Isolation barrier design, DRC net classes |

## 7. Cross-References

- [[MA330049-PIM-Evaluation]] — PIM evaluation and pinout verification
- [[00-Board Partitioning]] — Board architecture with dual PIMs
- [[07-PCB-Layout/PFC/__init|PFC Board (PFC-02)]] — PFC + PFC PIM, CAN interconnect partner
- [[01-Topology Selection]] — DAB converter topology rationale
- [[02-Magnetics Design]] — Transformer and series inductor design
- [[04-SiC Device Thermal Parameters]] — MOSFET Rth_jc, power loss budgets
- [[06-Firmware Architecture]] — DAB PIM firmware (pdu-dab-firmware)
- [[10-Mechanical Integration]] — Enclosure, heatsink mounting, bus bar routing

## 8. Open Issues

- [ ] Transformer mounting method: through-board cutout vs. surface-mount planar
- [ ] Series inductor integration: discrete vs. integrated into transformer leakage
- [ ] PIM socket placement relative to isolation barrier (must be on signal side)
- [ ] CAN termination strategy for internal wire segment
- [x] **PG5 not on COTS PIM edge connector** — confirmed via DS50002853A. DAB PIM must be custom PIM-equivalent. See [[MA330049-PIM-Evaluation]] §9.

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to DAB topology with MSC080SMA120B MOSFETs |
| 0.3 | 2026-02-24 | Manas Pradhan | Updated for 5-board / single heatsink restructure |
| 0.4 | 2026-02-24 | Manas Pradhan | Aux PSU eliminated: per-phase Mornsun QA2403C-R3S + LM393 UV |
| 0.5 | 2026-02-26 | Manas Pradhan | **Dual-PIM architecture:** added DAB PIM socket (Samtec MECF-30-01-L-DV-WT), MCP2562FD CAN transceiver, R-78E5.0-0.5 (5V for PIM), CAN external/internal connectors. Removed S2 connector. Board redesignated DAB-02. |
