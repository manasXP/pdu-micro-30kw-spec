# 30 kW Power Delivery Unit (PDU) — Design Documentation

Design documentation for a **30 kW DC fast-charging power module** intended for EV charging infrastructure. The module converts 3-phase AC to adjustable high-voltage DC, and 5 units stack via CAN bus to deliver 150 kW.

> **Rev 1.1 (2026-04-22)** — **Removed 3× PIC16F1764 primary-side auxiliary MCUs + V_BUS sense chain.** All three DAB legs share the same 750 V DC bus; V_BUS is now sourced from the PFC's intra-module CAN-FD broadcast. DC-DC MCU count 7 → **4** (1 supervisor + 3 leg slaves). BOM savings ≈ $12–15/module. Retires XC8 toolchain. Firmware-repo + KiCad updates tracked as follow-on work.
>
> **Rev 1.0 (2026-04-22)** — **DC-DC re-migrated to 3-leg interleaved DAB** per Microchip 11 kW dsPIC33 DAB Demonstration Application (DS70005603A). Three single-phase DAB legs bus-paralleled, PWM phase-shifted 120°, ~10 kW/leg. Output ceiling raised **650 V → 900 V** (covers 400 V- and 800 V-class EVs). DC bus bumped 700 V → 750 V nominal. Per-leg dsPIC33CK256MP506 + supervisor dsPIC33CK256MP506; hardware inherently bidirectional (V2G firmware-disabled). Peak efficiency target lifted to > 97 % system. PFC (Vienna per MSCSICPFC/REF5) unchanged.
>
> **Rev 0.9** — PFC realigned to Microchip MSCSICPFC/REF5 (DS50002952B): discrete 700 V mSiC + dsPIC33AK. DC-DC Polymorphic retained (later superseded by Rev 1.0).
>
> **Rev 0.8** — DC-DC migrated to Polymorphic. Output narrowed 150–650 V. V2G dropped. (Superseded by Rev 1.0.)

## Key Specifications

| Parameter   | Value                                                       |
| ----------- | ----------------------------------------------------------- |
| Input       | 3-phase 260–530 VAC, up to 60 A, PF ≥ 0.99                 |
| Output      | **150–900 VDC, 0–60 A**, 30 kW constant power 500–900 V; current-limited below 500 V |
| Efficiency  | > 97% peak (PFC 98.6% peak per MSCSICPFC/REF5; DC-DC ~98% peak per DS70005603A)   |
| PFC Topology | Vienna Rectifier — Microchip MSCSICPFC/REF5 (DS50002952B): discrete 700 V mSiC MOSFETs + 1200 V mSiC Schottky diodes |
| DC-DC Topology | **3-leg interleaved Dual Active Bridge (DAB)** — 3× single-phase legs per Microchip 11 kW dsPIC33 DAB Demo (DS70005603A), bus-paralleled, 120° PWM phase-shift, ~10 kW/leg |
| PFC Controller | dsPIC33AK DSC (double-precision FP, HS-PWM, integrated CAN-FD) |
| DC-DC Controllers | 3× dsPIC33CK256MP506 per-leg slaves (SPS phase-shift, ~100 kHz) + 1× dsPIC33CK256MP506 supervisor. V_BUS via PFC intra-module CAN-FD broadcast (no per-leg primary-side sense MCU) |
| DC Bus      | 750 VDC nominal (PFC output → DC-DC input; 700–850 V full-power per DS70005603A) |
| Stacking    | 5 modules via CAN-FD bus → 150 kW                           |
| Form factor | Open-frame module (~480 × 340 × 120 mm, ~12–14 kg) for managed cabinet |
| Cooling     | **Air-cooled** — forced-air, rear-to-front; shared aluminum heatsink (~500 × 320 mm); cabinet fan tray (4× 120 mm, ~200 CFM); no per-module fans (Architecture A) |
| Standards   | IEC 61851-23 (up to 900 V), IEC 62368-1, UL 2202, CE, OCPP 1.6, ISO 15118 |
| V2G         | Hardware-capable (DAB active secondary); firmware-disabled in current programme |

## Multi-Board Architecture

The PDU is split into 4 PCBs + a DIN-rail PSU, housed as an open-frame module in a managed cabinet with a single shared heatsink:

