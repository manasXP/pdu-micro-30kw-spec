---
tags: [pdu, pcb-layout, controller, dspic, overview]
created: 2026-02-22
status: draft
aliases: [Controller Board, Control PCB]
---

# Controller Board — Overview

This document describes the **Controller Board** for the 30 kW EV Charger PDU. The board hosts the central MCU and all supervisory, sensing, and communication electronics. It is physically separated from the power stages and connects to the [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry]] and [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/__init|DC-DC (DAB)]] boards via signal harness cables.

> [!note] Controller Mounting
> The Controller board mounts on the back face of the vertical AC-Entry board via 4x M3 nylon standoffs (12mm height). This places the Controller in the cool intake plenum between the AC-Entry board and the rear panel, at near-ambient temperature. The S4 harness (relay drives) connects directly to the AC-Entry board (~50mm). The S1 (PFC PWM) and S5 (contactor drive) harnesses route to the PFC board on the heatsink (~100-150mm, both at rear half of enclosure). The S2 (DAB PWM) harness is the longest at ~200-250mm, routing from the Controller at the rear to the DC-DC board on the front half of the heatsink.

## 1. Board Summary

| Parameter | Value |
|---|---|
| **Board dimensions** | 120 mm x 100 mm |
| **Layer count** | 4 |
| **Stack-up** | Signal / GND / 3.3 V Power / Signal |
| **Copper weight** | 1 oz (35 µm) all layers |
| **MCU** | dsPIC33CH512MP506 — 64-pin TQFP, 200 MHz (100 MIPS per core) dual-core |
| **Primary supply** | 24 V DC bus (WDR-120-24 DIN-rail PSU) via P6 connector |
| **On-board power tree** | B2405S-2WR3 (24V→5V isolated DC-DC), TPS7A2033 (5V→3.3V LDO), K7812MT-500R3 (24V→12V buck, fans only) |
| **Mounting** | 4x M3 mounting holes, 5 mm inset from corners |

## 2. Functional Block Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    CONTROLLER BOARD                     │
│                                                         │
│  ┌──────────┐   HS-PWM (12ch)       ┌───────────────┐   │
│  │          │──────────────────────▶│  P1/P2 PWM    │   │
│  │          │                       │  Connectors   │───┼──▶ Power Boards
│  │          │   ADC (6ch analog)    │               │   │
│  │ dsPIC33  │◀──────────────────────│  P3 Analog    │   │
│  │ CH512MP  │                       │  Connector    │───┼──◀ Sense Signals
│  │          │                       └───────────────┘   │
│  │          │   CAN 2.0B            ┌───────────────┐   │
│  │          │◀─────────────────────▶│  MCP2562FD    │───┼──▶ CAN Bus
│  │          │                       └───────────────┘   │
│  │          │   UART / Ethernet     ┌───────────────┐   │
│  │          │◀─────────────────────▶│  OCPP I/F     │───┼──▶ Cloud
│  │          │                       └───────────────┘   │
│  │          │   SPI                 ┌───────────────┐   │
│  │          │◀─────────────────────▶│  QCA7000      │───┼──▶ ISO 15118 PLC
│  │          │                       │  PLC Modem    │   │
│  └──────────┘                       └───────────────┘   │
│                                                         │
│  ┌──────────────────────────────────────────────────┐   │
│  │  P6: 24V DC Input (WDR-120-24 DIN-rail PSU)       │   │
│  │  On-board: B2405S→5V, TPS7A2033→3.3V, K7812MT→12V (fans) │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

## 3. Key Interfaces

### 3.1 HS-PWM Generation

The dsPIC33CH512MP506 HS-PWM peripheral generates all gate-drive PWM signals:

| Channel group | Destination | Signals | Switching freq |
|---|---|---|---|
| HS-PWM A/B/C | Vienna PFC (3-phase) | 6 complementary outputs | up to 100 kHz |
| HS-PWM D/E/F | DAB DC-DC (3-phase) | 6 complementary outputs | up to 200 kHz |

- Resolution: 184 ps (5.44 GHz equivalent counter clock)
- Dead-time insertion handled in hardware
- Outputs routed to P1 (PFC) and P2 (DAB) harness connectors

### 3.2 Analog Sensing

