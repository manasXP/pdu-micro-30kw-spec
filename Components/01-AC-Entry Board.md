---
tags: [pdu-micro, components, ac-entry, pfc, emi]
created: 2026-02-23
---

# AC-Entry Board Components (AC-ENTRY-01)

**Board:** 300 × 180 mm, 6-layer, 3 oz outer / 2 oz inner / 1 oz signal, FR4 TG170, ENIG
**Zones:** P (power entry) → A (EMI filter) → B (Vienna PFC) → C (DC bus) → D (DC output/contactor)

---

## 1. Zone P — Power Entry

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 1 | NTC inrush limiter | 10 Ω cold, 60 A rated | 3 | $2.00 | $6.00 | One per phase, bypassed after soft-start |
| 2 | Bypass relay | 60 A, 600 VAC, N.O. (Panasonic HE1AN) | 1 | $15.00 | $15.00 | Shorts NTCs after inrush |

**Zone P subtotal: $21.00 @100**

---

## 2. Zone A — EMI Filter (Two-Stage LC)

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 3 | CM choke 1 | VITROPERM W914, 3.3 mH, 60 A nanocrystalline | 1 | $60.00 | $60.00 | Primary CM attenuation |
| 4 | CM choke 2 | MnZn ferrite R42 toroids, 1.0 mH, 60 A (TDK PC95) | 1 | $15.00 | $15.00 | Second-stage CM |
| 5 | X-capacitor Cx1 | 2.2 µF 310 VAC X2 film (EPCOS B32924) | 3 | $2.50 | $7.50 | L-L, stage 1 |
| 6 | X-capacitor Cx2 | 1.0 µF 310 VAC X2 film | 3 | $2.00 | $6.00 | L-L, stage 2 |
| 7 | Y-capacitor Cy | 10 nF 250 VAC Y2 ceramic disc | 6 | $0.50 | $3.00 | L-PE |
| 8 | MOV (L-PE) | 680 VAC (EPCOS B72220S0681K101), 20 kA surge | 3 | $3.00 | $9.00 | Star to PE |
| 9 | MOV (L-L) | 680 VAC, 20 kA surge | 3 | $3.00 | $9.00 | Delta connection |
| 10 | Discharge resistors | 1 MΩ 1 W | 6 | $0.10 | $0.60 | Across each X-cap |

**Zone A subtotal: $110.10 @100**

> [!tip] Cost Optimization
> The VITROPERM W914 ($60) is the most expensive single passive. **Magnetec M-403-A** saves $25–35 per unit.

---

## 3. Zone B — Vienna PFC

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 11 | SiC Vienna module | **MSCSM120VR1M16CTPAG** (Microchip) | 1 | $250.00 | $250.00 | 1200 V, 171 A, 16 mΩ/pos, 62 mm SP6-P |
| 12 | PFC gate drivers | **MCP14700** isolated SiC-compatible | 3 | $2.50 | $7.50 | One per half-bridge leg |

**Zone B subtotal: $257.50 @100**

> [!warning] Supply Risk
> MSCSM120VR1M16CTPAG is **single-source** (Microchip only), 12–18 week lead time. Fallback: 18 discrete devices (6× MOSFETs + 12× SiC Schottky diodes) at +$30–50.

---

## 4. Zone C — DC Bus Capacitors

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 13 | Main bus electrolytic | Nichicon UBY 450 V 470 µF **125 °C** | 4 | $12.00 | $48.00 | 2 series per rail, split bus 700–920 VDC |
| 14 | Film snubber | EPCOS B32778 500 V 20 µF polypropylene | 2 | $15.00 | $30.00 | Low-ESR, high-frequency bypass |
| 15 | Bus midpoint balance | 100 µF 450 V electrolytic 125 °C | 2 | $6.00 | $12.00 | Voltage balancing |

**Zone C subtotal: $90.00 @100**

> [!note] Why 125 °C?
> PFC heatsink reaches 95–99 °C worst case. Standard 105 °C electrolytics fail the 120,000-hour MTBF target at that ambient. Alt: Nippon Chemi-con KMZ 450 V 125 °C (pin-compatible).

---

## 5. Zone D — DC Output / Contactor

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 16 | Output contactor | TE EV200HAANA, 1000 VDC, 200 A, 24 VDC coil | 1 | $45.00 | $45.00 | Pre-charge via firmware-controlled ramp |
| 17 | Output current sensor | LEM HTFS 200-P or shunt + isolator | 1 | $10.00 | $10.00 | Feedback for CC/CV control |

**Zone D subtotal: $55.00 @100**

---

## 6. Component Count Summary

| Category | Unique Parts | Total Qty | Cost @100 |
|----------|-------------|-----------|-----------|
| Power entry (Zone P) | 2 | 4 | $21.00 |
| EMI filter (Zone A) | 8 | 28 | $110.10 |
| Vienna PFC (Zone B) | 2 | 4 | $257.50 |
| DC bus caps (Zone C) | 3 | 8 | $90.00 |
| DC output (Zone D) | 2 | 2 | $55.00 |
| **AC-Entry Total** | **17** | **46** | **$533.60** |

| Volume | Board Cost |
|--------|-----------|
| @100 | $533.60 |
| @500 | $428.00 |

---

## 7. PCB Cost

| Item | @100 | @500 |
|------|------|------|
| AC-Entry PCB fab (6L, 3 oz, 300×180 mm) | $135.00 | $95.00 |

---

## 8. Related Notes

- [[03-Microchip SiC Device Selection]] — PFC module trade study
- [[05-EMI Filter Design]] — Filter design calculations
- [[02-DC-DC Board]] — Downstream DAB converter
