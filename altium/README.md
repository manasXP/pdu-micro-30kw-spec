# PDU-Micro Altium Designer Projects

Multi-board Altium Designer workspace for the 30 kW PDU-Micro power delivery unit.

## Workspace Structure

Open `PDU-Micro.DsnWrk` in Altium Designer to load all 4 board projects.

| Project | Board | Description |
|---------|-------|-------------|
| `PDU-AC-Entry.PrjPcb` | AC-ENTRY-01 | EMI filter + surge/inrush + Vienna PFC + DC bus caps |
| `PDU-DC-DC.PrjPcb` | DC-DC-01 | 3-phase interleaved DAB with 24× SiC MOSFETs |
| `PDU-Control.PrjPcb` | CTRL-01 | dsPIC33CH512MP506, sensing, gate driver interfaces |
| `PDU-Interface.PrjPcb` | IF-01 | CAN-FD, OCPP/Ethernet, status LEDs, aux PSU |

## Schematic Sheets

### AC-Entry (7 sheets)
- `AC-Entry-Top` — Top-level block diagram
- `EMI-Filter` — Common-mode + differential-mode EMI filter
- `Surge-Inrush` — MOV surge protection, NTC inrush limiter, precharge relay
- `Vienna-PFC` — MSCSM120VR1M16CTPAG SiC module, PFC power stage
- `DC-Bus-Capacitors` — DC bus capacitor bank (800V nominal)
- `Gate-Drivers-PFC` — Isolated gate drivers for Vienna rectifier
- `Connectors-AC-Entry` — Board-to-board power connectors, harness interface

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

### Interface (6 sheets)
- `Interface-Top` — Top-level block diagram
- `CAN-FD-Bus` — External CAN-FD for 5-module stacking
- `OCPP-Ethernet` — Ethernet PHY, RJ45, OCPP 1.6 interface
- `Status-LEDs` — System status, fault indicators
- `External-Connectors` — DC output terminals, AC input terminals, PE
- `Aux-PSU` — Auxiliary power supply (standby, fan, relay drivers)

## Libraries

The `Libraries/` folder holds project-specific schematic symbols and PCB footprints. Prefer Altium Manufacturer Part Search for standard components; add custom parts here only when needed.

## Output Jobs

Output job files in `OutputJobs/` define Gerber, BOM, pick-and-place, PDF schematic, and 3D STEP export configurations per board.

## Getting Started

1. Install Altium Designer 24+
2. Open `PDU-Micro.DsnWrk`
3. Right-click each project → "Add Existing to Project" to link schematic/PCB files as they are created
4. Use Altium's Multi-Board Assembly feature to define inter-board connections
