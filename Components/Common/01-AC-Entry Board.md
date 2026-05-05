---
tags: [pdu-micro, components, ac-entry, emi, mcb]
created: 2026-02-23
updated: 2026-02-24
---

# AC-Entry Board Components (AC-ENTRY-04)

**Board:** ~247 × 130 mm, 4-layer, 2 oz, FR4 TG170, ENIG, vertical mount
**Zones:** P (power entry) → A (EMI filter)

> [!note] Scope Reduction
> AC-ENTRY-02 replaces the former AC-ENTRY-01 (300×180mm, 6L). Zones B (Vienna PFC), C (DC bus caps), and D (DC output/contactor) have migrated to the dedicated PFC board. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/PFC/02-PFC Board]] for those components.

---

## 1. Zone P — Power Entry

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 1 | NTC inrush limiter | 10 Ω cold, 60 A rated | 3 | $2.00 | $6.00 | One per phase, bypassed after soft-start |
| 2 | Bypass relay | Panasonic HE1AN-Q-DC24V, 60 A, 600 VAC, N.O., 24 VDC coil | 3 | $15.00 | $45.00 | One per phase; shorts NTCs after inrush |
| 2a | P6 connector | Molex Micro-Fit 3.0 2-pin (43025-0200) | 1 | $0.50 | $0.50 | 24V bus input for relay coil power |

**Zone P subtotal: $51.50 @100**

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

## ~~3. Zone MCB — REMOVED (Architecture A)~~

> [!warning] Zone MCB Eliminated
> The D-curve 63A MCB ($18), DIN rail segment ($1.50), and P1b output connector ($10) have been removed from the AC-Entry board. Per-module overcurrent protection is now provided by the cabinet backplane (one MCB per slot). See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/13-Architecture A Trade Study]] and [[13-Cabinet Backplane Design]].
>
> The P1b bus bar landing pads remain on the board (Zone A output), but the terminal block connector is no longer needed — the bus bar connects directly to Zone A output pads.

---

## 3a. Backplane AC Input Connector (Replaces P1a M6 Studs)

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 11 | Backplane AC connector | 3P+PE blind-mate, 60A, 530 VAC rated | 1 | $10.00 | $10.00 | Replaces former P1a M6 panel-mount studs; mates with cabinet backplane |

**Backplane connector subtotal: $10.00 @100**

---

## 4. Component Count Summary

| Category | Unique Parts | Cost @100 |
|----------|-------------|-----------|
| Power entry (Zone P) | 3 | $51.50 |
| EMI filter (Zone A) | 8 | $110.10 |
| Backplane connector | 1 | $10.00 |
| **AC-Entry Total** | **~12** | **$171.60** |

| Volume | Board Cost |
|--------|-----------|
| @100 | $171.60 |
| @500 | ~$140.00 |

---

## 5. PCB Cost

| Item | @100 | @500 |
|------|------|------|
| AC-Entry PCB fab (4L, 2 oz, ~247×130 mm) | $40.00 | $28.00 |

---

## 6. Related Notes

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/PFC/02-PFC Board]] — Vienna PFC, DC bus caps, and DC output components (migrated from former Zones B/C/D)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/05-EMI Filter Design]] — Filter design calculations
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/DAB/03-DAB Board|DC-DC Board]] — Downstream DC-DC converter (3-leg interleaved DAB per Microchip 11 kW DAB DS70005603A × 3)