| Signal | Range | Conditioning | ADC channel |
|---|---|---|---|
| PFC phase A current | 0–3.3 V | Op-amp + RC filter | ADC1_IN1 |
| PFC phase B current | 0–3.3 V | Op-amp + RC filter | ADC1_IN2 |
| PFC phase C current | 0–3.3 V | Op-amp + RC filter | ADC1_IN3 |
| DC bus voltage | 0–3.3 V | Resistor divider + buffer | ADC2_IN1 |
| Output voltage | 0–3.3 V | Resistor divider + buffer | ADC2_IN2 |
| Output current | 0–3.3 V | Op-amp + RC filter | ADC2_IN3 |
| V_aux_12V (+12V fan) | 0–3.3 V | 68k/22k divider + 1k/10nF AA | AN9 (master) |
| V_aux_3V3 (+3.3V logic) | 0–3.3 V | 10k/100k divider + 1k/10nF AA | AN10 (master) |
| V_aux_5V (+5V CAN) | 0–3.3 V | 27k/22k divider + 1k/10nF AA | AN11 (master) |

- ADC: 12-bit, 5 MSPS internal ADCs
- Front-end: OPA2376 dual op-amp for signal conditioning
- Anti-aliasing: 2nd-order RC low-pass at each ADC input

### 3.3 Communication

| Interface | IC / Method | Protocol | Connector |
|---|---|---|---|
| CAN bus | MCP2562FD transceiver | CAN 2.0B, 1 Mbps | P4 (DB9 or Molex) |
| OCPP 1.6 | UART or Ethernet PHY | JSON over WebSocket | P7 (RJ45 or header) |
| ISO 15118 | QCA7000 PLC modem | SPI to MCU | P8 (BNC / coax coupler) |

## 4. Board Zoning

The 120 x 100 mm board area is divided into functional zones:

```
        North edge (communication connectors P4, P7, P8)
 ┌──────────────────────────────────────────────────┐
 │  CAN xcvr  │   OCPP / Ethernet   │  PLC modem    │
 │────────────┼─────────────────────┼───────────────│
 │            │                     │               │
 │  Analog    │   dsPIC33CH512MP506 │  Digital      │
 │  front-end │      (center)       │  support      │
 │  (west)    │                     │  (east)       │
 │            │                     │               │
 │────────────┼─────────────────────┼───────────────│
 │  P3 Analog │  P1 PFC PWM  P2 DAB PWM │ P6 24V In │
 └──────────────────────────────────────────────────┘
        South edge (power stage harness connectors)
```

> [!tip] Placement rationale
> Communication connectors are grouped on the **north** edge to keep harness cables away from the power-stage connectors on the **south** edge. Analog circuits sit on the **west** side, nearest to the analog input connector P3, to minimize trace lengths for sensitive signals.

## 5. Topic Documents

| # | Document | Content |
|---|---|---|
| 1 | [[__Workspaces/PDU-ST/docs/07-PCB-Layout/Controller/01-Stack-Up and Layer Assignment]] | 4-layer stack-up, impedance targets, via strategy |
| 2 | [[02-Signal Integrity]] | ADC routing, HS-PWM matched pairs, guard traces |
| 3 | [[03-Communication Interfaces]] | CAN, OCPP, ISO 15118 layout details |
| 4 | [[04-Power Distribution]] | Decoupling, LDO, power plane partitioning, aux rail voltage sense (§3.4) |
| 5 | [[05-EMC and Grounding]] | Grounding strategy, ESD, connector filtering |

## 6. Cross-References

- [[06-ADC Pipeline and DMA Configuration]] — ADC channel assignments (§3.2), aux rail thresholds (§3.3)
- [[06-Firmware Architecture]] — software that runs on this board
- [[00-Board Partitioning]] — how this board fits in the overall PDU assembly
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry Board]] — PFC power stage driven by this controller
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/__init|DC-DC Board]] — LLC power stage driven by this controller
- WDR-120-24 DIN-rail PSU — provides 24 V DC bus to this board via P6 connector

## 7. Design Status

| Milestone | Status |
|---|---|
| Schematic capture | Not started |
| Component placement | Not started |
| Routing | Not started |
| DRC / ERC | Not started |
| Gerber release | Not started |

> [!warning] Clearance requirement
> The controller board is physically separated from all power-stage PCBs by the vertical AC-Entry board, which acts as a barrier between the cool intake plenum (Controller side) and the heatsink compartment (PFC/DC-DC side). Harness cables between boards should be shielded twisted-pair where carrying analog sense signals.

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to dsPIC33CH512MP506: updated MCU references, debug interface, peripheral names |
| 0.3 | 2026-02-24 | Manas Pradhan | Updated for 5-board / 3U rack restructure: piggyback mounting on AC-Entry back face, DAB PWM references (was LLC), clearance via AC-Entry board barrier |
| 0.4 | 2026-02-24 | Manas Pradhan | Added V_aux_12V/3V3/5V rows to analog sensing table (§3.2), ADC Pipeline cross-reference (§5/§6) |
| 0.5 | 2026-02-24 | Manas Pradhan | Aux PSU eliminated: power now from 24V DC bus via P6 connector with on-board DC-DC/LDO/buck modules. Removed P5, PGOOD references. |
