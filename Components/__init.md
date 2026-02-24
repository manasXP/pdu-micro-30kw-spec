---
tags: [pdu-micro, components, bom]
created: 2026-02-23
updated: 2026-02-24
---

# Components

Board-wise component selection, quantities, and cost analysis for the 30 kW PDU-Micro.

## 1. Board-Wise Component Lists

| Board | Designation | Notes |
|-------|-------------|-------|
| [[01-AC-Entry Board]] | AC-ENTRY-02 | Power entry, EMI filter, MCB |
| [[02-PFC Board]] | PFC-01 | Vienna PFC, DC bus, output contactor |
| [[03-DC-DC Board]] | DC-DC-01 | 3-phase interleaved DAB converter |
| [[04-Controller Board]] | CTRL-01 | dsPIC33CH, CAN-FD, ISO 15118 |
| *(Distributed Power Modules)* | WDR-120-24 + DC-DC modules | COTS — see board-specific docs and [[07-Total Component Cost]] |
| [[06-Thermal and Mechanical]] | — | Heatsink, fans, enclosure, connectors |

## 2. Cost Summary

| Board / Category | @100 (USD) | @500 (USD) |
|------------------|-----------|-----------|
| AC-Entry | $160.60 | $130.00 |
| PFC | $415.50 | $333.00 |
| DC-DC | $641.70 | $518.50 |
| Controller | $48.40 | $39.00 |
| Distributed Power Modules | $108.00 | $90.00 |
| Thermal & Mechanical | $373.50 | $305.00 |
| PCB + Assembly | $225.00 | $165.00 |
| **Per-Module Total** | **~$1,967** | **~$1,563** |

See [[07-Total Component Cost]] for full cost breakdown, volume pricing, and optimization opportunities.

## 3. Related Documentation

- [[07-BOM and Cost Analysis]] — Master BOM document
- [[01-Budget Estimate]] — Development programme budget
- [[03-Microchip SiC Device Selection]] — SiC device trade study
