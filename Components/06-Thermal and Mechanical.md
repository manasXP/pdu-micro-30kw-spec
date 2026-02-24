---
tags: [pdu-micro, components, thermal, mechanical, enclosure]
created: 2026-02-23
updated: 2026-02-24
---

# Thermal and Mechanical Components

Components not specific to a single PCB — heatsink, fans, enclosure, connectors, and assembly hardware.

---

## 1. Heatsinks

| # | Component | Specification | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|--------------|-----|-----------|----------|-------|
| 1 | Single heatsink | Al 6063-T5 extrusion, ~400×280×48mm, ~65 fins, 40mm fin height | 1 | $90.00 | $90.00 | Rth_sa = 0.035°C/W, combined 1054W |

> [!tip] Cost Optimization
> Custom extrusion tooling NRE ~$2,500 saves **$10–15/unit @100**.

---

## 2. Thermal Interface Materials

| # | Component | Specification | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|--------------|-----|-----------|----------|-------|
| 2 | Thermal pads | Bergquist GP3000S, 0.25 mm, pre-cut | ~35 pcs | $0.80 | $28.00 | Under all power devices |
| 3 | Thermal grease | Heatsink-to-chassis (amortized) | 1 tube | $2.00 | $2.00 | |

---

## 3. Fans and Sensors

| # | Component | Specification | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|--------------|-----|-----------|----------|-------|
| 4 | Front exhaust fan | 80×80×25mm or 92×92×25mm, 12V PWM, ball bearing | 3 | $30.00 | $90.00 | Rear-to-front airflow |
| 5 | NTC temperature sensor | 10 kΩ NTC + signal conditioning | 2 | $2.00 | $4.00 | Heatsink + ambient |

> [!tip] Cost Optimization
> Chinese OEM fans save **$20–30** total across 3 units.

---

## 4. Enclosure and Connectors

| # | Component | Specification | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|--------------|-----|-----------|----------|-------|
| 6 | Sheet metal enclosure | 1.5mm steel, 482×320×133.5mm 3U rack, powder coat | 1 | $90.00 | $90.00 | Standard 19" rack |
| 7 | AC input connector | 3P+N+PE, 60 A panel mount (P1a, M6 stud) | 1 | $12.00 | $12.00 | |
| 8 | DC output connector | 2-pole, 100 A panel mount (M8 stud or Anderson SB175) | 1 | $10.00 | $10.00 | |
| 9 | CAN connector | DB9 or M12 | 1 | $3.00 | $3.00 | Inter-module stacking |
| 10 | Signal connector | Auxiliary I/O, 10-pin | 1 | $2.00 | $2.00 | |
| 11 | Bus bars | Copper, tin-plated (P2 laminated pair, P3a/P3b) | 1 set | $20.00 | $20.00 | DC bus + output |
| 12 | Hardware kit | Screws, standoffs, DIN clips, labels | 1 set | $10.00 | $10.00 | |
| 13 | S4 signal harness | 6-pin Micro-Fit 3.0, ~50mm | 1 | $2.50 | $2.50 | Controller → AC-Entry (piggyback) |
| 13a | P6 harness (AC-Entry) | 2-pin Micro-Fit 3.0, ~200mm | 1 | $1.50 | $1.50 | WDR-120-24 → AC-Entry (relay coil 24V) |
| 14 | DIN rail segment | 35mm, 100mm length, steel | 1 | $1.50 | $1.50 | MCB mounting |
| 15 | P1b bus bar | Cu, tin-plated, ~80–120mm, 3-phase | 1 | $5.00 | $5.00 | AC-Entry to PFC |
| 16 | S5 signal harness | 4-pin Micro-Fit 3.0, ~150mm | 1 | $3.00 | $3.00 | Controller to PFC |

---

## 5. Component Count Summary

| Category | Unique Parts | Total Qty | Cost @100 |
|----------|-------------|-----------|-----------|
| Heatsink | 1 | 1 | $90.00 |
| Thermal interface | 2 | ~36 | $30.00 |
| Fans + sensors | 2 | 5 | $94.00 |
| Enclosure + connectors | 5 | 5 | $117.00 |
| Bus bars + hardware | 3 | 3 | $35.00 |
| Harnesses + DIN rail | 4 | 4 | $8.50 |
| **Total** | **17** | **~54** | **$374.00** |

| Volume | Cost |
|--------|------|
| @100 | $374.00 |
| @500 | $306.00 |

---

## 6. Related Notes

- [[04-Thermal Budget]] — Thermal analysis and derating curves
- [[02-PFC Board]] — PFC heatsink mounting
- [[03-DC-DC Board]] — DAB heatsink mounting
