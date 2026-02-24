---
tags: [PDU, PCB, layout, multi-board, SiC, dsPIC33CH, DAB, Microchip]
created: 2026-02-22
status: draft
---

# 07 – PCB Layout: Multi-Board Architecture for 30 kW PDU

> [!summary] Overview
> PCB layout documentation for the 30 kW PDU, organized as a **4-board architecture plus a DIN-rail industrial PSU (Meanwell WDR-120-24)**. Each board is independently designed, fabricated, and testable, interconnected by power bus bars and signal harnesses. The AC-Entry board (AC-ENTRY-02) is a compact ~280x130 mm vertical front-panel board carrying AC input protection, EMI filtering, and a DIN-rail MCB, with the Controller board piggyback-mounted on its rear. The PFC board (PFC-01) is a new ~250x180 mm heatsink-mounted board carrying the Vienna PFC (MSCSM120VR1M16CTPAG), DC bus capacitors, and DC output contactor — a partial un-merger of the former AC-ENTRY-01 that separates the high-power PFC stage from the AC-entry/EMI section. Layout guidelines address SiC switching transients (20–35 kV/us dV/dt, 5–15 A/ns dI/dt), safety isolation (IEC 62368-1), and EN 55032 Class B EMC compliance.

## 1. Board Architecture

| Board | Function | Layers | Size (mm) | Cu Weight |
|-------|----------|--------|-----------|-----------|
| **[[07-PCB-Layout/AC-Entry/__init\|AC-Entry]]** | AC input protection (NTC, bypass relay), EMI filter, DIN-rail MCB; Controller piggyback mount | 4 | ~280 x 130 | 2 oz |
| **[[07-PCB-Layout/PFC/__init\|PFC]]** | Vienna PFC (MSCSM120VR1M16CTPAG), DC bus caps, DC output contactor | 6 | ~250 x 180 | 3 oz outer, 2/1 oz inner |
| **[[07-PCB-Layout/DC-DC/__init\|DC-DC]]** | DAB DC-DC converter — primary bridges, transformers, secondary bridges, output caps | 6 | 250 x 180 | 2 oz |
| **[[07-PCB-Layout/Controller/__init\|Controller]]** | dsPIC33CH512MP506, CAN bus, analog signal conditioning, OCPP/ISO 15118 | 4 | 120 x 100 | 1 oz |
| **DIN-Rail PSU** (WDR-120-24) | Centralized 24 VDC / 5 A (120 W) SELV supply; feeds 24V DC bus to all boards; per-board isolated DC-DC modules derive gate drive and logic rails | — | 40 x 125 x 114 | — |

See [[00-Board Partitioning]] for inter-board connector pinouts, harness design, and grounding strategy. See [[07-PCB-Layout/AC-Entry/00-Merger Rationale|Merger Rationale]] for the original Power Entry + AC-DC merger and the subsequent partial un-merger into AC-Entry + PFC.

## 2. System Block Diagram

