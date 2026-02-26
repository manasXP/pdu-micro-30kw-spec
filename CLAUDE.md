# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This workspace documents the design of a **30 kW Power Delivery Unit (PDU)** for DC fast EV charging. It is a hardware/power electronics project with an embedded firmware component. The primary deliverables are specifications, research notes, design documentation (Obsidian markdown), and dsPIC33CH512MP506 firmware (C).

## Key Specifications (from `__init.md`)

- **Input:** 3-phase 260–530 VAC, up to 60 A, PF ≥0.99
- **Output:** 150–1000 VDC, 0–100 A, 30 kW constant power
- **Efficiency:** >96% peak; SiC-based designs preferred (>98%)
- **Topology:** Vienna Rectifier PFC + 3-Phase Interleaved DAB DC-DC
- **Controller:** 2× MA330049 PIMs (each dsPIC33CH512MP506): PFC PIM on PFC board, DAB PIM on DAB board
- **Stacking:** 5 modules via CAN-FD bus (2 nodes/module, 10 total) → 150 kW total
- **Standards:** IEC 61851-23, UL 2202, CE; OCPP 1.6, ISO 15118

## Repositories

| Repo | Local Path | GitHub |
|------|-----------|--------|
| **pdu-micro-docs** | This workspace (Obsidian vault) | https://github.com/manasXP/pdu-micro-docs |
| **pdu-pfc-firmware** | `~/Documents/pdu-pfc-firmware` | https://github.com/manasXP/pdu-pfc-firmware |
| **pdu-dab-firmware** | `~/Documents/pdu-dab-firmware` | https://github.com/manasXP/pdu-dab-firmware |

## Workspace Structure

| Path | Purpose |
|------|---------|
| `__init.md` | Project definition and full specifications |
| `docs/` | Structured design documentation |
| `research/` | Research notes, component evaluations, reference designs |
| `sim/` | DAB power transfer and ZVS analysis scripts (Python + SPICE) |
| `CLAUDE.md` | This file — workspace context for Claude Code |

## Firmware Structure (Two Independent Projects)

**`pdu-pfc-firmware`** — PFC PIM (MA330049 #1):
- Slave core: PFC dq-frame current control (PG1-PG3, 140 kHz)
- Master core: System FSM (11 states), bus voltage loop, relay/contactor/fan control, CAN-FD (inter-module master + intra-module to DAB), diagnostics

**`pdu-dab-firmware`** — DAB PIM (MA330049 #2):
- Master core: DAB phase-shift control (PG1-PG6, 100 kHz), CC/CV loop, DAB FSM (6 states), CAN-FD (intra-module slave)
- Slave core: Available for high-priority ISR or unused

Both share a common CAN protocol header (`pdu_can_protocol.h`).

## Working in This Workspace

- Follow the Obsidian conventions from the vault-level `CLAUDE.md` (wiki links, tags, frontmatter)
- Use `docs/` for structured deliverables (topology analysis, BOM, schematics, control design)
- Use `research/` for component datasheets summaries, vendor comparisons, reference design notes
- Link between notes with `[[Note Name]]` to build a connected knowledge graph
- When creating new notes, consider numbered prefixes in `docs/` for ordering (e.g., `01-Topology/`, `02-Control/`)

## Domain Context

Key technical domains involved:
- **Power electronics:** Vienna rectifier / 3-phase PFC (MSCSM120VR1M16CTPAG SiC module), Dual Active Bridge (DAB) DC-DC (24× MSC080SMA120B SiC MOSFETs), phase-shift modulation
- **Controller:** 2× custom PIM-equivalent (dsPIC33CH512MP506, 51×38.5mm, ~47mm above board, same board for both roles). PFC PIM: slave=PFC current control (PG1-PG3), master=system FSM + CAN. DAB PIM: slave=DAB phase-shift (PG1-PG6), master=CC/CV + CAN. Custom PIM routes all 8 PGs to edge (COTS MA330049 missing PG5). ~$17.50 each @100. MPLAB X + MCC toolchain
- **Control:** Digital control (DSP/MCU), CC/CV charging modes, soft-start via phase-shift ramp, current sharing
- **Communications:** CAN-FD bus (intra-module PFC↔DAB at 1kHz + inter-module stacking), OCPP 1.6 / ISO 15118 via external SECC
- **Thermal:** Single ~400×280mm heatsink, forced-air cooling, thermal derating above 55°C
- **Safety/EMC:** Surge, OVP, OCP, OTP, short-circuit protection; EN 61000-series EMC; per-slot D-curve 63A MCB on cabinet backplane

## Board Architecture (3-Board + 2 PIMs + DIN-Rail PSU, Open-Frame Module for Cabinet)

| Board | Designation | Dimensions | Layers | Mounting | Key Functions |
|-------|------------|------------|--------|----------|---------------|
| AC-Entry | AC-ENTRY-04 | ~247×130mm | 4L | Vertical, in cabinet slot | Power entry (3× HE1AN-Q-DC24V relays), EMI filter (MCB moved to cabinet backplane) |
| PFC | PFC-02 | ~250×180mm | 6L | Heatsink-mounted | Vienna PFC, DC bus caps, output contactor, **PFC PIM** (MA330049 #1), CAN transceiver, fan buck |
| DAB | DAB-02 | 250×180mm | 6L | Heatsink-mounted | 3-phase interleaved DAB converter, **DAB PIM** (custom PIM-equiv #2, 51×38.5mm), CAN transceiver |
| ~~Controller~~ | ~~CTRL-01~~ | — | — | **Eliminated** | 2× custom PIM-equiv ($17.50 each, routes all 8 PGs incl PG5) |
| DIN-Rail PSU | WDR-120-24 | ~40×125×114mm | — | Per-module or cabinet-level | Meanwell 24V/5A/120W centralized SELV supply, feeds 24V DC bus to 3 boards |
| Cabinet Backplane | — | 5-slot | — | Cabinet | Per-slot MCBs (D-curve 63A), AC/DC bus distribution, CAN bus, fan tray |

**Form factor:** Open-frame module (~440×320×120mm, ~12 kg) for managed cabinet (Architecture A)
**Cabinet:** 5 slots, per-slot D-curve 63A MCBs, shared fan tray, DC output aggregation (see `docs/13-Cabinet Backplane Design.md`)
**Heatsink:** Single ~400×280mm shared by PFC and DAB boards (module-level component)
