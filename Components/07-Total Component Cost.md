---
tags: [pdu-micro, components, cost-analysis, bom]
created: 2026-02-23
updated: 2026-02-24
---

# Total Component Cost Analysis

Complete cost rollup for one 30 kW PDU-Micro module at two volume tiers.

---

## 1. Per-Module BOM Summary

| # | Category | Board | @100 (USD) | @500 (USD) | % of Total |
|---|----------|-------|-----------|-----------|-----------|
| 1 | [[01-AC-Entry Board]] components | AC-ENTRY-02 | $191.10 | $155.00 | ~9.6% |
| 2 | [[02-PFC Board]] components | PFC-01 | $415.50 | $333.00 | ~22.0% |
| 3 | [[03-DC-DC Board]] components | DC-DC-01 | $641.70 | $518.50 | ~34.0% |
| 4 | [[04-Controller Board]] components | CTRL-01 | $48.40 | $39.00 | ~2.6% |
| 5 | Distributed Power Modules | WDR-120-24 + DC-DC | $108.00 | $90.00 | ~5.5% |
| 6 | [[06-Thermal and Mechanical]] | — | $374.00 | $306.00 | ~18.8% |
| 7 | PCB fabrication + assembly | All boards | $225.00 | $165.00 | ~12.0% |
| | **Subtotal** | | **$2,003.20** | **$1,605.50** | |
| 8 | Misc / rounding margin | | −$6.20 | −$17.50 | |
| | **Per-Module Total** | | **$1,997.00** | **$1,588.00** | **100%** |

---

## 2. PCB Fabrication + Assembly Breakdown

| Item | @100 | @500 |
|------|------|------|
| AC-Entry PCB (4L, 2 oz, 280×130 mm) | $45.00 | $32.00 |
| PFC PCB (6L, 3 oz, 250×180 mm) | $125.00 | $88.00 |
| DC-DC PCB (6L, 2 oz, 250×180 mm) | $120.00 | $85.00 |
| Controller PCB (4L, 1 oz, 120×100 mm) | $12.00 | $9.00 |
| ~~Aux PSU PCB~~ *(eliminated — DIN-rail PSU + per-board DC-DC modules)* | — | — |
| SMD assembly (~440 placements) | $50.00 | $38.00 |
| Stencil (amortized) | $5.00 | $2.00 |
| Conformal coating | $8.00 | $6.00 |
| S4 + S5 signal harnesses | $6.00 | $5.00 |
| **PCB + Assembly Total** | **$225.00** | **$165.00** |

---

## 3. Top 10 Cost Drivers

| Rank | Item                       | Part Number           | Qty | Ext @100 | % of BOM |
| ---- | -------------------------- | --------------------- | --- | -------- | -------- |
| 1    | DAB SiC MOSFETs            | MSC080SMA120B         | 24  | $432.00  | 23.0%    |
| 2    | Vienna PFC module          | MSCSM120VR1M16CTPAG   | 1   | $250.00  | 13.3%    |
| 3    | PFC PCB                    | 6L, 3 oz              | 1   | $125.00  | 6.6%     |
| 4    | DC-DC PCB                  | 6L, 2 oz              | 1   | $120.00  | 6.4%     |
| 5    | Single heatsink            | Al 6063-T5            | 1   | $90.00   | 4.8%     |
| 6    | Sheet metal enclosure      | 3U rack               | 1   | $90.00   | 4.8%     |
| 7    | Cooling fans               | 80/92 mm front exhaust | 3   | $90.00   | 4.8%     |
| 8    | CM choke (nanocrystalline) | VITROPERM W914        | 1   | $60.00   | 3.2%     |
| 9    | SMD assembly               | ~440 placements       | 1   | $50.00   | 2.7%     |
| 10   | DC bus electrolytics       | Nichicon UBY 125°C    | 4   | $48.00   | 2.6%     |

> Top 10 items account for **$1,355 (72.1%)** of the total BOM.

---

## 4. Cost by Component Type

| Type | @100 | @500 | % @100 |
|------|------|------|--------|
| SiC semiconductors | $682.00 | $536.00 | 36.3% |
| ICs (gate drivers, MCU, CAN, PLC) | $47.30 | $38.60 | 2.5% |
| Magnetics | $179.70 | $151.50 | 9.6% |
| EMI filter passives | $110.10 | $89.00 | 5.9% |
| DC bus capacitors | $90.00 | $72.00 | 4.8% |
| Thermal (heatsink + TIM + fans) | $214.00 | $175.00 | 11.4% |
| Sensors | $28.00 | $23.00 | 1.5% |
| Enclosure + mechanical | $159.50 | $130.00 | 8.5% |
| PCB + assembly | $225.00 | $165.00 | 12.0% |
| Misc (NTC, relay, passives) | $76.00 | $61.00 | 3.8% |

---

## 5. Volume Scaling — Per Module

| Volume | Per-Module | Δ vs @100 |
|--------|-----------|-----------|
| @100 | $1,997.00 | Baseline |
| @500 | $1,588.00 | −20.5% |

---

## 6. 5-Module System Cost (150 kW)

| Item | @100 | @500 |
|------|------|------|
| 5 × PDU-Micro modules | $9,985.00 | $7,940.00 |
| System CAN bus + wiring | $150.00 | $120.00 |
| System enclosure / rack | $500.00 | $400.00 |
| **150 kW System Total** | **$10,635.00** | **$8,460.00** |

**Cost per kW:** $71/kW @100, $56/kW @500

---

## 7. Cost Optimization Opportunities

| Opportunity                                  | Savings @100 | Confidence | Notes                          |
| -------------------------------------------- | ------------ | ---------- | ------------------------------ |
| Chinese SiC alternates (BASiC, SICC) for DAB | $100–130     | Medium     | Requires qualification testing |
| Magnetec M-403-A vs VITROPERM W914           | $25–35       | High       | Drop-in core replacement       |
| Chinese OEM fans (3 units)                   | $20–30       | High       | Equivalent CFM/dB specs        |
| Custom heatsink extrusion (NRE $2,500)       | $10–15/unit  | High       | ROI at ~200 units              |
| PCB panel optimization                       | $10–15       | Medium     | Combine small boards into panel |
| Microchip Direct volume pricing (ICs)        | $5–10        | High       | Gate drivers + MCU             |

**Total potential savings: $170–235 @100 → optimized BOM ~$1,732–$1,797**

---

## 8. Supply Chain Risk Summary

| Component | Risk Level | Lead Time | Mitigation |
|-----------|-----------|-----------|------------|
| MSCSM120VR1M16CTPAG | **High** | 12–18 wk | Single-source; 18-discrete fallback (+$30–50) |
| MSC080SMA120B | Medium | 10–14 wk | Wolfspeed C3M0075120K alternate (+$5–8/pc) |
| VITROPERM W914 | Medium | 8–12 wk | Magnetec M-403-A (−$25–35) |
| Litz wire (800-strand) | Medium | 8–12 wk | 46 AWG × 1200 strands (neutral cost) |
| All others | Low | 4–8 wk | Multiple sources available |

---

## 9. Related Notes

- [[Components/__init|Components]] — Components folder index
- [[07-BOM and Cost Analysis]] — Master BOM document
- [[01-Budget Estimate]] — Development programme budget
- [[03-Microchip SiC Device Selection]] — SiC device trade study
