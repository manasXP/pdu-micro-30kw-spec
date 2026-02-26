# PDU-Micro Altium Designer Projects

Multi-board Altium Designer workspace for the 30 kW PDU-Micro power delivery unit.

## Workspace Structure

Open `PDU-Micro.DsnWrk` in Altium Designer to load all 4 active board projects (Aux PSU eliminated).

| Project | Board | Description |
|---------|-------|-------------|
| `PDU-AC-Entry.PrjPcb` | AC-ENTRY-04 | EMI filter + surge/inrush (~247×130mm, 4L, vertical) — MCB moved to cabinet backplane |
| `PDU-PFC.PrjPcb` | PFC-01 | Vienna PFC (MSCSM120VR1M16CTPAG) + DC bus caps + contactor (~250×180mm, 6L) |
| `PDU-DAB.PrjPcb` | DAB-01 | 3-phase interleaved DAB with 24× SiC MOSFETs (250×180mm, 6L) |
| `PDU-Control.PrjPcb` | CTRL-01 | dsPIC33CH512MP506, sensing, gate driver interfaces (120×100mm, 4L) |
| ~~`PDU-Aux-PSU.PrjPcb`~~ | ~~AUX-PSU-02~~ | **ELIMINATED** — Replaced by distributed power architecture (WDR-120-24 + COTS modules) |

## Schematic Sheets

### AC-Entry (5 sheets)
- `AC-Entry-Top` — Top-level block diagram
- `EMI-Filter` — Common-mode + differential-mode EMI filter
- `Surge-Inrush` — MOV surge protection, NTC inrush limiter, bypass relay
- ~~`MCB-Zone`~~ — **REMOVED** (MCB moved to cabinet backplane per Architecture A)
- `Connectors-AC-Entry` — P1a (AC input), P1b (bus bar to PFC), S4 (Controller relay drives)

### PFC (7 sheets)
- `PFC-Top` — Top-level block diagram
- `Vienna-PFC` — MSCSM120VR1M16CTPAG SiC module, PFC power stage
- `DC-Bus-Capacitors` — DC bus capacitor bank (800V nominal)
- `Gate-Drivers-PFC` — Isolated gate drivers for Vienna rectifier
- `DC-Output-Contactor` — 60A contactor, pre-charge resistor, voltage dividers
- `Connectors-PFC` — P1b (from AC-Entry), P2 (to DC-DC), P3a/P3b (DC output), S1/S5 (Controller)

### DAB (8 sheets)
- `DAB-Top` — Top-level block diagram
- `DAB-Phase-A/B/C` — Full-bridge primary + secondary per phase (8× MSC080SMA120B each)
- `DAB-Transformers` — 3× planar transformer interface, Ls = 47 µH series inductors
- `Gate-Drivers-DAB` — 24× isolated gate drivers
- `Output-Filter` — Output capacitor bank, output contactors
- `Connectors-DAB` — Power bus bars, signal harness

### Control (9 sheets)
- `Control-Top` — Top-level block diagram
- `dsPIC33CH-Core` — MCU, crystal, decoupling, ICSP header
- `Power-Rails` — 3.3V, 5V, 15V isolated rails
- `Voltage-Sensing` — Isolated voltage dividers (AC, DC bus, output)
- `Current-Sensing` — Hall-effect / shunt current sensors
- `Isolated-Gate-Interfaces` — Gate driver signal isolation to power boards
- `CAN-FD-Interface` — CAN-FD transceiver, termination
- `Debug-UART-SWD` — UART header, PICkit 5 debug connector
- `Connectors-Control` — Board-to-board signal connectors

### ~~Aux PSU (5 sheets)~~ — ELIMINATED
~~The AUX-PSU-02 board and its schematic sheets have been eliminated as of 2026-02-24. Replaced by distributed power architecture (Meanwell WDR-120-24 + Mornsun QA2403C-R3S gate drive modules).~~

## Libraries

The `Libraries/` folder holds project-specific schematic symbols and PCB footprints. Prefer Altium Manufacturer Part Search for standard components; add custom parts here only when needed.

## Output Jobs

Output job files in `OutputJobs/` define Gerber, BOM, pick-and-place, PDF schematic, and 3D STEP export configurations per board.

## Getting Started

1. Install Altium Designer 24+
2. Open `PDU-Micro.DsnWrk`
3. Right-click each project → "Add Existing to Project" to link schematic/PCB files as they are created
4. Use Altium's Multi-Board Assembly feature to define inter-board connections
