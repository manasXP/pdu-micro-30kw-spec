---
tags: [pdu-micro, components, pfc, vienna]
created: 2026-02-24
---

# PFC Board Components (PFC-01)

**Board:** ~250 × 180 mm, 6-layer, 3 oz outer / 2 oz inner / 1 oz signal, FR4 TG170, ENIG
**Zones:** B (Vienna PFC) → C (DC bus) → D (DC output/contactor)

> [!note] Origin
> These components were previously part of the AC-Entry board (AC-ENTRY-01) zones B, C, and D. They were migrated to the dedicated PFC board (PFC-01) as part of the 5-board restructure for the 3U rack Option A layout.

---

## 1. Zone B — Vienna PFC

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 1 | SiC Vienna module | **MSCSM120VR1M16CTPAG** (Microchip) | 1 | $250.00 | $250.00 | 1200 V, 171 A, 16 mΩ/pos, 62 mm SP6-P |
| 2 | PFC gate drivers | **MCP14700** isolated SiC-compatible | 3 | $2.50 | $7.50 | One per half-bridge leg |

**Zone B subtotal: $257.50 @100**

> [!warning] Supply Risk
> MSCSM120VR1M16CTPAG is **single-source** (Microchip only), 12–18 week lead time. Fallback: 18 discrete devices (6× MOSFETs + 12× SiC Schottky diodes) at +$30–50.

---

## 2. Zone C — DC Bus Capacitors

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 3 | Main bus electrolytic | Nichicon UBY 450 V 470 µF **125 °C** | 4 | $12.00 | $48.00 | 2 series per rail, split bus 700–920 VDC |
| 4 | Film snubber | EPCOS B32778 500 V 20 µF polypropylene | 2 | $15.00 | $30.00 | Low-ESR, high-frequency bypass |
| 5 | Bus midpoint balance | 100 µF 450 V electrolytic 125 °C | 2 | $6.00 | $12.00 | Voltage balancing |

**Zone C subtotal: $90.00 @100**

---

## 3. Zone D — DC Output / Contactor

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 6 | Output contactor | TE EV200HAANA, 1000 VDC, 200 A, 24 VDC coil | 1 | $45.00 | $45.00 | Pre-charge via firmware-controlled ramp |
| 7 | Output current sensor | LEM HTFS 200-P or shunt + isolator | 1 | $10.00 | $10.00 | Feedback for CC/CV control |

**Zone D subtotal: $55.00 @100**

---

## 4. Board-Level Connectors and Interconnects

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 8 | P1b input connector | High-current terminal block or bus bar landing pad, 3-phase | 1 | $10.00 | $10.00 | Receives ~80–120 mm bus bar from AC-Entry board |
| 9 | S5 contactor control connector | Molex Micro-Fit 3.0, 4-pin (43025-0400) | 1 | $3.00 | $3.00 | Contactor drive + aux feedback from Controller |

**Connectors subtotal: $13.00 @100**

---

## 5. Component Count Summary

| Category | Unique Parts | Total Qty | Cost @100 |
|----------|-------------|-----------|-----------|
| Vienna PFC (Zone B) | 2 | 4 | $257.50 |
| DC bus caps (Zone C) | 3 | 8 | $90.00 |
| DC output (Zone D) | 2 | 2 | $55.00 |
| Connectors | 2 | 2 | $13.00 |
| **PFC Board Total** | **9** | **16** | **$415.50** |

| Volume | Board Cost |
|--------|-----------|
| @100 | $415.50 |
| @500 | $333.00 |

---

## 6. PCB Cost

| Item | @100 | @500 |
|------|------|------|
| PFC PCB fab (6L, 3 oz, ~250×180 mm) | $125.00 | $88.00 |

---

## 7. Related Notes

- [[03-Microchip SiC Device Selection]] — PFC module trade study
- [[01-AC-Entry Board]] — Upstream AC input and EMI filter
- [[03-DC-DC Board]] — Downstream DAB converter
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/PFC/__init|PFC Board Layout]] — PCB layout documentation
