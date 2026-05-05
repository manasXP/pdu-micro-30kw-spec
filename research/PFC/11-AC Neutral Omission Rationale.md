---
tags: [pdu-micro, research, power-entry, ac-input]
created: 2026-02-24
---

# AC Neutral Omission Rationale

## Summary

The PDU-Micro uses a **3-phase 3-wire + PE** input (L1, L2, L3, PE) with **no neutral conductor**. This is consistent with commercial DC fast charging practice.

## Why No Neutral Is Needed

### 1. Balanced 3-Phase Load

The [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/PFC/01-3-Phase PFC Topology Selection|Vienna Rectifier PFC]] stage draws balanced currents across all three phases (PF ≥ 0.99). With balanced phase currents, the theoretical neutral current is zero — a neutral conductor would carry no meaningful current.

### 2. Vienna Rectifier Topology

The Vienna rectifier is inherently a 3-wire topology. The input star point is internally referenced by the midpoint of the split DC bus capacitors, not by an external neutral connection. No neutral is required for operation.

### 3. Commercial/Industrial Supply Practice

DC fast chargers connect to **3-phase 380–480 VAC** commercial feeds (IEC) or **3-phase 480 VAC delta** (US). These are commonly delivered as 3-wire + PE without neutral:

- IEC 60364 TN-S/TN-C-S systems provide neutral at the distribution board, but balanced 3-phase equipment typically does not require it
- US 480V delta services do not include a neutral at all

### 4. Auxiliary Power From 3-Phase AC (DIN-Rail PSU)

The Meanwell WDR-120-24 DIN-rail PSU takes **3-phase AC input directly** (180–550 VAC, no neutral required), producing a 24V DC bus that feeds all boards via per-board isolated DC-DC modules. This eliminates the last potential need for a neutral conductor inside the power module — the auxiliary supply does not require a line-to-neutral tap.

## Commercial Precedent

| Vendor | Module | Neutral Used? |
|--------|--------|---------------|
| Tesla Supercharger V3 | 3-phase PFC modules | No |
| ABB Terra HP | Power modules | No (3L3W) |
| Delta Electronics (DPM series) | 30/40 kW modules | No |
| Tritium RTM | 50 kW module | No |
| Shinry | 20/30 kW modules | No |

No surveyed commercial 30 kW+ DC fast charging power module uses a neutral conductor in the power path.

## When Neutral May Appear in an Installation

At the **cabinet level** (not within the PDU module), neutral may be present for:

- Auxiliary 230 VAC loads (screen, lighting, ventilation controller)
- Single-phase AC charging outlets in hybrid stations
- Metering equipment

These are external to the PDU module and do not affect its 3-wire input design.

## Design Impact

- **AC-Entry board** ([[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/01-AC-Entry Board|AC-ENTRY-02]]): 3-phase input terminals (L1, L2, L3) + PE; no neutral terminal or bus bar
- **EMI filter** ([[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/07-EMC-EMI Limits and Filter Design|Zone A]]): designed for 3-wire differential + common-mode filtering; no neutral path
- **MCB**: 3-pole D-curve 63 A; no neutral pole needed

## References

- IEC 61851-23 §6 — DC EV charging supply connection requirements
- Microchip AN3537 / [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/PFC/10-Microchip Vienna PFC Reference Design]] — 3-wire Vienna PFC reference
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/05-Commercial Reference Designs Survey]] — commercial module survey
