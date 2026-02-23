---
tags: [pdu, pcb-layout, vienna-pfc, ac-dc, power-electronics]
created: 2026-02-22
status: draft
aliases: [Vienna PFC Board, AC-DC Board]
---

# AC-DC Board — Vienna Rectifier PFC

> [!warning] DEPRECATED
> This board design has been **superseded** by the merged [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry Board (AC-ENTRY-01)]]. The AC-DC board's functions (EMI filter, Vienna PFC, DC bus caps) are now incorporated into Zones A, B, and C of the AC-Entry board. The detailed layout subdocs (01–06) have been migrated to the AC-Entry folder with updates. See [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/00-Merger Rationale|Merger Rationale]] for the trade-off analysis.
>
> This document is retained for historical reference only. All new design work should reference the AC-Entry board documentation.

## 1. Overview

This subfolder documents the PCB layout design for the **Vienna Rectifier PFC stage** of the 30 kW Power Delivery Unit. The AC-DC board converts 3-phase AC mains input into a regulated DC bus voltage suitable for the downstream [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/__init|DC-DC]] converter (LLC or PSFB).

The Vienna PFC topology was selected based on the analysis in [[01-Topology Selection]] for its superior harmonic performance, bidirectional blocking capability, and high power density at the 30 kW level.

## 2. Board Summary

| Parameter | Value |
|-----------|-------|
| Board designation | AC-DC-VPFC-01 |
| Function | 3-phase Vienna rectifier PFC |
| Board dimensions | 250 mm × 180 mm |
| Layer count | 6 |
| Copper weight | L1/L2/L5/L6: 2 oz; L3/L4: 1 oz |
| Minimum trace/space | 0.15 mm / 0.15 mm (signal); power per IPC-2152 |
| Minimum via drill | 0.3 mm |
| Surface finish | ENIG (for SiC soldering reliability) |
| Solder mask | LPI, both sides |
| Board thickness | 1.6 mm nominal |
| Material | FR-4 Tg 170°C minimum |

## 3. Functional Zones

The board is organized into four functional zones arranged along the airflow axis (left-to-right when viewed from the component side):

```
┌────────────────────────────────────────────────────────────────┐
│  EMI Filter    │   Vienna Rectifier    │  DC Bus Caps  │ Conn  │
│   Zone         │      Power Stage      │    Zone       │ Zone  │
│  (~50 mm)      │     (~100 mm)         │  (~50 mm)     │(~50mm)│
│                │                       │               │       │
│ CM choke       │ MSCSM120VR1M16CTPAG   │ Bulk e-caps   │ DC out│
│ X-caps         │ module + gate drivers  │ Film snubbers │ P1b   │
│ Y-caps         │ Snubber arrays        │               │ PE    │
│ (P1b input)    │ Current sensors       │               │ Aux   │
└────────────────────────────────────────────────────────────────┘
          ← Fan intake                          Exhaust →
```

> [!note] NTC and Bypass Relay Relocated
> The NTC inrush thermistors and bypass relay previously shown in the EMI Filter zone have been moved to the [[__Workspaces/PDU-ST/docs/07-PCB-Layout/Power-Entry/__init|Power Entry board]] (PE-CONT-01). The AC-DC board now receives pre-conditioned AC input via the P1b internal connector from the Power Entry board. See [[00-Board Partitioning]] for the full 5-board architecture and interface definitions.

## 4. Key Design Parameters

| Parameter | Target | Reference |
|-----------|--------|-----------|
| AC input voltage | 260–530 VAC (750 Vpk) | [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/__init]] |
| AC input current | Up to 60 A per phase | [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/__init]] |
| DC bus voltage | Up to 920 VDC | [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/__init]] |
| DC bus current | Up to 40 A | [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/__init]] |
| Switching frequency | 48–65 kHz | [[01-Topology Selection]] |
| Power loop inductance | ≤10 nH PCB contribution | [[07-PCB-Layout/AC-DC/02-Power Loop Analysis|02-Power Loop Analysis]] |
| Gate loop inductance | <5 nH total | [[07-PCB-Layout/AC-DC/03-Gate Driver Layout|03-Gate Driver Layout]] |
| Switching node area | ≤1 cm² per phase | [[07-PCB-Layout/AC-DC/05-EMI-Aware Layout|05-EMI-Aware Layout]] |
| Creepage AC→PE | 10 mm (reinforced, PD2, IIIb) | [[07-PCB-Layout/AC-DC/06-Creepage and Clearance|06-Creepage and Clearance]] |
| Creepage DC bus→PE | 14 mm | [[07-PCB-Layout/AC-DC/06-Creepage and Clearance|06-Creepage and Clearance]] |
| Efficiency target | >98% (SiC-based) | [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/__init]] |

