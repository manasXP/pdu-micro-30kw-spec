---
tags: [PDU, PCB, layout, multi-board, SiC, dsPIC33CH, DAB, Microchip]
created: 2026-02-22
status: draft
---

# 07 – PCB Layout: Multi-Board Architecture for 30 kW PDU

> [!summary] Overview
> PCB layout documentation for the 30 kW PDU, organized as a **5-board architecture**. Each board is independently designed, fabricated, and testable, interconnected by power bus bars and signal harnesses. The 5th board — the [[__Workspaces/PDU-ST/docs/07-PCB-Layout/Power-Entry/__init|Power Entry board]] — consolidates all electromechanical wear items (NTC thermistors, bypass relays, output contactor) for serviceability and thermal isolation. Layout guidelines address SiC switching transients (20–35 kV/µs dV/dt, 5–15 A/ns dI/dt), safety isolation (IEC 62368-1), and EN 55032 Class B EMC compliance.

## 1. Board Architecture

| Board | Function | Layers | Size (mm) | Cu Weight |
|-------|----------|--------|-----------|-----------|
| **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/Power-Entry/__init|Power Entry]]** | AC input protection (NTC, bypass relay), DC output isolation (contactor), external connectors | 2 | 150 × 120 | 4 oz |
| **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/__init|AC-DC]]** | Vienna Rectifier PFC — EMI filter, 3-phase rectification, DC bus caps. Uses MSCSM120VR1M16CTPAG SiC module (simplified layout vs discrete) | 6 | 250 × 180 | 2 oz |
| **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/__init|DC-DC]]** | DAB DC-DC converter — primary bridges, transformers, secondary bridges, output caps | 6 | 250 × 180 | 2 oz |
| **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/Controller/__init|Controller]]** | dsPIC33CH512MP506, CAN bus, analog signal conditioning, OCPP/ISO 15118 | 4 | 120 × 100 | 1 oz |
| **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/Aux-PSU/__init|Aux-PSU]]** | Isolated supplies — gate drive (+18 V/−5 V × 15 outputs), logic (3.3 V/5 V), fan (12 V), standby | 4 | 100 × 80 | 1 oz |

See [[00-Board Partitioning]] for inter-board connector pinouts, harness design, and grounding strategy.

## 2. System Block Diagram

```
  AC Input     ┌──────────┐  P1b     ┌──────────┐  P2 (Bus Bar)  ┌──────────┐
  3φ 530 VAC ─→│  Power   │ ──60A──→ │  AC-DC   │ =====920V===→  │  DC-DC   │
  60 A    P1a  │  Entry   │  530VAC  │  Board   │     40 A       │  Board   │
               │  Board   │          └────┬─────┘                └────┬─────┘
  DC Output  ←─│          │←── P3a ─── 100A DC ──────────────────────┘
  150–1000 VDC │(contactor│  (pre-contactor)
  100 A   P3b  └────┬─────┘
                  S4 │ Signal Harness          S1 │          S2 │
               ┌─────┴─────────────────────────┬──┴──────┬───┴──┐
               │         Controller Board       │         │      │
               │         dsPIC33CH512MP506      │         │      │
               └────────────┬───────────────────┘         │      │
                            │ CAN / OCPP / ISO 15118      │      │
                       ┌────┴─────┐                       │      │
                       │  Aux PSU │ ── Gate Drive Power ──┘      │
                       │  Board   │ ── +18 V / −5 V ────────────┘
                       │          │ ── +24 V coil (to Power Entry via S4)
                       └──────────┘
```

## 3. Documents

### 3.1 System-Level

| Doc | Title | Key Focus |
|-----|-------|-----------|
| [[00-Board Partitioning]] | Board partitioning | 5-board rationale, connector/harness definitions, grounding strategy |

### 3.2 Power Entry Board (Contactor and Relay Board)

| Doc | Title | Key Focus |
|-----|-------|-----------|
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/Power-Entry/__init|Power Entry Overview]] | Board overview | 150×120 mm, 2-layer, 4 oz Cu, NTC/relay/contactor zones, creepage analysis |