```
  AC Input       ┌──────────────────────────┐  P1b (Bus Bar)  ┌───────────────────┐
  3ph 530 VAC ──→│      AC-Entry Board      │ ===530VAC====→  │     PFC Board     │
  60 A      P1a  │  AC-ENTRY-02 (~280x130)  │     60 A        │  PFC-01 (~250x180)│
                 │  Vertical, front panel    │                 │  Heatsink-mounted │
                 │                           │                 │                   │
                 │  [NTC/Relay] [EMI] [MCB]  │                 │  [Vienna PFC]     │
                 └──────┬───────────────────┘                 │  [DC Bus Caps]    │
                     S4 │  Controller                          │  [Contactor]      │
                 ┌──────┴───────────────────┐                 └──┬───────────┬────┘
                 │    Controller Board       │            S1,S5 │           │
                 │    (piggyback on AC-Entry)│←──────────────────┘   P2 Bus │ 920V
                 │    dsPIC33CH512MP506      │                       Bar    │ 40A
                 └──────┬───────────────────┘                       ┌──────┴──────┐
                     S2 │                                           │  DC-DC Board │
                        │                                           │  DAB-01      │
                        └──────────────────────────────────────────→│  (250x180)   │
                                                                    └──────┬───────┘
  DC Output    ┌────────────────────┐                          P3a │ 100A
  150-1000 VDC │    PFC Board       │←─────────────────────────────┘
  100 A   P3b←─│  [Contactor] out   │  (pre-contactor return)
               └────────────────────┘

               ┌──────────────────┐
               │  DIN-Rail PSU    │ ── 24V DC Bus → PFC Board (on-board DC-DC → gate drive)
               │  WDR-120-24     │ ── 24V DC Bus → DC-DC Board (3× on-board DC-DC → gate drive)
               │  (40×125×114)    │ ── 24V DC Bus → Controller (DC-DC→5V, LDO→3.3V, Buck→12V)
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
| [[07-PCB-Layout/AC-Entry/__init\|AC-Entry Overview]] | Board overview | ~280x130 mm, 4-layer, 2 oz; 3 zones (Power Entry, EMI, MCB); vertical front-panel orientation |
| [[07-PCB-Layout/AC-Entry/00-Merger Rationale\|Merger Rationale]] | Trade-off analysis | Original Power Entry + AC-DC merger; un-merger addendum explaining PFC split-off |
| [[07-PCB-Layout/AC-Entry/01-Stack-Up and Layer Assignment\|AC-Entry Stack-Up]] | Stack-up and layer assignment | 4-layer, 2 oz, simplified for EMI filter and protection only |
| [[07-PCB-Layout/AC-Entry/05-EMI-Aware Layout\|AC-Entry EMI]] | EMI-aware layout | CM current, filter separation, MCB placement |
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

### 3.4 DC-DC Board (DAB Converter)

| Doc | Title | Key Focus |
|-----|-------|-----------|
| [[07-PCB-Layout/DC-DC/__init\|DC-DC Overview]] | Board overview | 250x180 mm, 6-layer, series inductance strategy |
| [[07-PCB-Layout/DC-DC/01-Stack-Up and Layer Assignment\|DC-DC Stack-Up]] | Stack-up and layer assignment | High-current primary and secondary, transformer cutout |
| [[07-PCB-Layout/DC-DC/02-Power Loop Analysis\|DC-DC Power Loops]] | Power loop analysis | Primary loop <=8 nH (critical!), secondary <=12 nH — secondary has active switches, loop inductance equally critical |
| [[07-PCB-Layout/DC-DC/03-Gate Driver Layout\|DC-DC Gate Drivers]] | Gate driver layout | Primary H-bridge + secondary active bridge drivers |
| [[07-PCB-Layout/DC-DC/04-Thermal Layout\|DC-DC Thermal]] | Thermal layout | Transformer thermal interface, active bridge heatsinking |
| [[07-PCB-Layout/DC-DC/05-EMI-Aware Layout\|DC-DC EMI]] | EMI-aware layout | Series inductance shielding, output cable EMI |
| [[07-PCB-Layout/DC-DC/06-Creepage and Clearance\|DC-DC Creepage]] | Creepage and clearance | Primary-secondary 4 kV isolation, output 1000 VDC |

### 3.5 Controller Board

| Doc | Title | Key Focus |
|-----|-------|-----------|
| [[07-PCB-Layout/Controller/__init\|Controller Overview]] | Board overview | 120x100 mm, 4-layer, MCU pinout; piggyback-mounted on AC-Entry |
| [[07-PCB-Layout/Controller/01-Stack-Up and Layer Assignment\|Controller Stack-Up]] | Stack-up and layer assignment | 4-layer digital-grade, solid GND plane |
| [[02-Signal Integrity\|Signal Integrity]] | Signal integrity | ADC routing, HS-PWM signals, analog guard rings |
| [[03-Communication Interfaces\|Communication]] | Communication interfaces | CAN bus, OCPP/ISO 15118 PHY, connectors |
| [[04-Power Distribution\|Power Distribution]] | Power distribution | 3.3 V / 5 V rails, decoupling, LDO placement |
| [[05-EMC and Grounding\|EMC and Grounding]] | EMC and grounding | Digital/analog ground, connector filtering, ESD |

### 3.6 Distributed Power Architecture (DIN-Rail PSU + On-Board Modules)

The centralized AUX-PSU-02 board has been **eliminated** and replaced with:

| Component | Location | Function |
|-----------|----------|----------|
| Meanwell WDR-120-24 | DIN rail in enclosure (near front panel) | 180–550 VAC → 24 VDC / 5 A (120 W) centralized SELV supply |
| Mornsun QA2403C-R3S (×1) | PFC board | 24V → +18V/−5V isolated gate drive for 3× MCP14700 |
| Mornsun QA2403C-R3S (×3) | DC-DC board (one per phase) | 24V → +18V/−5V isolated gate drive for 4× MCP14700 per phase |
| Isolated DC-DC 24V→5V | Controller board | Logic supply; LDO derives +3.3V digital |
| Buck 24V→12V | Controller board | Fan supply only (relay coils powered locally on AC-Entry from P6) |
| LM393 UV comparators (×4) | PFC + DC-DC boards | Gate drive undervoltage detection → FAULT lines |

See [[00-Board Partitioning]] §4.6 for the 24V DC bus harness specification. See [[Components/07-Total Component Cost|Total Component Cost]] for BOM details.

## 4. Design Targets Summary

| Parameter | Target | Board | Rationale |
|-----------|--------|-------|-----------|
| Vienna PFC loop L_loop | <=10 nH | PFC | Overshoot <170 V at 10 A/ns on 1200 V devices |
| DAB primary loop L_loop (PCB) | <=8 nH | DC-DC | Package L (~24 nH) dominates; total <=34 nH for 1200 V margin |
| DAB secondary loop L_loop | <=12 nH | DC-DC | Secondary has active switches — wide pours for 33 A/phase, low loop L critical for ZVS transitions |
| Gate loop inductance | <5 nH | PFC, DC-DC | dV/dt immunity and Miller clamp effectiveness |
| Switching node area (PFC) | <=1 cm^2 | PFC | CM noise proportional to dV/dt x area |
| Switching node area (DAB) | <=1.5 cm^2 | DC-DC | CM noise proportional to dV/dt x area |
| EMI filter to power stage gap | >=20 mm | AC-Entry | Per [[05-EMI Filter Design]] risk table |
| P1b bus bar parasitic inductance | <8 nH | AC-Entry to PFC | Minimize AC-side inductance between EMI filter output and PFC input |
| DC bus bus bar inductance (P2) | <5 nH | PFC to DC-DC | Avoid additional overshoot at DAB input |
| Creepage (AC input to PE) | 10 mm | AC-Entry, PFC | IEC 62368-1, PD2, IIIb, reinforced |
| Creepage (DC bus to PE) | 14 mm | PFC, DC-DC | IEC 62368-1, 920 VDC, reinforced |
| Creepage (DC output to PE) | 15 mm | PFC, DC-DC | IEC 62368-1, 1000 VDC, reinforced |
| Creepage (AC zone to DC bus) | >=20 mm | PFC | Reinforced insulation, PCB slot |
| Creepage (DC bus to DC output) | >=20 mm | PFC | Reinforced insulation, PCB slot |
| Primary-secondary isolation | 4 kV hipot | DC-DC | Reinforced insulation per IEC 62368-1 |
| Signal harness length | <=200 mm | All | Minimize EMI pickup and propagation delay |

> [!note] DAB ZVS Advantage
> The DAB topology achieves zero-voltage switching (ZVS) across most of the operating range through phase-shift control. Unlike a half-bridge LLC, no RC snubber is mandatory at the primary switches. However, the secondary bridge now contains active switches (not diodes), so secondary loop inductance is equally critical — see [[07-PCB-Layout/DC-DC/02-Power Loop Analysis|DC-DC Power Loop Analysis]] for full analysis.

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
| 0.4 | 2026-02-24 | Manas Pradhan | Partial un-merger: AC-ENTRY-01 split into AC-Entry (AC-ENTRY-02, 4L, ~280x130mm, vertical front-panel) + PFC (PFC-01, 6L, ~250x180mm, heatsink-mounted); 4->5 board architecture; Aux-PSU elongated to ~180x60mm heatsink-mounted; Controller piggyback on AC-Entry; added P1b parasitic inductance target; updated block diagram, design targets, and cross-references |
| 0.5 | 2026-02-24 | Manas Pradhan | Aux PSU elimination: replaced AUX-PSU-02 board with Meanwell WDR-120-24 DIN-rail PSU + 24V DC bus + per-board isolated DC-DC modules. Updated board table, block diagram, §3.6, design targets. Removed P4/P5 from cross-references. |
