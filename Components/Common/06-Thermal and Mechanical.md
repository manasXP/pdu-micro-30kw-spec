---
tags: [pdu-micro, components, thermal, mechanical, enclosure, DAB, 3-leg-interleave]
created: 2026-02-23
updated: 2026-04-22
---

# Thermal and Mechanical Components

Components not specific to a single PCB — heatsink, fans, enclosure, connectors, and assembly hardware.

> [!note] Rev 1.0 Thermal/Mechanical Update (2026-04-22)
> Rev 1.0 migrates DC-DC from Polymorphic (4 MOSFETs + 4 diodes, ~738 W module) back to **3-leg interleaved DAB** (24 MOSFETs + 3 transformers + 3 shim inductors, ~750 W module). Heatsink **uprated from ~400×280 mm to ~500×320 mm** (larger surface area to accommodate 3 leg pockets side-by-side). Module weight **rises from ~10 kg to ~12–14 kg** (3 Payton magnetics pairs replace 1 TX, larger heatsink, larger PCB). Fan tray sizing unchanged — shared load stays ≤ 800 W.

---

## 1. Heatsinks

| # | Component | Specification | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|--------------|-----|-----------|----------|-------|
| 1 | Single heatsink | Al 6063-T5 extrusion, **~500×320×48 mm**, ~80 fins, 40 mm fin height | 1 | $110.00 | $110.00 | Rth_sa ≈ 0.027 °C/W; ~750 W total dissipation; 3 per-leg thermal pockets (~150×300 mm each) |

> [!note] Rev 1.0 heatsink uprated
> Larger surface area needed to (a) accommodate the 3-leg DCDC-02 layout side-by-side and (b) maintain T_hs ≤ 75 °C with 24 SiC FETs + 3 TXs + 3 shims + 18 PFC discrete SiC on a single plate. Custom extrusion NRE considered (~$2,500) — unchanged recommendation to amortize at volume.

---

## 2. Thermal Interface Materials

| # | Component | Specification | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|--------------|-----|-----------|----------|-------|
| 2 | Thermal pads | Bergquist GP3000S, 0.25 mm, pre-cut | ~15 pcs | $0.80 | $12.00 | Under power devices (4 MOSFETs + 4 diodes + PFC module + drivers) — reduced from ~35 pcs |
| 3 | Thermal grease | Heatsink-to-chassis (amortized) | 1 tube | $2.00 | $2.00 | |

---

## 3. Sensors (Fans Moved to Cabinet)

| # | Component | Specification | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|--------------|-----|-----------|----------|-------|
| ~~4~~ | ~~Front exhaust fan~~ | ~~80×80×25mm, 12V PWM~~ | ~~3~~ | ~~$30.00~~ | ~~$90.00~~ | **Eliminated** (Architecture A — cabinet fan tray provides cooling) |
| 5 | NTC temperature sensor | 10 kΩ NTC + signal conditioning | 2 | $2.00 | $4.00 | Heatsink + ambient |

---

## 4. Enclosure and Connectors

| # | Component | Specification | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|--------------|-----|-----------|----------|-------|
| ~~6~~ | ~~Sheet metal enclosure~~ | ~~3U rack~~ | ~~1~~ | ~~$90.00~~ | ~~$90.00~~ | **Eliminated** (Architecture A — cabinet provides enclosure) |
| 7 | AC input connector (backplane) | 3P+PE blind-mate, 60 A (P1a, backplane mating) | 1 | $10.00 | $10.00 | Replaces M6 studs |
| 8 | DC output connector | 2-pole, 100 A panel mount (M8 stud or Anderson SB175) | 1 | $10.00 | $10.00 | |
| 9 | CAN connector | DB9 or M12 | 1 | $3.00 | $3.00 | Inter-module stacking |
| 10 | Signal connector | Auxiliary I/O, 10-pin | 1 | $2.00 | $2.00 | |
| 11 | Bus bars | Copper, tin-plated (P2 laminated pair, P3a/P3b) | 1 set | $18.00 | $18.00 | DC bus + output (reduced — fewer board-to-board connections) |
| 12 | Hardware kit | Screws, standoffs, DIN clips, labels | 1 set | $8.00 | $8.00 | Lighter assembly |
| 13 | S4 signal harness | 6-pin Micro-Fit 3.0, ~50mm | 1 | $2.50 | $2.50 | Controller → AC-Entry (piggyback) |
| 13a | P6 harness (AC-Entry) | 2-pin Micro-Fit 3.0, ~200mm | 1 | $1.50 | $1.50 | WDR-120-24 → AC-Entry (relay coil 24V) |
| ~~14~~ | ~~DIN rail segment~~ | ~~35mm, 100mm~~ | ~~1~~ | ~~$1.50~~ | ~~$1.50~~ | **Eliminated** (MCB moved to cabinet backplane) |
| 15 | P1b bus bar | Cu, tin-plated, ~80–120mm, 3-phase | 1 | $5.00 | $5.00 | AC-Entry to PFC |
| 16 | S5 signal harness | 4-pin Micro-Fit 3.0, ~150mm | 1 | $3.00 | $3.00 | Controller to PFC |

---

## 5. Component Count Summary

| Category | Unique Parts | Total Qty | Cost @100 |
|----------|-------------|-----------|-----------|
| Heatsink | 1 | 1 | $80.00 |
| Thermal interface | 2 | ~16 | $14.00 |
| Sensors | 1 | 2 | $4.00 |
| Connectors (no enclosure) | 4 | 4 | $25.00 |
| Bus bars + hardware | 3 | 3 | $31.00 |
| Harnesses | 3 | 3 | $7.00 |
| Slide rails (module-level) | 1 | 1 pair | $15.00 |
| Module frame (open-frame) | 1 | 1 | $14.00 |
| Contingency / rounding | — | — | $10.00 |
| **Total** | **~16** | **~31** | **$200.00** |

| Volume | Cost |
|--------|------|
| @100 | $200.00 |
| @500 | $165.00 |

> [!note] Architecture A Impact
> Enclosure ($90) and fans ($90) eliminated — cabinet provides both. DIN rail ($1.50) removed (MCB at cabinet). AC connector changed to backplane type (−$2). Added slide rails ($15) and module frame ($14) for cabinet slot interface. Net savings vs former design: ~$174.

> [!note] Weight Reduction
> Rev 1.0 module weight rises to ~12–14 kg. Primary contributors: 3× Payton 63166 + 3× Payton 63296 replace single integrated TX (+~2.5 kg), larger 500×320 mm heatsink (+~1 kg), larger DCDC-02 PCB. Thermal pads increase from ~15 to ~25 (24 SiC FETs).

---

## 6. Related Notes

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] — Thermal analysis and derating curves
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/PFC/02-PFC Board]] — PFC heatsink mounting
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/DAB/03-DAB Board|DC-DC Board]] — DC-DC heatsink mounting
