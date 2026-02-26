---
tags: [PDU, PCB, layout, multi-board, SiC, dsPIC33CH, DAB, Microchip]
created: 2026-02-22
status: draft
---

# 07 – PCB Layout: Multi-Board Architecture for 30 kW PDU

> [!summary] Overview
> PCB layout documentation for the 30 kW PDU, organized as a **3-board + 2 PIM + DIN-rail PSU architecture**. The former custom Controller board (CTRL-01) has been **eliminated** and replaced by two off-the-shelf **Microchip MA330049 Digital Power PIMs**, each containing a complete dsPIC33CH512MP506. One PIM plugs into the PFC board (PFC-02), the other into the DAB board (DAB-02), via Samtec MECF-30-01-L-DV-WT card-edge sockets. The AC-Entry board (AC-ENTRY-04) is a compact ~247x130 mm vertical board carrying AC input protection and EMI filtering (the former DIN-rail MCB has moved to the cabinet backplane per Architecture A). Each power board now hosts its own CAN-FD transceiver and PIM power supply. Layout guidelines address SiC switching transients (20–35 kV/us dV/dt, 5–15 A/ns dI/dt), safety isolation (IEC 62368-1), and EN 55032 Class B EMC compliance.

## 1. Board Architecture

| Board | Function | Layers | Size (mm) | Cu Weight |
|-------|----------|--------|-----------|-----------|
| **[[07-PCB-Layout/AC-Entry/__init\|AC-Entry]]** (AC-ENTRY-04) | AC input protection (NTC, bypass relay), EMI filter | 4 | ~247 x 130 | 2 oz |
| **[[07-PCB-Layout/PFC/__init\|PFC]]** (PFC-02) | Vienna PFC, DC bus caps, DC output contactor, **PFC PIM socket**, CAN transceiver, fan buck, aux dividers | 6 | ~250 x 180 | 3 oz outer, 2/1 oz inner |
| **[[07-PCB-Layout/DAB/__init\|DAB]]** (DAB-02) | DAB DC-DC converter, **DAB PIM socket**, CAN transceiver | 6 | 250 x 180 | 2 oz |
| **PFC PIM** (custom PIM-equiv #1) | dsPIC33CH512MP506: PFC control, system FSM, CAN master | Custom | 51 x 38.5 | — |
| **DAB PIM** (custom PIM-equiv #2) | dsPIC33CH512MP506: DAB phase-shift control, CC/CV loop | Custom | 51 x 38.5 | — |
| **DIN-Rail PSU** (WDR-120-24) | Centralized 24 VDC / 5 A (120 W) SELV supply; feeds 24V DC bus to all boards | — | 40 x 125 x 114 | — |

See [[00-Board Partitioning]] for inter-board connector pinouts, harness design, and grounding strategy. See [[07-PCB-Layout/AC-Entry/00-Merger Rationale|Merger Rationale]] for the original Power Entry + AC-DC merger and the subsequent partial un-merger into AC-Entry + PFC.

## 2. System Block Diagram

```
  AC Input       ┌──────────────────────────┐  P1b (Bus Bar)  ┌───────────────────┐
  3ph 530 VAC ──→│      AC-Entry Board      │ ===530VAC====→  │     PFC Board     │
  60 A      P1a  │  AC-ENTRY-04 (~247x130)  │     60 A        │  PFC-02 (~250x180)│
  (backplane)    │  Vertical, in cabinet    │                 │  Heatsink-mounted │
                 │                           │   S4' (relay)   │                   │
                 │  [NTC/Relay] [EMI Filter] │←────────────────│  [Vienna PFC]     │
                 └──────────────────────────┘                  │  [DC Bus Caps]    │
                                                               │  [Contactor]      │
                 CAN ext.  ┌──────────┐                        │  [PFC PIM]        │
                 (rear) ──→│ PFC Board│                        │  [MCP2562FD]      │
                           │ CAN xcvr │         CAN internal   │  [Fan Buck]       │
                           └──────────┘    ←──── ~200mm ────→  └──┬───────────┬────┘
                                                                   │           │
                                                             P2 Bus│           │
                                                             920V  │           │
                                                             40A   │           │
                                                            ┌──────┴──────┐    │
                                                            │  DAB Board   │    │
                                                            │  DAB-02      │    │
                                                            │  [DAB PIM]   │    │
                                                            │  [MCP2562FD] │    │
                                                            └──────┬───────┘    │
  DC Output    ┌────────────────────┐                    P3a │ 100A│
  150-1000 VDC │    PFC Board       │←───────────────────────┘     │
  100 A   P3b←─│  [Contactor] out   │  (pre-contactor return)     │
               └────────────────────┘                     CAN ext.─┘
                                                          (front panel)
               ┌──────────────────┐
               │  DIN-Rail PSU    │ ── 24V DC Bus → PFC Board (gate drive, PIM 5V, fan buck)
               │  WDR-120-24     │ ── 24V DC Bus → DAB Board (3× gate drive, PIM 5V)
               │  (40×125×114)    │ ── 24V DC Bus → AC-Entry (relay coils)
               │  180–550 VAC in  │
               └──────────────────┘
```

## 3. Documents

### 3.1 System-Level

| Doc | Title | Key Focus |
|-----|-------|-----------|
| [[00-Board Partitioning]] | Board partitioning | 5-board rationale, connector/harness definitions, grounding strategy |

### 3.2 AC-Entry Board (AC Input + EMI Filter)

| Doc | Title | Key Focus |
|-----|-------|-----------|
| [[07-PCB-Layout/AC-Entry/__init\|AC-Entry Overview]] | Board overview | ~247x130 mm, 4-layer, 2 oz; 2 zones (Power Entry, EMI); vertical mount in cabinet slot |
| [[07-PCB-Layout/AC-Entry/00-Merger Rationale\|Merger Rationale]] | Trade-off analysis | Original Power Entry + AC-DC merger; un-merger addendum explaining PFC split-off |
| [[07-PCB-Layout/AC-Entry/01-Stack-Up and Layer Assignment\|AC-Entry Stack-Up]] | Stack-up and layer assignment | 4-layer, 2 oz, simplified for EMI filter and protection only |
| [[07-PCB-Layout/AC-Entry/05-EMI-Aware Layout\|AC-Entry EMI]] | EMI-aware layout | CM current, filter separation |
| [[07-PCB-Layout/AC-Entry/06-Creepage and Clearance\|AC-Entry Creepage]] | Creepage and clearance | AC voltage domains, front-panel clearance |

> [!note] Reduced Scope
> With the PFC stage moved to the dedicated PFC board, the AC-Entry board now handles only AC input protection and EMI filtering. Power loop, gate driver, and thermal layout docs have moved to the PFC board section below.

### 3.3 PFC Board (Vienna Rectifier PFC)

| Doc | Title | Key Focus |
|-----|-------|-----------|
| [[07-PCB-Layout/PFC/__init\|PFC Overview]] | Board overview | ~250x180 mm, 6-layer, 3 oz outer; Vienna PFC, DC bus, DC output contactor; heatsink-mounted |
| [[07-PCB-Layout/PFC/01-Stack-Up and Layer Assignment\|PFC Stack-Up]] | Stack-up and layer assignment | 6-layer, 3 oz outer, Phase C on L5, zone copper map |
| [[07-PCB-Layout/PFC/02-Power Loop Analysis\|PFC Power Loops]] | Power loop analysis | Vienna PFC loop <=10 nH, DC bus charge loop |
| [[07-PCB-Layout/PFC/03-Gate Driver Layout\|PFC Gate Drivers]] | Gate driver layout | Isolated drivers x 6, Kelvin source, MSCSM120VR1M16CTPAG module |
| [[07-PCB-Layout/PFC/04-Thermal Layout\|PFC Thermal]] | Thermal layout | Module heatsink, thermal vias, IPC-2152 |
| [[07-PCB-Layout/PFC/05-EMI-Aware Layout\|PFC EMI]] | EMI-aware layout | CM current, switching node area, PFC-specific containment |
| [[07-PCB-Layout/PFC/06-Creepage and Clearance\|PFC Creepage]] | Creepage and clearance | AC-DC bus isolation, DC bus-output isolation, PCB slots |

> [!note] Board Lineage
> The PFC board inherits the power-stage content from the former AC-Entry board (AC-ENTRY-01). The power loop, gate driver, thermal, and EMI docs listed above were originally AC-Entry sub-docs and have been relocated here.

### 3.4 DAB Board (DAB Converter)

| Doc | Title | Key Focus |
|-----|-------|-----------|
| [[07-PCB-Layout/DAB/__init\|DAB Overview]] | Board overview | 250x180 mm, 6-layer, series inductance strategy |
| [[07-PCB-Layout/DAB/01-Stack-Up and Layer Assignment\|DAB Stack-Up]] | Stack-up and layer assignment | High-current primary and secondary, transformer cutout |
| [[07-PCB-Layout/DAB/02-Power Loop Analysis\|DAB Power Loops]] | Power loop analysis | Primary loop <=8 nH (critical!), secondary <=12 nH — secondary has active switches, loop inductance equally critical |
| [[07-PCB-Layout/DAB/03-Gate Driver Layout\|DAB Gate Drivers]] | Gate driver layout | Primary H-bridge + secondary active bridge drivers |
| [[07-PCB-Layout/DAB/04-Thermal Layout\|DAB Thermal]] | Thermal layout | Transformer thermal interface, active bridge heatsinking |
| [[07-PCB-Layout/DAB/05-EMI-Aware Layout\|DAB EMI]] | EMI-aware layout | Series inductance shielding, output cable EMI |
| [[07-PCB-Layout/DAB/06-Creepage and Clearance\|DAB Creepage]] | Creepage and clearance | Primary-secondary 4 kV isolation, output 1000 VDC |

### 3.5 Controller Board — ARCHIVED

> [!warning] Board Eliminated
> The custom Controller board (CTRL-01) has been replaced by two MA330049 PIMs on the PFC and DAB boards. See [[07-PCB-Layout/Controller/__init|Controller Board (Archived)]] for the archived documentation and [[MA330049-PIM-Evaluation]] for the PIM evaluation.

### 3.6 Distributed Power Architecture (DIN-Rail PSU + On-Board Modules)

The centralized AUX-PSU-02 board has been **eliminated** and replaced with:

| Component | Location | Function |
|-----------|----------|----------|
| Meanwell WDR-120-24 | DIN rail (per-module or cabinet-level) | 180–550 VAC → 24 VDC / 5 A (120 W) centralized SELV supply |
| Mornsun QA2403C-R3S (×1) | PFC board | 24V → +18V/−5V isolated gate drive for 3× MCP14700 |
| Mornsun QA2403C-R3S (×3) | DAB board (one per phase) | 24V → +18V/−5V isolated gate drive for 4× MCP14700 per phase |
| R-78E5.0-0.5 (24V→5V) | PFC board | PIM VDD + CAN transceiver power |
| R-78E5.0-0.5 (24V→5V) | DAB board | PIM VDD + CAN transceiver power |
| K7812MT (24V→12V buck) | PFC board | Fan supply only (relocated from eliminated CTRL-01) |
| LM393 UV comparators (×4) | PFC + DAB boards | Gate drive undervoltage detection → FAULT lines |

See [[00-Board Partitioning]] §4.6 for the 24V DC bus harness specification. See [[Components/07-Total Component Cost|Total Component Cost]] for BOM details.

## 4. Design Targets Summary

| Parameter | Target | Board | Rationale |
|-----------|--------|-------|-----------|
| Vienna PFC loop L_loop | <=10 nH | PFC | Overshoot <170 V at 10 A/ns on 1200 V devices |
| DAB primary loop L_loop (PCB) | <=8 nH | DAB | Package L (~24 nH) dominates; total <=34 nH for 1200 V margin |
| DAB secondary loop L_loop | <=12 nH | DAB | Secondary has active switches — wide pours for 33 A/phase, low loop L critical for ZVS transitions |
| Gate loop inductance | <5 nH | PFC, DAB | dV/dt immunity and Miller clamp effectiveness |
| Switching node area (PFC) | <=1 cm^2 | PFC | CM noise proportional to dV/dt x area |
| Switching node area (DAB) | <=1.5 cm^2 | DAB | CM noise proportional to dV/dt x area |
| EMI filter to power stage gap | >=20 mm | AC-Entry | Per [[05-EMI Filter Design]] risk table |
| P1b bus bar parasitic inductance | <8 nH | AC-Entry to PFC | Minimize AC-side inductance between EMI filter output and PFC input |
| DC bus bus bar inductance (P2) | <5 nH | PFC to DAB | Avoid additional overshoot at DAB input |
| Creepage (AC input to PE) | 10 mm | AC-Entry, PFC | IEC 62368-1, PD2, IIIb, reinforced |
| Creepage (DC bus to PE) | 14 mm | PFC, DAB | IEC 62368-1, 920 VDC, reinforced |
| Creepage (DC output to PE) | 15 mm | PFC, DAB | IEC 62368-1, 1000 VDC, reinforced |
| Creepage (AC zone to DC bus) | >=20 mm | PFC | Reinforced insulation, PCB slot |
| Creepage (DC bus to DC output) | >=20 mm | PFC | Reinforced insulation, PCB slot |
| Primary-secondary isolation | 4 kV hipot | DAB | Reinforced insulation per IEC 62368-1 |
| S4' relay harness length | <=150 mm | PFC→AC-Entry | Low-speed relay drives (3.3V GPIO) |
| CAN internal wire length | <=250 mm | PFC↔DAB | Twisted pair, CANH/CANL/GND |

> [!note] DAB ZVS Advantage
> The DAB topology achieves zero-voltage switching (ZVS) across most of the operating range through phase-shift control. Unlike a half-bridge LLC, no RC snubber is mandatory at the primary switches. However, the secondary bridge now contains active switches (not diodes), so secondary loop inductance is equally critical — see [[07-PCB-Layout/DAB/02-Power Loop Analysis|DAB Power Loop Analysis]] for full analysis.

## 5. Cross-References to Upstream Docs

| Source | Relevance |
|--------|-----------|
| [[01-Topology Selection]] | Component BOM, switching parameters, dV/dt values |
| [[02-Magnetics Design]] | Transformer specs, series inductance geometry |
| [[04-Thermal Budget]] | Loss allocation per board, heatsink Rth, enclosure zoning |
| [[05-EMI Filter Design]] | CM/DM noise sources, Cdh values, 20 mm separation rule |
| [[06-Firmware Architecture]] | HS-PWM dead-time settings, PWM frequencies, control signal mapping |
| [[08-Power-On Sequence and Inrush Management]] | NTC, relay, contactor specs; startup sequence timing |
| [[10-Mechanical Integration]] | Enclosure, 5-board mounting (Option A, 3U rack, single heatsink), bus bar routing, airflow path |
| [[04-SiC Device Thermal Parameters]] | Package types, Rth, HiP247-4 pinout, gate driver thermal |

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to dsPIC33CH512MP506 / DAB topology: updated board descriptions, signal harnesses, design targets; removed LLC/STM32/HRTIM references |
| 0.3 | 2026-02-23 | Manas Pradhan | Merged Power Entry + AC-DC -> AC-Entry (AC-ENTRY-01): 5->4 board architecture, replaced Power Entry + AC-DC sections with AC-Entry, updated block diagram, design targets, and cross-references |
| 0.4 | 2026-02-24 | Manas Pradhan | Partial un-merger: AC-ENTRY-01 split into AC-Entry (AC-ENTRY-02, 4L, ~280x130mm, vertical rear-panel) + PFC (PFC-01, 6L, ~250x180mm, heatsink-mounted); 4->5 board architecture; Aux-PSU elongated to ~180x60mm heatsink-mounted; Controller piggyback on AC-Entry; added P1b parasitic inductance target; updated block diagram, design targets, and cross-references |
| 0.5 | 2026-02-24 | Manas Pradhan | Aux PSU elimination: replaced AUX-PSU-02 board with Meanwell WDR-120-24 DIN-rail PSU + 24V DC bus + per-board isolated DC-DC modules. Updated board table, block diagram, §3.6, design targets. Removed P4/P5 from cross-references. |
| 0.6 | 2026-02-26 | Manas Pradhan | **Dual-PIM architecture:** eliminated CTRL-01, replaced with 2× MA330049 PIMs on PFC-02 and DAB-02 boards. Updated board table, block diagram, §3.5 (archived), §3.6 (PIM power supplies). Removed long signal harnesses S1/S2/S5. Added CAN internal wire, S4' relay harness, PIM socket targets. |
| 0.7 | 2026-02-26 | Manas Pradhan | **Architecture A migration:** AC-ENTRY-03→AC-ENTRY-04 (~247mm, MCB removed). P1a changed to backplane connector. Module is open-frame for cabinet slot. Updated board table, block diagram, AC-Entry references. Added cabinet backplane cross-reference. |
