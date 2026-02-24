# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This workspace documents the design of a **30 kW Power Delivery Unit (PDU)** for DC fast EV charging. It is a hardware/power electronics project with an embedded firmware component. The primary deliverables are specifications, research notes, design documentation (Obsidian markdown), and dsPIC33CH512MP506 firmware (C).

## Key Specifications (from `__init.md`)

- **Input:** 3-phase 260–530 VAC, up to 60 A, PF ≥0.99
- **Output:** 150–1000 VDC, 0–100 A, 30 kW constant power
- **Efficiency:** >96% peak; SiC-based designs preferred (>98%)
- **Topology:** Vienna Rectifier PFC + 3-Phase Interleaved DAB DC-DC
- **Controller:** dsPIC33CH512MP506 dual-core (master=DAB, slave=PFC)
- **Stacking:** 5 modules via CAN bus → 150 kW total
- **Standards:** IEC 61851-23, UL 2202, CE; OCPP 1.6, ISO 15118

## Repositories

| Repo | Local Path | GitHub |
|------|-----------|--------|
| **pdu-micro-docs** | This workspace (Obsidian vault) | https://github.com/manasXP/pdu-micro-docs |
| **pdu-micro-firmware** | `~/Documents/pdu-micro-firmware` | https://github.com/manasXP/pdu-micro-firmware |

The firmware repo includes `pdu-micro-docs` as a git submodule at `docs/`.

## Workspace Structure

| Path | Purpose |
|------|---------|
| `__init.md` | Project definition and full specifications |
| `docs/` | Structured design documentation |
| `research/` | Research notes, component evaluations, reference designs |
| `sim/` | DAB power transfer and ZVS analysis scripts (Python + SPICE) |
| `CLAUDE.md` | This file — workspace context for Claude Code |

## Firmware Structure (`~/Documents/pdu-micro-firmware`)

| Path | Purpose |
|------|---------|
| `src/` | MPLAB X project, main.c, system config |
| `src/StateMachine/` | 10-state application FSM |
| `src/Control/` | PFC dq-frame control, DAB phase-shift control, PI controllers |
| `src/ADC/` | Dual-core ADC pipeline, DMA, software filters |
| `src/Protection/` | Fault state machine, HS-PWM fault inputs, thermal derating |
| `src/CAN/` | CAN-FD protocol, master FSM, 5-module stacking |
| `src/PowerSequence/` | Soft-start (phase-shift ramp), shutdown, light-load mode |
| `src/Diagnostics/` | UART CLI, fault logging, calibration |
| `Makefile` | XC16 compiler build (`make all`, `make flash`, `make lint`) |

## Working in This Workspace

- Follow the Obsidian conventions from the vault-level `CLAUDE.md` (wiki links, tags, frontmatter)
- Use `docs/` for structured deliverables (topology analysis, BOM, schematics, control design)
- Use `research/` for component datasheets summaries, vendor comparisons, reference design notes
- Link between notes with `[[Note Name]]` to build a connected knowledge graph
- When creating new notes, consider numbered prefixes in `docs/` for ordering (e.g., `01-Topology/`, `02-Control/`)

## Domain Context

Key technical domains involved:
- **Power electronics:** Vienna rectifier / 3-phase PFC (MSCSM120VR1M16CTPAG SiC module), Dual Active Bridge (DAB) DC-DC (24× MSC080SMA120B SiC MOSFETs), phase-shift modulation
- **Controller:** dsPIC33CH512MP506 dual-core DSC — master core (DAB + system) + slave core (PFC), HS-PWM module (PG1–PG8, 250 ps resolution), MPLAB X + MCC toolchain
- **Control:** Digital control (DSP/MCU), CC/CV charging modes, soft-start via phase-shift ramp, current sharing
- **Communications:** CAN-FD bus (inter-module), OCPP 1.6 (cloud), ISO 15118 (vehicle)
- **Thermal:** Single ~400×280mm heatsink, forced-air cooling, thermal derating above 55°C
- **Safety/EMC:** Surge, OVP, OCP, OTP, short-circuit protection; EN 61000-series EMC; internal D-curve 63A MCB on AC-Entry board

## Board Architecture (4-Board + DIN-Rail PSU, 3U Rack)

| Board | Designation | Dimensions | Layers | Mounting | Key Functions |
|-------|------------|------------|--------|----------|---------------|
| AC-Entry | AC-ENTRY-02 | ~280×130mm | 4L | Vertical, behind front panel | Power entry (3× HE1AN-Q-DC24V relays, local P6 24V bus), EMI filter (Zone A), MCB, Controller piggyback |
| PFC | PFC-01 | ~250×180mm | 6L | Heatsink-mounted | Vienna PFC, DC bus caps, output contactor |
| DC-DC | DAB-01 | 250×180mm | 6L | Heatsink-mounted | 3-phase interleaved DAB converter |
| Controller | CTRL-01 | 120×100mm | 4L | Piggyback on AC-Entry back face | dsPIC33CH512MP506, CAN, PLC, sensing |
| DIN-Rail PSU | WDR-120-24 | ~40×125×114mm | — | DIN rail, near front panel | Meanwell 24V/5A/120W centralized SELV supply, feeds 24V DC bus to all 4 boards |

**Enclosure:** 482×320×133.5mm (3U 19" rack-mount)
**Heatsink:** Single ~400×280mm shared by PFC and DC-DC boards
