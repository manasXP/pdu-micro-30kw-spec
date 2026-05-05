---
tags: [pdu-micro, components, cost-analysis, bom, DAB, 3-leg-interleave]
created: 2026-02-23
updated: 2026-04-22
---

# Total Component Cost Analysis (Rev 1.0)

Complete cost rollup for one 30 kW PDU-Micro module at two volume tiers. Updated for the **3-leg interleaved DAB migration (Rev 1.0, 2026-04-22)**.

---

## 1. Per-Module BOM Summary (Rev 1.0)

| # | Category | Board | @100 (USD) | @500 (USD) | % of Total (@100 post cost-down) |
|---|----------|-------|-----------|-----------|-----------|
| 1 | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/Components/01-AC-Entry Board]] components | AC-ENTRY-04 | $171.60 | $140.00 | ~8.8 % |
| 2 | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/Components/02-PFC Board]] components (Rev 0.9 provisional) | PFC-02 | $425.10 | $340.60 | ~21.8 % |
| 3 | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/Components/03-DAB Board\|DC-DC Board]] components (3 DAB legs) | DCDC-02 | **$935** (target, post cost-down; $1,885 pilot after Rev 1.1 aux-MCU removal) | **$750** | **~48.3 %** |
| 4 | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/Components/04-Controller Board\|Controller Board]] (PFC + DC-DC supervisor) | Controller | $35.66 | $27.00 | ~1.8 % |
| 5 | Distributed Power Modules | WDR-120-24 + DC-DC | $108.00 | $90.00 | ~5.5 % |
| 6 | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/Components/06-Thermal and Mechanical]] | — | $230.00 | $190.00 | ~11.8 % |
| 7 | PCB fabrication + assembly | All boards | $230.00 | $170.00 | ~11.8 % |
| | **Per-Module Total (pilot with DCDC-02 @ $1,900)** | | **~$2,150** | — | — |
| | **Per-Module Total (Rev 1.1 cost-down target)** | | **~$1,935** | **~$1,540** | **100 %** |

> [!note] Rev 1.0 DAB Migration Impact (2026-04-22)
> Module cost rises from ~$1,541 (Rev 0.8 Polymorphic) → ~$1,935 (Rev 1.1 3-leg DAB target, post-primary-aux removal) = +$394 (+25.6 %). Drivers: 24× SiC FETs (vs 4) +$620, 3× magnetics (vs 1) +$255, per-leg aux supplies + 4× MCU control stack + active-secondary gate drive. Offsets: PIM-socket retirement, Payton volume pricing, on-PCB placement, **Rev 1.1 primary-aux retirement (−$16.50/module — 3× PIC16F1764 @ $1.50 and 3× TLP2770E V_BUS opto @ $4.00)**. **The cost uplift is the explicit price for 800 V-class EV coverage, V2G-ready hardware, and degraded-mode (N-1 leg) operation.**

---

## 2. PCB Fabrication + Assembly Breakdown

| Item | @100 | @500 |
|------|------|------|
| AC-Entry PCB (4L, 2 oz, 247×130 mm) | $40.00 | $28.00 |
| PFC PCB (6L, 3 oz, 250×180 mm) | $90.00 | $63.00 |
| DC-DC PCB (6L, 2 oz, 250×180 mm) | $80.00 | $56.00 |
| Custom PIM PCB ×1 (4L, ENIG+gold fingers, 51×38.5 mm) | incl. in PIM unit cost | incl. in PIM unit cost |
| SMD assembly (~320 placements) | $40.00 | $30.00 |
| Stencil (amortized) | $5.00 | $2.00 |
| Conformal coating | $8.00 | $6.00 |
| S4' relay + CAN internal harnesses | $5.00 | $4.00 |
| Contingency / rounding | $12.00 | $9.00 |
| **PCB + Assembly Total** | **$200.00** | **$150.00** |

> [!note] Assembly Reduction
> SMD placements reduced from ~440 to ~320 (fewer MOSFETs, gate drivers, snubber components, and magnetics hardware). Assembly cost drops accordingly.

---

## 3. Top 10 Cost Drivers

