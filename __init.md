
**30 kW PDU Design Specification for DC Fast Charger**

A 30 kW Power Delivery Unit (PDU), often implemented as a modular DC charging power module, converts 3-phase AC input to adjustable DC output for EV fast charging, designed for parallel stacking to achieve higher total power like 150 kW with 5 units.evcharging-station+1

## Input Specifications

- Voltage: 260-530 VAC, 3-phase + PE (typically 3P+N+PE at 400/480 VAC).[[evcharging-station](https://www.evcharging-station.com/sale-12796897-1000v-constant-power-ev-charging-module-30-kw-for-dc-fast-charging-station.html)]​
    
- Current: Up to 60 A maximum per module; frequency 45-65 Hz.maxwellpower+1
    
- Power factor: ≥0.99; THDi: ≤5% at full load.[[evcharging-station](https://www.evcharging-station.com/sale-12796897-1000v-constant-power-ev-charging-module-30-kw-for-dc-fast-charging-station.html)]​
    

## Output Specifications

- Rated power: 30 kW (constant power from ~300-1000 VDC).szwinline+1
    
- Voltage range: 150-1000 VDC; current range: 0-100 A.[[evcharging-station](https://www.evcharging-station.com/sale-12796897-1000v-constant-power-ev-charging-module-30-kw-for-dc-fast-charging-station.html)]​
    
- Accuracy: Voltage ±0.5%, current ±1%; ripple <0.5% RMS.[[evcharging-station](https://www.evcharging-station.com/sale-12796897-1000v-constant-power-ev-charging-module-30-kw-for-dc-fast-charging-station.html)]​
    

## Efficiency and Performance

Efficiency exceeds 96% peak, with standby power under 8 W and MTBF >120,000 hours.[[evcharging-station](https://www.evcharging-station.com/sale-12796897-1000v-constant-power-ev-charging-module-30-kw-for-dc-fast-charging-station.html)]​  
Soft start ≤6 s prevents inrush; supports CC/CV modes per IEC 61851.webstore.iec+1

## Stacking and System Integration

Five modules stack in parallel via CAN bus for current sharing (imbalance ≤5%), enabling 150 kW total with smart allocation to 2 dispensers.cyberswitching+1  
Modular slot installation; complies with EN/IEC 61851-23 for DC EVSE up to 1500 VDC.webstore.iec+1

## Physical and Environmental

- Dimensions: ~482 x 320 x 133.5 mm (3U rack, ~17 kg); fan-cooled, noise ≤65 dB.[[evcharging-station](https://www.evcharging-station.com/sale-12796897-1000v-constant-power-ev-charging-module-30-kw-for-dc-fast-charging-station.html)]​
    
- Temperature: -30°C to +55°C full load; IP20 enclosure (NEMA 3S/IP54 options).esolutions.free2move+1
    
- Protections: Over/under voltage, current, temperature, short circuit, surge; certifications CE, UL 2202.[[evcharging-station](https://www.evcharging-station.com/sale-12796897-1000v-constant-power-ev-charging-module-30-kw-for-dc-fast-charging-station.html)]​
    

## Communication and Safety

CAN protocol for module coordination; OCPP 1.6, ISO 15118 support in full system.esolutions.free2move+1
For medical/precision applications like your robotics work, prioritize SiC-based designs (e.g., >98% efficiency) and MISRA-compliant controls for reliability.[[wolfspeed](https://www.wolfspeed.com/products/power/reference-designs/crd30dd12n-k/)]​

## Design Documents

- [[01-Topology Selection]] -- **Vienna PFC + 3-Phase Interleaved DAB** (approved)
- [[02-Magnetics Design]] -- DAB transformer, series inductance, and DC blocking capacitor design (draft)
- [[03-DAB Power Transfer Analysis]] -- DAB power transfer analysis, ZVS boundary verification, phase-shift operating map
- [[04-Thermal Budget]] -- System loss breakdown, junction temperatures, cooling design (draft)
- [[05-EMI Filter Design]] -- Input EMI filter for EN 55032 Class B, surge protection, inrush limiting (draft)
- [[06-Firmware Architecture]] -- dsPIC33CH512MP506 firmware: HS-PWM resource map, dual-core ADC, Vienna PFC dq control, DAB phase-shift, CAN stacking protocol, protection, OCPP/ISO 15118 interface
- [[__Workspaces/PDU-ST/docs/06-Firmware-Design/__init|06-Firmware Design]] -- Implementation details: application state machine, power-on sequencing, fault recovery, DAB light-load mode, CAN master stacking, ADC/DMA pipeline, neutral point balancing (7 sub-documents)
- [[10-Mechanical Integration]] -- Enclosure design, 5-board mounting, heatsink attachment, bus bar routing, airflow path, fan system, connector panel layout, assembly sequence
- [[07-BOM and Cost Analysis]] -- Per-module BOM, cost breakdown @100/@500 qty, procurement notes, alternates
- [[Components/__init|Components]] -- Board-wise component selection, quantities, and cost analysis: [[Components/01-AC-Entry Board|AC-Entry]], [[Components/02-PFC Board|PFC]], [[Components/03-DC-DC Board|DC-DC]], [[Components/04-Controller Board|Controller]], [[Components/05-Aux PSU Board|Aux PSU]], [[Components/06-Thermal and Mechanical|Thermal & Mechanical]], [[Components/07-Total Component Cost|Total Cost]]
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/__init|07-PCB Layout]] -- 5-board architecture: [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry]] (EMI + power entry + MCB), [[__Workspaces/PDU-ST/docs/07-PCB-Layout/PFC/__init|PFC]] (Vienna PFC + DC bus + contactor), [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/__init|DC-DC]] (DAB), [[__Workspaces/PDU-ST/docs/07-PCB-Layout/Controller/__init|Controller]], [[__Workspaces/PDU-ST/docs/07-PCB-Layout/Aux-PSU/__init|Aux-PSU]]; 6-layer stack-ups, power loop optimization, gate driver layout, thermal management, EMI-aware routing, creepage/clearance
- [[08-Power-On Sequence and Inrush Management]] -- Startup/shutdown sequence, inrush analysis, NTC pre-charge, output contactor, cold-start verification
- [[09-Protection and Safety]] -- OVP/OCP/OTP/short-circuit/ground-fault protection design, insulation coordination, surge immunity, hipot requirements, safety compliance matrix (IEC 61851-23, IEC 62368-1, UL 2202)
- [[__Workspaces/PDU-ST/docs/11-Test-Plan/__init|11-Test Plan]] -- Board-level test procedure (lab bring-up, per-board pass/fail criteria), end-to-end test plan (requirements traceability, type tests per standards, environmental qualification, HALT/burn-in, communication validation, charging profiles, production test spec, certification matrix)
- [[__Workspaces/PDU-ST/docs/12-Project-Management/__init|12-Project Management]] -- 9 epics, 123 stories across all disciplines: design review, prototype build, firmware bring-up, system integration, Rev B, firmware maturation, certification, validation, production release. Includes [[Budget Estimate]], [[Risk Register]], [[Commissioning Procedure]], Gantt timeline, milestones, and gate review process

## Repositories

| Repo | URL | Contents |
|------|-----|----------|
| **pdu-micro-docs** | https://github.com/manasXP/pdu-micro-docs | Design documentation, project management (this workspace) |
| **pdu-micro-firmware** | https://github.com/manasXP/pdu-micro-firmware | dsPIC33CH512MP506 embedded C — HS-PWM, PFC/DAB control, CAN stacking, OCPP interface |

> [!note] Workspace sync
> This Obsidian vault syncs via iCloud. The `pdu-micro-docs` git repo tracks the same workspace folder for version control and collaboration.

## Research

- [[01-3-Phase PFC Topology Selection]] -- Vienna rectifier vs B6, Swiss rectifier, two-level VSI
- [[02-DC-DC Topology Trade Study]] -- LLC vs DAB vs PSFB vs CLLC vs SRC
- [[05-Commercial Reference Designs Survey]] -- Wolfspeed, ST, Infineon, onsemi, TI, ADI platforms
- [[10-Microchip Vienna PFC Reference Design]] -- Microchip Vienna PFC reference design evaluation
- [[08-Microchip DAB Reference Design]] -- Microchip DAB reference design evaluation
- [[03-Microchip SiC Device Selection]] -- Microchip SiC MOSFET selection and characterization
- [[06-dsPIC33CH Controller Architecture]] -- dsPIC33CH512MP506 dual-core architecture, HS-PWM, ADC resources

---

## Revision History

| Rev | Date       | Author        | Changes       |
| --- | ---------- | ------------- | ------------- |
| 0.1 | 2025-06-02 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to dsPIC33CH / DAB / Microchip ecosystem |
| 0.3 | 2026-02-23 | Manas Pradhan | Updated for 4-board architecture (AC-Entry merger), removed KiCad references (superseded by Rev 0.5 5-board restructure) |
| 0.4 | 2026-02-24 | Manas Pradhan | Added Components folder with board-wise component selection, quantities, cost analysis |
| 0.5 | 2026-02-24 | Manas Pradhan | Restructured to 5-board architecture (AC-Entry + PFC split), single heatsink, 3U rack enclosure (482 x 320 x 133.5 mm) |
