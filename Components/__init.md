---
tags: [pdu-micro, components, bom]
created: 2026-02-23
updated: 2026-02-26
---

# Components

Board-wise component selection, quantities, and cost analysis for the 30 kW PDU-Micro.

## 1. Board-Wise Component Lists

| Board | Designation | Notes |
|-------|-------------|-------|
| [[01-AC-Entry Board]] | AC-ENTRY-04 | Power entry, EMI filter (MCB moved to cabinet backplane) |
| [[02-PFC Board]] | PFC-01 | Vienna PFC, DC bus, output contactor |
| [[03-DAB Board]] | DAB-01 | 3-phase interleaved DAB converter |
| [[04-Controller Board\|Custom PIM + Carrier]] | 2× custom PIM-equiv + carrier | Custom PIM replaces COTS MA330049 (routes PG5, $17.50 vs $60 each); carrier on PFC/DAB boards |
| *(Distributed Power Modules)* | WDR-120-24 + DC-DC modules | COTS — see board-specific docs and [[07-Total Component Cost]] |
| [[06-Thermal and Mechanical]] | — | Heatsink, fans, enclosure, connectors |

## 2. Cost Summary

| Board / Category | @100 (USD) | @500 (USD) |
|------------------|-----------|-----------|
| AC-Entry | $171.60 | $140.00 |
| PFC | $415.50 | $333.00 |
| DAB | $641.70 | $518.50 |
| Custom PIM + Carrier | $73.36 | $53.00 |
| Distributed Power Modules | $108.00 | $90.00 |
| Thermal & Mechanical | $220.00 | $180.00 |
| PCB + Assembly | $218.00 | $159.00 |
| **Per-Module Total** | **~$1,806** | **~$1,436** |

> [!note] Architecture A Impact
> Module cost reduced by ~$189 (MCB $29.50 + enclosure $90 + fans $60 + misc $9.50 removed; backplane connector $10 added, PCB savings $5). Cabinet backplane adds ~$201/module amortized. See [[13-Architecture A Trade Study]] for net cost analysis.

See [[07-Total Component Cost]] for full cost breakdown, volume pricing, and optimization opportunities.

## 3. Related Documentation

- [[07-BOM and Cost Analysis]] — Master BOM document
- [[01-Budget Estimate]] — Development programme budget
- [[03-Microchip SiC Device Selection]] — SiC device trade study