| Rank | Item | Part Number | Qty | Ext @100 | % of BOM |
|------|------|-------------|-----|----------|----------|
| 1 | **DC-DC SiC MOSFETs** | MSC025SMA120B4 | **24** | **$720.00** | **~33 %** (dominant) |
| 2 | DC-DC main transformers | Payton 63166 | 3 | $240.00 | 11.0 % |
| 3 | Single heatsink | Al 6063-T5 (uprated 500×320 mm) | 1 | $110.00 | 5.0 % |
| 4 | DC-DC PCB (large) | 6L, 2 oz, ~460×300 mm | 1 | $230.00 | 10.6 % |
| 5 | DC-DC gate drivers | MCP14C1SS050 | 24 | $72.00 | 3.3 % |
| 6 | DC-DC shim inductors | Payton 63296 | 3 | $75.00 | 3.4 % |
| 7 | PFC Vienna (Rev 0.9 discrete) | per DS50002952B (placeholder) | 18 devices | ~$225.00 | 10.3 % |
| 8 | PFC PCB | 6L, 3 oz, 250×180 mm | 1 | $90.00 | 4.1 % |
| 9 | CM choke (nanocrystalline) | VITROPERM W914 | 1 | $60.00 | 2.7 % |
| 7 | DC-DC transformer | PQ/ETD, leakage-integrated | 1 | $60.00 | 3.9% |
| 8 | DC bus electrolytics | Nichicon UBY 125°C | 4 | $48.00 | 3.1% |
| 9 | Output contactor | TE EV200HAANA | 1 | $45.00 | 2.9% |
| 10 | DC-DC SiC Schottky diodes | 1200V, 30A, TO-247-2 | 4 | $40.00 | 2.6% |

> Top 10 items account for **$853 (55.4%)** of the total BOM.

> [!tip] Cost Driver Shift
> DAB SiC MOSFETs were formerly the #1 cost driver at $432 (23% of BOM). With the Polymorphic migration, DC-DC MOSFETs drop to #2 at $100 (6.5%). The Vienna PFC module is now the single largest cost item. SiC semiconductor share of total BOM drops from ~36% to ~25%.

---

> [!warning] §§3–9 below describe Rev 0.8 Polymorphic state — superseded
> Sections 3 through 9 (top-10 cost drivers, cost-by-component-type, volume scaling, system cost, optimization opportunities, supply-chain risk, former-DAB-vs-Polymorphic comparison) reflect the Rev 0.8 Polymorphic BOM (~$1,541/module @100) and have not been refreshed for Rev 1.0/1.1. Authoritative current cost summary lives in **§1 (above)** and **§9b (below)**: Rev 1.1 target ~$1,935/module @100 with the 3-leg DAB DC-DC. Treat §§3–9 as historical record of the Rev 0.8 cost structure.

## 4. Cost by Component Type

| Type | @100 | @500 | % @100 |
|------|------|------|--------|
| SiC semiconductors (PFC module + DC-DC MOSFETs + diodes) | $390.00 | $312.00 | 25.3% |
| ICs (gate drivers, CAN xcvr, MCP6V51, MCP1501, dsPIC, misc) + custom PIM | $100.36 | $79.60 | 6.5% |
| Magnetics (DC-DC transformer) | $60.00 | $48.00 | 3.9% |
| EMI filter passives | $110.10 | $89.00 | 7.1% |
| DC bus + output filter capacitors | $120.00 | $96.00 | 7.8% |
| Thermal (heatsink + TIM) | $94.00 | $78.00 | 6.1% |
| Distributed power modules | $108.00 | $90.00 | 7.0% |
| Enclosure + mechanical (connectors, bus bars, frame) | $106.00 | $87.00 | 6.9% |
| PCB + assembly | $200.00 | $150.00 | 13.0% |
| Misc (NTC, relay, sensors, passives) | $52.54 | $42.40 | 3.4% |

---

## 5. Volume Scaling — Per Module

| Volume | Per-Module | Δ vs @100 |
|--------|-----------|-----------|
| @100 | ~$1,541 | Baseline |
| @500 | ~$1,228 | −20.3% |

---

## 6. 5-Module System Cost (150 kW)

| Item | @100 | @500 |
|------|------|------|
| 5 × PDU-Micro modules | $7,705 | $6,140 |
| Cabinet backplane + enclosure | $1,007 | $850 |
| System CAN bus + wiring | $50 | $40 |
| **150 kW System Total** | **~$8,762** | **~$7,030** |

**Cost per kW:** ~$58/kW @100, ~$47/kW @500

> [!note] System Cost Improvement
> Former 5-module system: ~$10,243 @100 ($68/kW). Polymorphic migration saves ~$1,481 at system level (−14.5%). Cost per kW improves from $68 to $58 @100 and from $55 to $47 @500.