| Board | Designation | Function | Layers | Size | Mount |
|-------|-------------|----------|--------|------|-------|
| **AC-Entry** | AC-ENTRY-04 | AC input protection, EMI filter (MCB on cabinet backplane) | 4 | ~247 × 130 mm | Vertical, in cabinet slot |
| **PFC** | PFC-02 | Vienna PFC (6× 700 V mSiC MOSFETs + 12× 1200 V mSiC Schottky, per MSCSICPFC/REF5 DS50002952B), DC bus caps (750 V nominal), DC output contactor, on-board dsPIC33AK controller | 6 | ~250 × 180 mm | Heatsink, horizontal |
| **DC-DC** | DCDC-02 | 3-leg interleaved DAB per DS70005603A × 3: 24× MSC025SMA120B4, 3× Payton 63166 main TX + 3× Payton 63296 shim inductor, 3× on-board per-leg dsPIC33CK256MP506 slaves on secondary side (V_BUS via PFC CAN-FD; no per-leg primary sense MCU) | 6 | ~460 × 300 mm | Heatsink, horizontal |
| **Controller** | Controller | DC-DC supervisor 1× dsPIC33CK256MP506 (CC/CV outer loop, 3-leg arbitration, 120° SYNC distribution) + intra-module CAN-FD hub (5 nodes: PFC + supervisor + 3 leg slaves) | 4 | ~100 × 80 mm | Piggyback (mounts on PFC-02 or shared with DIN-rail PSU in cabinet) |
| **DIN-Rail PSU** | WDR-120-24 | Meanwell 24V/5A/120W centralized SELV supply | — | ~40 × 125 × 114 mm | DIN rail |

**Estimated module cost:** ~$1,950–2,100 @100 qty, ~$1,500–1,600 @500 qty *(Rev 1.0 DAB migration; DC-DC stage rises from ~$363 Polymorphic to ~$950 DAB due to 24× SiC FETs + 3× magnetics — refreshed BOM pending)*

## Repository Structure