## 5. Key Components

### 5.1 Power Semiconductors

| Ref | Part | Package | Qty | Notes |
|-----|------|---------|-----|-------|
| U_PFC | MSCSM120VR1M16CTPAG triple Vienna SiC module | 62mm module package | 1 | Integrates 6 SiC MOSFETs + 12 SiC diodes + NTC; replaces previously discrete TO-247-4 MOSFETs and diodes |

### 5.2 Gate Drivers

| Ref | Part | Package | Qty | Notes |
|-----|------|---------|-----|-------|
| U1–U6 | Microchip-compatible isolated gate driver | SO-8W or compatible | 6 | Isolated, drives MSCSM120VR1M16CTPAG module gate inputs; see [[07-PCB-Layout/AC-DC/03-Gate Driver Layout|03-Gate Driver Layout]] |

### 5.3 Passive Power Components

| Ref | Part | Qty | Notes |
|-----|------|-----|-------|
| C_snub1 | 100 nF C0G 630V 1206/1210 | 12–24 (per module DC bus pins) | <5 mm from module power pins |
| C_snub2 | 1 µF X7R 630V 1812/2220 | 6 (per module) | <10 mm from module power pins |
| C_bus | 470 µF 450V electrolytic | 4–6 | Series pairs for 900V rating |
| L_boost | PFC inductor (external) | 3 | Board-mounted or chassis-mounted |

> [!tip] BOM Cross-References
> - Full topology rationale: [[01-Topology Selection]]
> - SiC MOSFET thermal characterization: [[SiC Device Thermal Parameters]]
> - Gate driver selection rationale: [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/03-Gate Driver Layout|03-Gate Driver Layout]]
> - DC bus capacitor sizing: [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/02-Power Loop Analysis|02-Power Loop Analysis]]

## 6. Document Index

This subfolder contains the following detailed layout design notes:

1. **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/01-Stack-Up and Layer Assignment|01-Stack-Up and Layer Assignment]]** — 6-layer stack-up definition, copper weights, zone mapping, and IPC-2152 trace width calculations for 60A AC and 40A DC bus currents.

2. **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/02-Power Loop Analysis|02-Power Loop Analysis]]** — Vienna PFC commutation loop analysis, parasitic inductance budget, decoupling capacitor placement strategy, and snubber array design.

3. **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/03-Gate Driver Layout|03-Gate Driver Layout]]** — Isolated gate driver placement rules for the MSCSM120VR1M16CTPAG module, gate loop inductance budget, Kelvin source routing, Rg selection, decoupling, and dV/dt immunity measures.

4. **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/04-Thermal Layout|04-Thermal Layout]]** — MSCSM120VR1M16CTPAG 62mm module thermal mounting, thermal interface materials, thermal via arrays, IPC-2152 bus bar sizing, airflow path optimization, and driver thermal management.

5. **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/05-EMI-Aware Layout|05-EMI-Aware Layout]]** — Common-mode current budget, switching node area minimization, EMI filter zone separation, stitching via fences, and sensitive signal routing strategy.

6. **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/06-Creepage and Clearance|06-Creepage and Clearance]]** — IEC 62368-1 creepage and clearance analysis for AC input, DC bus, and gate drive circuits; PCB slot strategy; DRC net class definitions.

## 7. Design Constraints Summary

> [!warning] Critical Layout Constraints
> - L2 (inner ground plane) must remain **continuous and unbroken** across the entire board — no routing, no splits, no thermal relief. This is the primary return path for both power loops and high-frequency signals.
> - EMI filter zone must be separated from the power stage by **≥20 mm** plus a **double-row stitching via fence**.
> - All switching node copper must be confined to **L1 only** with an area **≤1 cm²** per phase to minimize capacitive coupling to the heatsink and chassis.
> - Creepage distances must be maintained even after board assembly — verify that no component body, solder fillet, or conformal coating bridge reduces effective creepage below the rated value.

## 8. Related Documents

- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/__init]] — PDU top-level specifications
- [[01-Topology Selection]] — Vienna PFC topology rationale
- [[SiC Device Thermal Parameters]] — MOSFET and diode thermal data
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/__init]] — Parent PCB layout overview
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/__init|DC-DC]] — Downstream LLC/PSFB converter board

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to MSCSM120VR1M16CTPAG module / dsPIC33CH: updated device references, gate driver ICs, module footprint |