### 3.3 AC-DC Board (Vienna Rectifier PFC)

| Doc | Title | Key Focus |
|-----|-------|-----------|
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/__init|AC-DC Overview]] | Board overview | 250×180 mm, 6-layer, BOM cross-references |
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/01-Stack-Up and Layer Assignment|AC-DC Stack-Up]] | Stack-up and layer assignment | 6-layer, 2 oz Cu, zone map (EMI → rectifier → DC bus) |
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/02-Power Loop Analysis|AC-DC Power Loops]] | Power loop analysis | Vienna PFC loop ≤10 nH, DC bus charge loop |
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/03-Gate Driver Layout|AC-DC Gate Drivers]] | Gate driver layout | STGAP2SiC × 6, Kelvin source, bootstrap |
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/04-Thermal Layout|AC-DC Thermal]] | Thermal layout | TO-247 heatsink, thermal vias, IPC-2152 traces |
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/05-EMI-Aware Layout|AC-DC EMI]] | EMI-aware layout | CM choke placement, switching node area, filter grounding |
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/06-Creepage and Clearance|AC-DC Creepage]] | Creepage and clearance | AC input 530 VAC, DC bus 920 VDC, safety distances |

### 3.4 DC-DC Board (DAB Converter)

| Doc | Title | Key Focus |
|-----|-------|-----------|
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/__init|DC-DC Overview]] | Board overview | 250×180 mm, 6-layer, series inductance strategy |
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/01-Stack-Up and Layer Assignment|DC-DC Stack-Up]] | Stack-up and layer assignment | High-current primary and secondary, transformer cutout |
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/02-Power Loop Analysis|DC-DC Power Loops]] | Power loop analysis | Primary loop ≤8 nH (critical!), secondary ≤12 nH — secondary has active switches, loop inductance equally critical |
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/03-Gate Driver Layout|DC-DC Gate Drivers]] | Gate driver layout | Primary H-bridge + secondary active bridge drivers |
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/04-Thermal Layout|DC-DC Thermal]] | Thermal layout | Transformer thermal interface, active bridge heatsinking |
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/05-EMI-Aware Layout|DC-DC EMI]] | EMI-aware layout | Series inductance shielding, output cable EMI |
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/06-Creepage and Clearance|DC-DC Creepage]] | Creepage and clearance | Primary-secondary 4 kV isolation, output 1000 VDC |

### 3.5 Controller Board

| Doc | Title | Key Focus |
|-----|-------|-----------|
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/Controller/__init|Controller Overview]] | Board overview | 120×100 mm, 4-layer, MCU pinout |
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/Controller/01-Stack-Up and Layer Assignment|Controller Stack-Up]] | Stack-up and layer assignment | 4-layer digital-grade, solid GND plane |
| [[02-Signal Integrity|Signal Integrity]] | Signal integrity | ADC routing, HS-PWM signals, analog guard rings |
| [[03-Communication Interfaces|Communication]] | Communication interfaces | CAN bus, OCPP/ISO 15118 PHY, connectors |
| [[04-Power Distribution|Power Distribution]] | Power distribution | 3.3 V / 5 V rails, decoupling, LDO placement |
| [[05-EMC and Grounding|EMC and Grounding]] | EMC and grounding | Digital/analog ground, connector filtering, ESD |

### 3.6 Auxiliary PSU Board

| Doc | Title | Key Focus |
|-----|-------|-----------|
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/Aux-PSU/__init|Aux-PSU Overview]] | Board overview | 100×80 mm, output rails, isolation domains, 15 gate drive outputs |
| [[__Workspaces/PDU-ST/docs/07-PCB-Layout/Aux-PSU/01-Stack-Up and Layer Assignment|Aux-PSU Stack-Up]] | Stack-up and layer assignment | 4-layer, isolation barrier definition |
| [[02-Isolated Converter Layout|Converter Layout]] | Isolated converter layout | Flyback magnetics, primary-secondary gap |
| [[03-Thermal Layout|Aux-PSU Thermal]] | Thermal layout | 5–10 W dissipation, natural convection |
| [[04-Output Filtering and Regulation|Output Filtering]] | Output filtering and regulation | Post-regulator, ripple, load transient |
| [[05-Safety and Isolation|Safety and Isolation]] | Safety and isolation | Reinforced insulation, IEC 62368-1 creepage |

