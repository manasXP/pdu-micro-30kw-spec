# 30 kW Power Delivery Unit (PDU) — Design Documentation

Design documentation for a **30 kW DC fast-charging power module** intended for EV charging infrastructure. The module converts 3-phase AC to adjustable high-voltage DC, and 5 units stack via CAN bus to deliver 150 kW.

## Key Specifications

| Parameter   | Value                                                       |
| ----------- | ----------------------------------------------------------- |
| Input       | 3-phase 260–530 VAC, up to 60 A, PF ≥ 0.99                  |
| Output      | 150–1000 VDC, 0–100 A, 30 kW constant power                 |
| Efficiency  | > 96% peak (SiC-based, targeting > 98%)                     |
| Topology    | Vienna Rectifier PFC + 3-phase interleaved DAB DC-DC        |
| Controller  | dsPIC33CH512MP506 (dual-core, 200 MHz, HS-PWM)              |
| Stacking    | 5 modules via CAN bus → 150 kW                              |
| Form factor | 482 × 320 × 133.5 mm (3U 19" rack), fan-cooled, ~18 kg     |
| Standards   | IEC 61851-23, IEC 62368-1, UL 2202, CE, OCPP 1.6, ISO 15118 |

## Multi-Board Architecture

The PDU is split into 5 separate PCBs interconnected by power bus bars and signal harnesses, housed in a 3U 19" rack enclosure with a single shared heatsink:

| Board | Designation | Function | Layers | Size | Mount |
|-------|-------------|----------|--------|------|-------|
| **AC-Entry** | AC-ENTRY-02 | AC input protection, EMI filter, DIN-rail MCB; Controller piggyback | 4 | ~280 × 130 mm | Vertical, front panel |
| **PFC** | PFC-01 | Vienna PFC (MSCSM120VR1M16CTPAG), DC bus caps, DC output contactor | 6 | ~250 × 180 mm | Heatsink, horizontal |
| **DC-DC** | DAB-01 | DAB DC-DC converter — primary bridges, transformers, secondary bridges, series inductors | 6 | 250 × 180 mm | Heatsink, horizontal |
| **Controller** | CTRL-01 | dsPIC33CH512MP506, CAN bus, analog conditioning, OCPP/ISO 15118 | 4 | 120 × 100 mm | Piggyback on AC-Entry |
| **Aux PSU** | AUX-PSU-02 | Isolated supplies — gate drive (+18 V/−5 V), logic (3.3/5 V), fan (12 V) | 4 | ~180 × 60 mm | Heatsink, horizontal |

## Repository Structure

```
pdu-docs/
├── __init.md                          # Project definition and specifications
├── CLAUDE.md                          # Claude Code workspace guidance
│
├── docs/                              # Design documentation
│   ├── 01-Topology Selection.md       # Vienna PFC + 3-phase interleaved DAB
│   ├── 02-Magnetics Design.md        # DAB transformer, series inductance, DC blocking cap
│   ├── 03-DAB Power Transfer Analysis.md  # DAB power transfer, ZVS boundary, phase-shift map
│   ├── 04-Thermal Budget.md          # Loss breakdown, junction temps, cooling
│   ├── 05-EMI Filter Design.md       # EN 55032 Class B, surge, inrush
│   ├── 06-Firmware Architecture.md   # dsPIC33CH HS-PWM, ADC, control loops
│   ├── 06-Firmware-Design/           # Firmware implementation details (8 docs)
│   │   ├── __init.md                 # Index and reading order
│   │   ├── 01-Application State Machine.md
│   │   ├── 02-Power-On Sequence and Ramp Control.md
│   │   ├── 03-Fault State Machine and Recovery.md
│   │   ├── 04-DAB Light-Load Mode.md
│   │   ├── 05-CAN Master and Module Stacking.md
│   │   ├── 06-ADC Pipeline and DMA Configuration.md
│   │   └── 07-Neutral Point Balancing.md
│   ├── 07-BOM and Cost Analysis.md   # Per-module BOM, cost @ 100/500 qty
│   ├── 08-Power-On Sequence and Inrush Management.md
│   ├── 09-Protection and Safety.md   # OVP/OCP/OTP, insulation, hipot,compliance
│   ├── 10-Mechanical Integration.md  # Enclosure,heatsink,fans,bus bars,assembly
│   │
│   └── 07-PCB-Layout/                # Multi-board PCB layout documentation
│       ├── __init.md                  # 5-board overview and design targets
│       ├── 00-Board Partitioning.md   # Inter-board interfaces, connectors, grounding
│       ├── AC-Entry/                  # AC input + EMI filter + MCB (8 docs)
│       │   ├── __init.md
│       │   ├── 00-Merger Rationale.md
│       │   ├── 01-Stack-Up and Layer Assignment.md
│       │   ├── 02-Power Loop Analysis.md
│       │   ├── 03-Gate Driver Layout.md  (redirect → PFC board)
│       │   ├── 04-Thermal Layout.md
│       │   ├── 05-EMI-Aware Layout.md
│       │   └── 06-Creepage and Clearance.md
│       ├── PFC/                       # Vienna PFC + DC bus + contactor (new)
│       │   └── __init.md
│       ├── DC-DC/                     # DAB converter board (7 docs)
│       │   ├── __init.md
│       │   ├── 01-Stack-Up and Layer Assignment.md
│       │   ├── 02-Power Loop Analysis.md
│       │   ├── 03-Gate Driver Layout.md
│       │   ├── 04-Thermal Layout.md
│       │   ├── 05-EMI-Aware Layout.md
│       │   └── 06-Creepage and Clearance.md
│       ├── Controller/                # Digital control board (6 docs)
│       │   ├── __init.md
│       │   ├── 01-Stack-Up and Layer Assignment.md
│       │   ├── 02-Signal Integrity.md
│       │   ├── 03-Communication Interfaces.md
│       │   ├── 04-Power Distribution.md
│       │   └── 05-EMC and Grounding.md
│       ├── Aux-PSU/                   # Auxiliary power supply board (6 docs)
│       │   ├── __init.md
│       │   ├── 01-Stack-Up and Layer Assignment.md
│       │   ├── 02-Isolated Converter Layout.md
│       │   ├── 03-Thermal Layout.md
│       │   ├── 04-Output Filtering and Regulation.md
│       │   └── 05-Safety and Isolation.md
│       └── (Power-Entry/ and AC-DC/ deprecated — content split across AC-Entry + PFC)
│
│   └── 12-Project-Management/            # Consolidated project management
│       ├── __init.md                     # Epic overview, Gantt, milestones, gate reviews
│       ├── EP-01 Design Review and Procurement.md    (18 stories)
│       ├── EP-02 Rev A Prototype Build.md            (14 stories)
│       ├── EP-03 Firmware Bring-Up.md                (16 stories)
│       ├── EP-04 System Integration.md               (15 stories)
│       ├── EP-05 Rev B Prototype.md                  (12 stories)
│       ├── EP-06 Firmware Maturation.md              (14 stories)
│       ├── EP-07 Certification Prep.md               (13 stories)
│       ├── EP-08 Pre-Production Validation.md        (11 stories)
│       ├── EP-09 Production Release.md               (10 stories)
│       ├── Budget Estimate.md            # $390k–$615k detailed budget
│       ├── Risk Register.md              # 21 risks, 5×5 scoring matrix
│       └── Commissioning Procedure.md    # 7-stage field deployment
│
├── research/                          # Research notes and trade studies
│   ├── 3-Phase PFC Topology Selection.md
│   ├── DC-DC Topology Trade Study.md
│   ├── Commercial Reference Designs Survey.md
│   ├── EMC-EMI Limits and Filter Design.md
│   ├── SiC Device Thermal Parameters.md
│   ├── Microchip Vienna PFC Reference Design.md
│   ├── Microchip DAB Reference Design.md
│   ├── Microchip SiC Device Selection.md
│   └── dsPIC33CH Controller Architecture.md
│
└── sim/                               # Simulation files
    ├── dab_power_transfer.py          # DAB power transfer model
    ├── dab_zvs_analysis.py            # ZVS boundary analysis
    ├── dab_efficiency_model.py        # DAB efficiency vs operating point
    ├── dab_power_transfer.png         # Power transfer curves output
    ├── dab_zvs_analysis.png           # ZVS boundary detail plot
    └── dab_efficiency_model.png       # Efficiency map output
```

## Documentation Overview

### Design Documents (`docs/`)

| # | Document | Status |
|---|----------|--------|
| 01 | **Topology Selection** — Vienna PFC + 3-phase interleaved DAB | Approved |
| 02 | **Magnetics Design** — DAB transformer, series inductance, DC blocking cap | Draft |
| 03 | **DAB Power Transfer Analysis** — Power transfer model, ZVS boundary, phase-shift map | Draft |
| 04 | **Thermal Budget** — System losses, junction temperatures, cooling | Draft |
| 05 | **EMI Filter Design** — EN 55032 Class B, CM/DM filtering | Draft |
| 06 | **Firmware Architecture** — dsPIC33CH512MP506 HS-PWM, control loops, CAN | Draft |
| 06 | **Firmware Design** — Implementation details: state machine, ramps, faults, light-load mode, CAN master, ADC/DMA, NP balance (8 sub-documents) | Draft |
| 07 | **BOM and Cost Analysis** — Component selection, cost at volume | Draft |
| 07 | **PCB Layout** — Multi-board layout across 5 PCBs (~35 sub-documents) | Draft |
| 08 | **Power-On Sequence** — Startup/shutdown, inrush, pre-charge | Draft |
| 09 | **Protection and Safety** — OVP/OCP/OTP, insulation, hipot, compliance | Draft |
| 10 | **Mechanical Integration** — Enclosure, heatsink, fans, bus bars | Draft |
| 12 | **Project Management** — 9 epics (123 stories), Gantt timeline, milestones, gate reviews, budget estimate, risk register, commissioning procedure (13 documents) | Draft |

### PCB Layout (`docs/07-PCB-Layout/`)

The PCB layout section contains **~35 documents** organized by board:

- **AC-Entry Board** (8 docs) — 4-layer 2oz, ~280×130mm vertical, EMI filter, NTC/relay, DIN-rail MCB, Controller piggyback
- **PFC Board** (1 doc) — 6-layer 3oz outer, ~250×180mm, Vienna PFC, DC bus caps, DC output contactor, heatsink-mounted
- **DC-DC Board** (7 docs) — 6-layer, DAB primary loop (≤8 nH, critical margin), 4 kV primary-secondary isolation
- **Controller Board** (6 docs) — 4-layer digital, signal integrity, CAN/OCPP/ISO 15118 interfaces
- **Aux PSU Board** (6 docs) — 4-layer, ~180×60mm elongated, flyback converter, reinforced isolation from 920 VDC bus

### Research Notes (`research/`)

Trade studies and component evaluations supporting the design decisions:
- PFC topology comparison (Vienna vs B6, Swiss, two-level VSI)
- DC-DC topology comparison (LLC vs DAB, PSFB, CLLC, SRC)
- Commercial reference design survey (Wolfspeed, ST, Infineon, onsemi, TI, ADI)
- EMC/EMI limits and filter design methodology
- SiC MOSFET thermal characterization and package comparison
- Microchip Vienna PFC reference design evaluation
- Microchip DAB reference design evaluation
- Microchip SiC device selection and characterization
- dsPIC33CH dual-core controller architecture and peripheral resources

### Simulations (`sim/`)

Python scripts and SPICE netlists for DAB converter verification:
- DAB power transfer analytical model
- ngspice transient simulation and phase-shift sweep
- Power transfer validation (analytical vs SPICE)
- ZVS boundary analysis

## Viewing These Documents

This repository is designed as an [Obsidian](https://obsidian.md/) vault. For the best experience:

1. Clone the repo
2. Open the folder as a vault in Obsidian
3. Navigate using `[[wiki links]]` — all internal links resolve within the vault

The documents are also readable as standard Markdown in any viewer (GitHub, VS Code, etc.), though `[[wiki links]]` will not be clickable outside Obsidian.

## Author

**Manas Pradhan**

## License

All rights reserved JouleWorX LLP 2025. This documentation is proprietary.
