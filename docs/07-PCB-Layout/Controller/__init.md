---
tags: [pdu, pcb-layout, controller, dspic, archived]
created: 2026-02-22
status: archived
aliases: [Controller Board, Control PCB]
---

# Controller Board — ARCHIVED (Replaced by Dual-PIM Architecture)

> [!warning] Board Eliminated
> The custom Controller board (CTRL-01, 120×100mm, 4-layer) has been **eliminated** as of Rev 0.6 (2026-02-26). It is replaced by **two off-the-shelf Microchip MA330049 Digital Power PIMs**, each containing a complete dsPIC33CH512MP506. One PIM plugs into the PFC board, the other into the DAB board.
>
> See [[MA330049-PIM-Evaluation]] for the PIM evaluation and [[00-Board Partitioning]] for the updated board architecture.

## Replacement Architecture

| Former CTRL-01 Function | New Location |
|--------------------------|-------------|
| dsPIC33CH512MP506 (PFC control) | PFC PIM (MA330049 #1) on PFC board |
| dsPIC33CH512MP506 (DAB control) | DAB PIM (MA330049 #2) on DAB board |
| CAN-FD transceiver (MCP2562FD) | 1× on PFC board, 1× on DAB board |
| Fan buck converter (K7812MT, 24V→12V) | PFC board |
| Aux voltage dividers (AN9–AN12) | PFC board |
| B2405S-2WR3 (24V→5V isolated) | Not needed — PIM has on-board 3.3V regulator; R-78E5.0-0.5 (24V→5V) for CAN transceiver on each board |
| W5500 Ethernet (OCPP) | **Eliminated** — OCPP handled by external SECC via CAN |
| QCA7000 PLC (ISO 15118) | **Eliminated** — ISO 15118 handled by external SECC via CAN |
| Contactor drive (S5 harness) | On PFC board directly (PFC PIM GPIO → on-board MOSFET driver) |
| Relay drives (S4 harness) | PFC PIM GPIO → PFC board → S4' harness to AC-Entry |

## Archived Sub-Documents

The following sub-documents are **no longer applicable** to the COTS PIM architecture. They are retained for reference only:

| # | Document | Status |
|---|----------|--------|
| 1 | [[01-Stack-Up and Layer Assignment]] | Archived — PIM has fixed PCB |
| 2 | [[02-Signal Integrity]] | Archived — signals now local to power boards |
| 3 | [[03-Communication Interfaces]] | Archived — CAN transceivers moved to power boards |
| 4 | [[04-Power Distribution]] | Archived — power now from on-board regulators on each power board |
| 5 | [[05-EMC and Grounding]] | Archived — PIM grounding through card-edge socket to host board |

## Related Documents

- [[MA330049-PIM-Evaluation]] — PIM evaluation, pinout analysis, go/no-go criteria
- [[00-Board Partitioning]] — Updated board architecture with dual PIMs
- [[07-PCB-Layout/PFC/__init|PFC Board (PFC-02)]] — PFC PIM socket, relocated peripherals
- [[07-PCB-Layout/DAB/__init|DAB Board (DAB-02)]] — DAB PIM socket
- [[06-Firmware Architecture]] — Firmware split into PFC + DAB independent projects

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to dsPIC33CH512MP506 |
| 0.3 | 2026-02-24 | Manas Pradhan | Updated for 5-board / 3U rack restructure |
| 0.4 | 2026-02-24 | Manas Pradhan | Added aux voltage sensing |
| 0.5 | 2026-02-24 | Manas Pradhan | Aux PSU eliminated, power from 24V bus |
| 0.6 | 2026-02-26 | Manas Pradhan | **Board archived:** CTRL-01 eliminated, replaced by dual MA330049 PIMs on PFC and DAB boards |