## 4. Design Targets Summary

| Parameter | Target | Board | Rationale |
|-----------|--------|-------|-----------|
| Vienna PFC loop L_loop | ≤10 nH | AC-DC | Overshoot <170 V at 10 A/ns on 650 V devices |
| DAB primary loop L_loop (PCB) | ≤8 nH | DC-DC | Package L (~24 nH) dominates; total ≤34 nH for 1200 V margin |
| DAB secondary loop L_loop | ≤12 nH | DC-DC | Secondary has active switches — wide pours for 33 A/phase, low loop L critical for ZVS transitions |
| Gate loop inductance | <5 nH | AC-DC, DC-DC | dV/dt immunity and Miller clamp effectiveness |
| Switching node area (PFC) | ≤1 cm² | AC-DC | CM noise ∝ dV/dt × area |
| Switching node area (DAB) | ≤1.5 cm² | DC-DC | CM noise ∝ dV/dt × area |
| EMI filter ↔ power stage gap | ≥20 mm | AC-DC | Per [[05-EMI Filter Design]] risk table |
| DC bus bus bar inductance | <5 nH | AC-DC ↔ DC-DC | Avoid additional overshoot at DAB input |
| Creepage (AC input → PE) | 10 mm | AC-DC, Power Entry | IEC 62368-1, PD2, IIIb, reinforced |
| Creepage (DC bus → PE) | 14 mm | AC-DC, DC-DC | IEC 62368-1, 920 VDC, reinforced |
| Creepage (DC output → PE) | 15 mm | DC-DC, Power Entry | IEC 62368-1, 1000 VDC, reinforced |
| Creepage (AC zone → DC zone) | ≥20 mm | Power Entry | Reinforced insulation, PCB slot between voltage domains |
| Primary-secondary isolation | 4 kV hipot | DC-DC, Aux-PSU | Reinforced insulation per IEC 62368-1 |
| Signal harness length | ≤200 mm | All | Minimize EMI pickup and propagation delay |

> [!note] DAB ZVS Advantage
> The DAB topology achieves zero-voltage switching (ZVS) across most of the operating range through phase-shift control. Unlike a half-bridge LLC, no RC snubber is mandatory at the primary switches. However, the secondary bridge now contains active switches (not diodes), so secondary loop inductance is equally critical — see [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/02-Power Loop Analysis|DC-DC Power Loop Analysis]] for full analysis.

## 5. Cross-References to Upstream Docs

| Source | Relevance |
|--------|-----------|
| [[01-Topology Selection]] | Component BOM, switching parameters, dV/dt values |
| [[02-Magnetics Design]] | Transformer specs, series inductance geometry |
| [[04-Thermal Budget]] | Loss allocation per board, heatsink Rth, enclosure zoning |
| [[05-EMI Filter Design]] | CM/DM noise sources, Cdh values, 20 mm separation rule |
| [[06-Firmware Architecture]] | HS-PWM dead-time settings, PWM frequencies, control signal mapping |
| [[08-Power-On Sequence and Inrush Management]] | NTC, relay, contactor specs; startup sequence timing |
| [[10-Mechanical Integration]] | Enclosure, 5-board mounting, bus bar routing, airflow path |
| [[SiC Device Thermal Parameters]] | Package types, Rth, HiP247-4 pinout, gate driver thermal |

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to dsPIC33CH512MP506 / DAB topology: updated board descriptions, signal harnesses, design targets; removed LLC/STM32/HRTIM references |