```
pdu-docs/
├── __init.md                          # Project definition and specifications
├── CLAUDE.md                          # Claude Code workspace guidance
│
├── docs/                              # Design documentation
│   ├── 00-Topology Diagrams.md        # Vienna PFC + 3-leg interleaved DAB ASCII
│   ├── 01-Topology Selection.md       # Vienna PFC + 3-leg DAB (Rev 3.0)
│   ├── 02-Magnetics Design.md         # 3× Payton 63166 TX + 3× Payton 63296 shim
│   ├── 03-DAB Power Transfer Analysis.md  # SPS phase-shift, 3-leg ripple cancel
│   ├── 04-Thermal Budget.md           # 24× MSC025 + 6 magnetics loss model
│   ├── 05-EMI Filter Design.md        # EN 55032 Class B, triplen cancel benefit
│   ├── 06-Firmware Architecture.md    # PFC dsPIC33AK + DC-DC supervisor + 3 leg slaves
│   ├── 06-Firmware-Design/            # Firmware implementation details
│   │   ├── __init.md                  # Index and reading order
│   │   ├── 01-Application State Machine.md   # Supervisor + per-leg FSM
│   │   ├── 02-Power-On Sequence and Ramp Control.md   # 3-leg sequential enable, 1 V/ms
│   │   ├── 03-Fault State Machine and Recovery.md     # OVP 950V, per-leg OCP, degraded mode
│   │   ├── 04-DAB Light-Load Mode.md  # Phase-shedding + adaptive F_sw
│   │   ├── 05-CAN Master and Module Stacking.md       # Supervisor ↔ 3 leg slaves
│   │   ├── 06-ADC Pipeline and DMA Configuration.md   # Per-leg V_P/I_P/I_S/V_OUT/I_OUT
│   │   └── 07-Neutral Point Balancing.md  # PFC-only; unchanged
│   ├── 07-BOM and Cost Analysis.md    # Per-module BOM (DS70005603A ×3 + supervisor)
│   ├── 08-Power-On Sequence and Inrush Management.md
│   ├── 09-Protection and Safety.md    # OVP 950V, 900V creepage/clearance, compliance
│   ├── 10-Mechanical Integration.md   # 500×320 mm heatsink, 480×340×120 mm module
│   ├── 13-Cabinet Backplane Design.md # 5-slot cabinet, per-slot MCBs, DC aggregation
│   │
│   └── 07-PCB-Layout/                 # Multi-board PCB layout documentation
│       ├── __init.md                  # Board overview and design targets
│       ├── 00-Board Partitioning.md   # Inter-board interfaces, connectors, grounding
│       ├── AC-Entry/                  # AC input + EMI filter (8 docs)
│       ├── PFC/                       # Vienna PFC + DC bus + contactor (7 docs)
│       ├── DCDC/                      # 3-leg DAB board (7 docs; renamed from DAB/)
│       └── Controller/                # Digital control board (6 docs)
│
│   (Note: Test plans, certification, commissioning, epics, sprints, budget,
│    and risk register live in sibling workspaces — see below.)
│
├── Components/                        # Per-board component lists and cost
│   ├── __init.md                      # Cost summary
│   ├── 01-AC-Entry Board.md
│   ├── 02-PFC Board.md
│   ├── 03-DAB Board.md               # DC-DC board (3-leg DAB per DS70005603A × 3)
│   ├── 04-Controller Board.md        # dsPIC33AK (PFC) + DC-DC supervisor + 3× leg slaves
│   ├── 06-Thermal and Mechanical.md
│   └── 07-Total Component Cost.md
│
├── research/                          # Research notes and trade studies
│   ├── 03-Microchip SiC Device Selection.md
│   ├── 04-SiC Device Thermal Parameters.md
│   ├── 06-dsPIC33CH Controller Architecture.md   # Archived (Rev 0.9)
│   ├── 07-EMC-EMI Limits and Filter Design.md
│   ├── 08-Microchip DAB Reference Design.md      # Active (un-archived in Rev 1.0)
│   ├── 09-Microchip DAB Firmware Reference.md    # Active (un-archived in Rev 1.0)
│   ├── 10-Microchip Vienna PFC Reference Design.md
│   ├── 13-Architecture A Trade Study.md
│   ├── 14-Polymorphic vs 3-Phase DAB Comparison.md   # Verdict reversed in Rev 1.0
│   ├── 15-Microchip Polymorphic DC-DC Reference Design.md  # Archived (Rev 1.0)
│   ├── 16-dsPIC33CK Controller Architecture.md
│   ├── 17-Microchip 11kW DAB Reference Design.md          # NEW (Rev 1.0) — authoritative DAB ref
│   └── MA330049-PIM-Evaluation.md
│
├── sim/                               # Simulation scripts
│   ├── dab_3leg_efficiency_map.py     # Current: 3-leg DAB SPS efficiency + ZVS region
│   ├── polymorphic_efficiency_map.py  # Archived (Rev 1.0)
│   ├── dab_power_transfer.py          # Active (un-archived Rev 1.0)
│   ├── dab_zvs_analysis.py            # Active (un-archived Rev 1.0)
│   ├── dab_efficiency_model.py        # Active (un-archived Rev 1.0)
│   └── gen_excalidraw.py
│
└── KiCAD/                             # PCB design files
```

## Documentation Overview

### Design Documents (`docs/`)

| # | Document | Status |
|---|----------|--------|
| 00 | **Topology Diagrams** — Vienna PFC + 3-leg interleaved DAB | Rev 1.0 |
| 01 | **Topology Selection** — Vienna PFC + 3-leg DAB reference (DS70005603A × 3) | Rev 1.0 |
| 02 | **Magnetics Design** — 3× Payton 63166 TX + 3× Payton 63296 shim | Rev 1.0 |
| 03 | **DC-DC Power Transfer Analysis** — SPS phase-shift, 3-leg ripple cancel | Rev 1.0 |
| 04 | **Thermal Budget** — System losses (~600 W DC-DC), 24× MSC025 + 6 magnetics | Rev 1.0 |
| 05 | **EMI Filter Design** — EN 55032 Class B, triplen harmonic cancellation | Rev 1.0 |
| 06 | **Firmware Architecture** — PFC dsPIC33AK + DC-DC supervisor + 3 leg slaves | Rev 1.0 |
| 06 | **Firmware Design** — Supervisor + leg FSM, ramps, faults, phase-shedding, CAN, ADC | Rev 1.0 |
| 07 | **BOM and Cost Analysis** — ~$1,950 per module @100 qty | Rev 1.0 |
| 07 | **PCB Layout** — Multi-board layout (~35 sub-documents; DCDC/ renamed from DAB/) | Rev 1.0 |
| 08 | **Power-On Sequence** — Startup/shutdown, 1 V/ms ramp, 3-leg sequential enable | Rev 1.0 |
| 09 | **Protection and Safety** — OVP 950 V, 900 V creepage/clearance, compliance | Rev 1.0 |
| 10 | **Mechanical Integration** — 500×320 mm heatsink, 480×340×120 mm module | Rev 1.0 |
| 13 | **Cabinet Backplane Design** — 5-slot cabinet, per-slot MCBs | Rev 0.8 (unchanged) |

