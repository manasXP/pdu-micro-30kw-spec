# PDU-Micro Altium Designer Projects

Multi-board Altium Designer workspace for the 30 kW PDU-Micro power delivery unit.

## Workspace Structure

Open `PDU-Micro.DsnWrk` in Altium Designer to load all 5 board projects.

| Project | Board | Description |
|---------|-------|-------------|
| `PDU-AC-Entry.PrjPcb` | AC-ENTRY-02 | EMI filter + surge/inrush + DIN-rail MCB (~280×130mm, 4L, vertical) |
| `PDU-PFC.PrjPcb` | PFC-01 | Vienna PFC (MSCSM120VR1M16CTPAG) + DC bus caps + contactor (~250×180mm, 6L) |
| `PDU-DC-DC.PrjPcb` | DAB-01 | 3-phase interleaved DAB with 24× SiC MOSFETs (250×180mm, 6L) |
| `PDU-Control.PrjPcb` | CTRL-01 | dsPIC33CH512MP506, sensing, gate driver interfaces (120×100mm, 4L) |
| `PDU-Aux-PSU.PrjPcb` | AUX-PSU-02 | Isolated supplies — gate drive, logic, fan, standby (~180×60mm, 4L) |

## Schematic Sheets

### AC-Entry (5 sheets)
- `AC-Entry-Top` — Top-level block diagram
- `EMI-Filter` — Common-mode + differential-mode EMI filter
- `Surge-Inrush` — MOV surge protection, NTC inrush limiter, bypass relay
- `MCB-Zone` — D-curve 63A 3-pole DIN-rail MCB, DIN rail segment
- `Connectors-AC-Entry` — P1a (AC input), P1b (bus bar to PFC), S4 (Controller relay drives)

### PFC (7 sheets)
- `PFC-Top` — Top-level block diagram
- `Vienna-PFC` — MSCSM120VR1M16CTPAG SiC module, PFC power stage
- `DC-Bus-Capacitors` — DC bus capacitor bank (800V nominal)
- `Gate-Drivers-PFC` — Isolated gate drivers for Vienna rectifier
- `DC-Output-Contactor` — 60A contactor, pre-charge resistor, voltage dividers
- `Connectors-PFC` — P1b (from AC-Entry), P2 (to DC-DC), P3a/P3b (DC output), S1/S5 (Controller)

### DC-DC (8 sheets)
- `DC-DC-Top` — Top-level block diagram
- `DAB-Phase-A/B/C` — Full-bridge primary + secondary per phase (8× MSC080SMA120B each)
- `DAB-Transformers` — 3× planar transformer interface, Ls = 47 µH series inductors
- `Gate-Drivers-DAB` — 24× isolated gate drivers
- `Output-Filter` — Output capacitor bank, output contactors
- `Connectors-DC-DC` — Power bus bars, signal harness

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

### Aux PSU (5 sheets)
- `Aux-PSU-Top` — Top-level block diagram
- `Primary-Flyback` — Isolated flyback converter from DC bus
- `Gate-Drive-Rails` — +18V/−5V × 15 outputs (6 PFC + 9 DAB)
- `Logic-Fan-Standby` — +3.3V, +5V, +12V fan, +24V contactor coil
- `Connectors-Aux-PSU` — P4a/P4b (gate drive), F1–F3 (fans)

## Libraries

The `Libraries/` folder holds project-specific schematic symbols and PCB footprints. Prefer Altium Manufacturer Part Search for standard components; add custom parts here only when needed.

## Output Jobs

Output job files in `OutputJobs/` define Gerber, BOM, pick-and-place, PDF schematic, and 3D STEP export configurations per board.

## Getting Started

1. Install Altium Designer 24+
2. Open `PDU-Micro.DsnWrk`
3. Right-click each project → "Add Existing to Project" to link schematic/PCB files as they are created
4. Use Altium's Multi-Board Assembly feature to define inter-board connections
