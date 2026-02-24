---
tags: [pdu-micro, components, dc-dc, dab, sic]
created: 2026-02-23
---

# DC-DC Board Components (DC-DC-01)

**Board:** 250 × 180 mm, 6-layer, 2 oz (L1/L2/L5/L6), 1 oz (L3/L4), FR4 TG170, ENIG
**Topology:** 3-phase interleaved Dual Active Bridge (DAB), 100 kHz fixed, SPS modulation

---

## 1. SiC Power MOSFETs

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 1 | DAB SiC MOSFET | **MSC080SMA120B** (Microchip) | 24 | $18.00 | $432.00 | 1200 V, 80 mΩ, 31 A, TO-263-7 (D2PAK-7) |

**Qty breakdown:** 4/bridge × 2 bridges (pri + sec) × 3 phases = 24

**Key specs:**
- Qg: ~45 nC, Rth_jc: 0.70 °C/W, Tj_max: 200 °C
- Worst-case Tj at full load: 113 °C (87 °C margin)

> [!warning] Low-Voltage Operation Risk
> At 150 V output, secondary current reaches ~67 A/phase — exceeds MSC080SMA120B's 31 A rating. Consider **MSC040SMA120B** (40 mΩ, 52 A, ~$15–25/unit) for secondary bridge if low-voltage operation is required.

> [!tip] Cost Optimization
> Chinese SiC alternates (BASiC Semi, SICC) could save **$100–130** on this line item alone. MSC080SMA120B × 24 is the single largest cost driver at 24.1% of total BOM.

---

## 2. Gate Drivers

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 2 | Isolated gate driver | **MCP14700** SiC-compatible | 12 | $2.50 | $30.00 | One per half-bridge (4 half-bridges × 3 phases) |

---

## 3. Magnetics — Per Phase (×3)

| # | Component | Part Number / Spec | Qty/Phase | Unit @100 | Ext @100 (×3) | Notes |
|---|-----------|-------------------|-----------|-----------|---------------|-------|
| 3 | Transformer core | E65/32/27, 3C97 (Ferroxcube) or N97 (TDK) | 1 set | $14.00 | $42.00 | Bpk = 187–215 mT |
| 4 | Transformer bobbin | B65/32 Ferroxcube with pin header | 1 | $3.00 | $9.00 | |
| 5 | Primary winding | Litz 44 AWG × 800 strands, 21 turns | ~8 m | $16.00 | $48.00 | Np = 20 |
| 6 | Secondary winding | Litz 44 AWG × 400 strands, 42 turns | ~12 m | $14.40 | $43.20 | Ns = 20, n = 1.0 |
| 7 | Kapton insulation | 0.05 mm × 25 mm, 3 layers | 1 set | $1.50 | $4.50 | Interlayer isolation |
| 8 | Core clamp/mount | Spring clip or adhesive bracket | 1 | $1.00 | $3.00 | |
| 9 | Series inductor core | Kool Mu 77439 toroid, µ=60 (Magnetics Inc.) | 1 | $6.00 | $18.00 | Ls = 47 µH total (10 µH leakage + 37 µH external) |
| 10 | Series inductor winding | Litz 44 AWG × 400 strands, 18 turns | ~2.5 m | $3.00 | $9.00 | |
| 11 | DC blocking cap | Film, 10 µF 630 V polypropylene | 1 | $1.00 | $3.00 | Prevents transformer saturation |

**Magnetics subtotal (all 3 phases): $179.70 @100**

---

## 4. Component Count Summary

| Category | Unique Parts | Total Qty | Cost @100 |
|----------|-------------|-----------|-----------|
| SiC MOSFETs | 1 | 24 | $432.00 |
| Gate drivers | 1 | 12 | $30.00 |
| Transformer assemblies (×3) | 6 | 18 | $149.70 |
| Series inductors (×3) | 2 | 6 | $27.00 |
| DC blocking caps (×3) | 1 | 3 | $3.00 |
| **DC-DC Total** | **11** | **63** | **$641.70** |

| Volume | Board Cost |
|--------|-----------|
| @100 | $641.70 |
| @500 | $518.50 |

---

## 5. PCB Cost

| Item | @100 | @500 |
|------|------|------|
| DC-DC PCB fab (6L, 2 oz, 250×180 mm) | $120.00 | $85.00 |

---

## 6. Alternates and Risk

| Component | Risk | Alternate | Cost Impact |
|-----------|------|-----------|-------------|
| MSC080SMA120B (24×) | Newer product, 10–14 wk lead | C3M0075120K (Wolfspeed, 75 mΩ, TO-247) | +$5–8/pc |
| Litz wire 800-strand | 8–12 wk specialty lead | 46 AWG × 1200 strands | Neutral |
| Kool Mu 77439 toroid | Standard availability | Micrometals T106-2 (alt permeability) | +$1–2 |

---

## 7. Related Notes

- [[03-Microchip SiC Device Selection]] — MSC080SMA120B vs MSC040SMA120B trade study
- [[02-Magnetics Design]] — Transformer and inductor design calculations
- [[03-DAB Power Transfer]] — Phase-shift modulation analysis
- [[01-AC-Entry Board]] — Upstream PFC stage