**Moved to sibling workspaces (2026-04-22):**

| Content | Sibling workspace |
|---|---|
| Test Plans, Certification, Commissioning Procedure | [`../PDU-Micro-30KW-TCC/`](../PDU-Micro-30KW-TCC/) |
| Epics (EP-01…EP-09), Sprints (SP-01…SP-27), Budget Estimate, Risk Register | [`../PDU-Micro-30KW-PM/`](../PDU-Micro-30KW-PM/) |

### Research Notes (`research/`)

Trade studies and component evaluations supporting the design decisions:
- PFC topology comparison (Vienna vs B6, Swiss, two-level VSI)
- DC-DC topology comparison — **3-leg interleaved DAB re-adopted** (Rev 1.0 reversal; Polymorphic superseded by DS70005603A-based DAB)
- **Microchip 11 kW dsPIC33 DAB Demonstration Application evaluation (DS70005603A)** — authoritative per-leg reference
- Microchip Vienna PFC reference design evaluation (MSCSICPFC/REF5, DS50002952B — discrete SiC + dsPIC33AK variant)
- SiC device selection: discrete 700 V mSiC MOSFETs + 1200 V mSiC Schottky diodes (PFC); MSC025SMA120B4 (DC-DC, 24× per module: 3 legs × 8 FETs)
- dsPIC33AK DSC (PFC, double-precision FP) and dsPIC33CK single-core controller (DC-DC supervisor + 3 leg slaves) architecture
- Architecture A trade study (open-frame module for managed cabinet)
- EMC/EMI limits and filter design methodology

### Simulations (`sim/`)

Python scripts for DC-DC converter analysis:
- **`dab_3leg_efficiency_map.py`** — Current: 3-leg interleaved DAB SPS efficiency map + ZVS region, 150–900 V
- `polymorphic_efficiency_map.py` — Archived (Rev 1.0)
- `dab_power_transfer.py`, `dab_zvs_analysis.py`, `dab_efficiency_model.py` — Un-archived in Rev 1.0; reusable for per-leg analysis

## Firmware Repositories

No active firmware repositories. Previous repos (`pdu-pfc-firmware`, `pdu-dcdc-firmware`) have been deleted from GitHub; to be re-created when implementation resumes.

Planned scope:

| Planned Repo | Controllers | Function |
|------------|-----------|----------|
| **pdu-pfc-firmware** *(to recreate)* | dsPIC33AK (per MSCSICPFC/REF5) | Vienna PFC, 750 V bus setpoint, system FSM, CAN master |
| **pdu-dcdc-firmware** *(to recreate)* | 1× dsPIC33CK256MP506 supervisor + 3× dsPIC33CK256MP506 leg slaves (V_BUS via PFC CAN-FD broadcast) | 3-leg DAB per DS70005603A × 3, CC/CV, 120° phase-lock, CAN-FD |

## Viewing These Documents

This workspace is designed as an [Obsidian](https://obsidian.md/) vault. For the best experience:

1. Open the folder as a vault in Obsidian
2. Navigate using `[[wiki links]]` — all internal links resolve within the vault

The documents are also readable as standard Markdown in any viewer (VS Code, etc.), though `[[wiki links]]` will not be clickable outside Obsidian.

## Author

**Manas Pradhan**

## License

All rights reserved JouleWorX LLP 2025. This documentation is proprietary.
