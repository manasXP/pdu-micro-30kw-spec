---
tags: [pdu-micro, components, bom]
created: 2026-02-23
---

# Components

Board-wise component selection, quantities, and cost analysis for the 30 kW PDU-Micro.

## 1. Board-Wise Component Lists

| Board | Designation | Notes |
|-------|-------------|-------|
| [[01-AC-Entry Board]] | AC-ENTRY-01 | EMI filter, Vienna PFC, DC bus, output contactor |
| [[02-DC-DC Board]] | DC-DC-01 | 3-phase interleaved DAB converter |
| [[03-Controller Board]] | CTRL-01 | dsPIC33CH, CAN-FD, ISO 15118 |
| [[04-Aux PSU Board]] | AUX-PSU-01 | Multi-output isolated supplies |
| [[05-Thermal and Mechanical]] | — | Heatsinks, fans, enclosure, connectors |

## 2. Cost Summary

| Board / Category | @100 (USD) | @500 (USD) |
|------------------|-----------|-----------|
| AC-Entry | $533.60 | $428.00 |
| DC-DC | $641.70 | $518.50 |
| Controller | $47.30 | $38.00 |
| Aux PSU | $21.00 | $17.00 |
| Thermal & Mechanical | $403.00 | $327.00 |
| PCB + Assembly | $214.00 | $155.50 |
| **Per-Module Total** | **~$1,789** | **~$1,420** |

See [[06-Total Component Cost]] for full cost breakdown, volume pricing, and optimization opportunities.

## 3. Related Documentation

- [[07-BOM and Cost Analysis]] — Master BOM document
- [[01-Budget Estimate]] — Development programme budget
- [[03-Microchip SiC Device Selection]] — SiC device trade study
