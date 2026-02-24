---
tags: [pdu-micro, components, thermal, mechanical, enclosure]
created: 2026-02-23
---

# Thermal and Mechanical Components

Components not specific to a single PCB — heatsinks, fans, enclosure, connectors, and assembly hardware.

---

## 1. Heatsinks

| # | Component | Specification | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|--------------|-----|-----------|----------|-------|
| 1 | PFC heatsink | Al 6063-T5 extrusion, 150 × 280 × 40 mm, ~20 fins | 1 | $50.00 | $50.00 | Rth_sa = 0.12 °C/W |
| 2 | DAB heatsink | Al 6063-T5 extrusion, 280 × 280 × 40 mm, ~50 fins | 1 | $75.00 | $75.00 | Rth_sa = 0.05 °C/W |

> [!tip] Cost Optimization
> Custom extrusion tooling NRE ~$2,500 saves **$15/unit @100**.

---

## 2. Thermal Interface Materials

| # | Component | Specification | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|--------------|-----|-----------|----------|-------|
| 3 | Thermal pads | Bergquist GP3000S, 0.25 mm, pre-cut | ~35 pcs | $0.80 | $28.00 | Under all power devices |
| 4 | Thermal grease | Heatsink-to-chassis (amortized) | 1 tube | $2.00 | $2.00 | |

---

## 3. Fans, Baffle, and Sensors

| # | Component | Specification | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|--------------|-----|-----------|----------|-------|
| 5 | Sidewall axial fan | 80 × 80 × 25 mm, 12 V PWM, ball bearing, ~60 CFM | 4 | $30.00 | $120.00 | Cross-flow push (2 left) + pull (2 right) |
| 6 | Fin-channel axial fan | 60 × 60 × 25 mm, 12 V PWM, ball bearing, ~22 CFM | 2 | $12.00 | $24.00 | Longitudinal through heatsink fins |
| 7 | Air baffle | Al 6061-T6, 1 mm, ~280 × 94 mm + silicone gasket strip | 1 | $5.00 | $5.00 | Thermal isolation between PFC/DAB zones |
| 8 | NTC temperature sensor | 10 kΩ NTC + signal conditioning | 4 | $2.00 | $8.00 | PFC, DAB, magnetics, ambient |

> [!tip] Cost Optimization
> Chinese OEM fans save **$25–40** total across 6 units.

---

## 4. Enclosure and Connectors

| # | Component | Specification | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|--------------|-----|-----------|----------|-------|
| 9 | Sheet metal enclosure | 1.5 mm steel, 455 × 300 × 94 mm, powder coat, sidewall fan cutouts | 1 | $65.00 | $65.00 | IP20 minimum |
| 10 | AC input connector | 3P+N+PE, 60 A panel mount (P1a, M6 stud) | 1 | $12.00 | $12.00 | |
| 11 | DC output connector | 2-pole, 100 A panel mount (M8 stud or Anderson SB175) | 1 | $10.00 | $10.00 | |
| 12 | CAN connector | DB9 or M12 | 1 | $3.00 | $3.00 | Inter-module stacking |
| 13 | Signal connector | Auxiliary I/O, 10-pin | 1 | $2.00 | $2.00 | |
| 14 | Bus bars | Copper, tin-plated (P2 laminated pair, P3a/P3b) | 1 set | $20.00 | $20.00 | DC bus + output |
| 15 | Hardware kit | Screws, standoffs, DIN clips, labels | 1 set | $10.00 | $10.00 | |
| 16 | S4 signal harness | 8-pin Micro-Fit 3.0, ~150 mm | 1 | $3.00 | $3.00 | Board-to-board |

---

## 5. Component Count Summary

| Category | Unique Parts | Total Qty | Cost @100 |
|----------|-------------|-----------|-----------|
| Heatsinks | 2 | 2 | $125.00 |
| Thermal interface | 2 | ~36 | $30.00 |
| Fans + baffle + sensors | 4 | 11 | $157.00 |
| Enclosure + connectors | 7 | 7 | $102.00 |
| Bus bars + hardware | 2 | 2 | $30.00 |
| Harness | 1 | 1 | $3.00 |
| **Total** | **18** | **~59** | **$447.00** |

| Volume | Cost |
|--------|------|
| @100 | $447.00 |
| @500 | $363.00 |

---

## 6. Related Notes

- [[04-Thermal Budget]] — Thermal analysis and derating curves
- [[01-AC-Entry Board]] — PFC heatsink mounting
- [[02-DC-DC Board]] — DAB heatsink mounting
