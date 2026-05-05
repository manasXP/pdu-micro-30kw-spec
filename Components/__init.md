---
tags: [pdu-micro, components, bom]
created: 2026-02-23
updated: 2026-04-21
---

# Components

Board-wise component selection, quantities, and cost analysis for the 30 kW PDU-Micro.

## 1. Board-Wise Component Lists

| Board | Designation | Notes |
|-------|-------------|-------|
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/01-AC-Entry Board]] | AC-ENTRY-04 | Power entry, EMI filter (MCB moved to cabinet backplane) |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/PFC/02-PFC Board]] | PFC-02 | Vienna PFC (discrete SiC per MSCSICPFC/REF5 DS50002952B), DC bus, output contactor, on-board dsPIC33AK |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/DAB/03-DAB Board\|DC-DC Board]] | DCDC-02 | 3-leg interleaved DAB (Microchip 11 kW DAB DS70005603A × 3, 120° interleave): 24× MSC025SMA120B4 + 3× Payton 63166 main TX + 3× Payton 63296 shim + 3× on-board per-leg dsPIC33CK256MP506 slaves on secondary side (supervisor lives on the separate Controller board) |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/04-Controller Board\|Controller Board]] | Controller (~100×80 mm, 4L piggyback) | 1× DC-DC supervisor dsPIC33CK256MP506 + intra-module CAN-FD hub + 120° SYNC distribution to DCDC-02 leg slaves. PFC dsPIC33AK lives on PFC-02 (not on this board) per MSCSICPFC/REF5; per-leg DC-DC slaves live on DCDC-02. |
| *(Distributed Power Modules)* | WDR-120-24 + DC-DC modules | COTS — see board-specific docs and [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/07-Total Component Cost]] |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/06-Thermal and Mechanical]] | — | Heatsink, fans, enclosure, connectors |

## 2. Cost Summary

| Board / Category | @100 (USD) | @500 (USD) |
|------------------|-----------|-----------|
| AC-Entry | $171.60 | $140.00 |
| PFC | **pending refresh** (was $425.10 w/ SiC module — discrete SiC per DS50002952B TBD) | **pending refresh** (was $340.60) |
| DC-DC (3-leg DAB, DCDC-02) | ~$950 (target) | ~$760 (target) |
| Controllers (1× dsPIC33AK + 4× dsPIC33CK256MP506) | **pending refresh** (was $73.36 w/ dsPIC33CH PIM) | **pending refresh** (was $53.00) |
| Distributed Power Modules | $108.00 | $90.00 |
| Thermal & Mechanical | $200.00 | $165.00 |
| PCB + Assembly | $200.00 | $150.00 |
| **Per-Module Total (Rev 1.1 target)** | **~$1,950** | **~$1,550** |

> [!note] Architecture Update (Rev 1.0/1.1, 2026-04-22)
> DC-DC stage re-migrated from Polymorphic Asymmetric Dual Full-Bridge (DS00005741A, single-leg, 4× MSC025SMA120B4 + 4× SiC Schottky) **back to 3-leg interleaved DAB** per Microchip 11 kW DAB reference (DS70005603A) × 3 legs bus-paralleled with 120° interleave. DC-DC line jumps from ~$363 → ~$950 driven by 24× MSC025SMA120B4 (8/leg × 3 legs, active primary + active secondary), 3× Payton 63166 main TX + 3× 63296 shim, and 1× supervisor + 3× per-leg dsPIC33CK256MP506 MCUs. Justification: 800 V-class EV coverage (output ceiling 650 V → 900 V), V2G-ready hardware (active rectification), and degraded-mode (N-1 leg) operation. Rev 1.1 retires the DS70005603A per-leg PIC16F1764 primary-aux and TLP2770E V_BUS opto chain — V_BUS is now distributed via PFC intra-module CAN-FD (5-node bus: PFC + supervisor + 3 leg slaves), saving ~$16.50/module.

> [!note] Architecture Update (Rev 0.9, 2026-04-21)
> PFC stage re-aligned to Microchip **MSCSICPFC/REF5 (DS50002952B)**: MSCSM120VR1M16CTPAG triple Vienna module replaced by discrete 700 V mSiC MOSFETs + 1200 V mSiC Schottky diodes, and PFC controller migrated from dsPIC33CH512MP506 (custom PIM-equivalent) to dsPIC33AK DSC placed directly on PFC-02. Net cost impact is TBD: the module line item ($250) disappears, replaced by discrete packages with their own gate drivers and thermal interfaces; the PIM PCB fab and card-edge socket ($13) also disappear. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/PFC/02-PFC Board]] and [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/04-Controller Board]] for the pending line-item refresh.

See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/07-Total Component Cost]] for full cost breakdown, volume pricing, and optimization opportunities.

## 3. Related Documentation

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/07-BOM and Cost Analysis]] — Master BOM document
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-PM/01-Budget Estimate]] — Development programme budget
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/03-Microchip SiC Device Selection]] — SiC device trade study
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] — DC-DC topology trade study