---

## 7. Cost Optimization Opportunities

| Opportunity | Savings @100 | Confidence | Notes |
|-------------|-------------|------------|-------|
| Chinese SiC alternates (BASiC, SICC) for DC-DC primary | $20–30 | Medium | Only 4 MOSFETs now — smaller absolute savings than former 24× |
| Magnetec M-403-A vs VITROPERM W914 | $25–35 | High | Drop-in core replacement |
| Smaller heatsink (exploiting ~738 W vs ~1054 W margin) | $10–15 | Medium | Thermal analysis required |
| Custom heatsink extrusion (NRE $2,500) | $10–15/unit | High | ROI at ~200 units |
| PCB panel optimization | $10–15 | Medium | Combine small boards into panel |
| Microchip Direct volume pricing (ICs) | $5–10 | High | Gate drivers + MCU |
| Domestic transformer sourcing | $10–15 | Medium | Single transformer easier to source domestically |

**Total potential savings: $90–135 @100 → optimized BOM ~$1,406–$1,451**

> [!note] Reduced Optimization Headroom
> With the Polymorphic migration already capturing ~$300 in savings, the remaining optimization opportunities are smaller in absolute terms. The largest single remaining lever is the VITROPERM CM choke ($25–35), not SiC sourcing (only $20–30 now with 4 MOSFETs vs former $100–130 with 24).

---

## 8. Supply Chain Risk Summary

| Component | Risk Level | Lead Time | Mitigation |
|-----------|-----------|-----------|------------|
| MSCSM120VR1M16CTPAG | **High** | 12–18 wk | Single-source; 18-discrete fallback (+$30–50) |
| MSC025SMA120B4 | **Medium** | 10–16 wk | Single-source Microchip; MSC040SMA120B fallback (40 mΩ, −$7/pc) |
| VITROPERM W914 | Medium | 8–12 wk | Magnetec M-403-A (−$25–35) |
| PQ/ETD transformer assembly | Low | 4–6 wk | Multiple winding houses; single unit easier than 3× |
| All others | Low | 4–8 wk | Multiple sources available |

> [!tip] Improved Supply Chain
> The Polymorphic design significantly improves supply chain risk. Former design required 24× MSC080SMA120B (high-volume single-source SiC) — any shortage would halt production. New design needs only 4× MSC025SMA120B4, making spot-buy and alternate sourcing far more practical. Magnetics supply also simplified (1 transformer vs 3 + 3 inductors).

---

## 9. Cost Comparison: Former DAB vs Polymorphic DC-DC

| Category | Former @100 | Current @100 | Delta |
|----------|------------|-------------|-------|
| AC-Entry | $171.60 | $171.60 | — |
| PFC | $425.10 | $425.10 | — |
| DC-DC (was DAB) | $663.30 | $363.00 | −$300.30 |
| Controller | $73.36 | $73.36 | — |
| Distributed Power | $108.00 | $108.00 | — |
| Thermal & Mechanical | $220.00 | $200.00 | −$20.00 |
| PCB + Assembly | $218.00 | $200.00 | −$18.00 |
| **Module Total** | **~$1,837** | **~$1,541** | **−$296 (−16.1%)** |

### 9b. Rev 1.0 Comparison: Polymorphic → 3-Leg DAB (Rev 1.0)

| Category | Polymorphic Rev 0.8 @100 | 3-Leg DAB Rev 1.0 @100 (target) | Delta |
|---|---|---|---|
| DC-DC Board | $363 | $950 | +$587 |
| Controller Board | $73.36 | $35.66 | −$37.70 |
| Thermal + Mechanical | $200 | $230 | +$30 |
| PCB + Assembly | $200 | $230 | +$30 |
| Other (AC-Entry, PFC, Distributed Power) | ~$705 | ~$705 | 0 |
| **Module Total** | **~$1,541** | **~$1,950** | **+$410 (+26.6 %)** |

Rev 1.0 pays ~$410/module for 800 V coverage + N-1 leg degraded mode + V2G-ready hardware. Rev 1.1 cost-down pass targets bringing this down another ~$100 via MSC025SMA120B4 volume pricing and Payton second-source qualification.

---

## 10. Related Notes

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/__init|Components]] — Components folder index
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/07-BOM and Cost Analysis]] — Master BOM document
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-PM/01-Budget Estimate]] — Development programme budget
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/03-Microchip SiC Device Selection]] — SiC device trade study
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] — DC-DC topology trade study
