---
tags: [pdu-micro, components, cost-analysis, bom]
created: 2026-02-23
---

# Total Component Cost Analysis

Complete cost rollup for one 30 kW PDU-Micro module at two volume tiers.

---

## 1. Per-Module BOM Summary

| # | Category | Board | @100 (USD) | @500 (USD) | % of Total |
|---|----------|-------|-----------|-----------|-----------|
| 1 | [[01-AC-Entry Board]] components | AC-ENTRY-01 | $533.60 | $428.00 | 29.5% |
| 2 | [[02-DC-DC Board]] components | DC-DC-01 | $641.70 | $518.50 | 35.5% |
| 3 | [[03-Controller Board]] components | CTRL-01 | $47.30 | $38.00 | 2.6% |
| 4 | [[04-Aux PSU Board]] components | AUX-PSU-01 | $21.00 | $17.00 | 1.2% |
| 5 | [[05-Thermal and Mechanical]] | — | $447.00 | $363.00 | 24.0% |
| 6 | PCB fabrication + assembly | All boards | $214.00 | $155.50 | 11.8% |
| | **Subtotal** | | **$1,904.60** | **$1,520.00** | |
| 7 | Misc / rounding margin | | −$71.40 | −$64.80 | |
| | **Per-Module Total** | | **$1,833.20** | **$1,455.20** | **100%** |

---

## 2. PCB Fabrication + Assembly Breakdown

| Item | @100 | @500 |
|------|------|------|
| AC-Entry PCB (6L, 3 oz, 300×180 mm) | $135.00 | $95.00 |
| DC-DC PCB (6L, 2 oz, 250×180 mm) | $120.00 | $85.00 |
| Controller PCB (4L, 1 oz, 120×100 mm) | $12.00 | $9.00 |
| Aux PSU PCB (4L, 1 oz, 100×80 mm) | Included | — |
| SMD assembly (~430 placements) | $48.00 | $37.00 |
| Stencil (amortized) | $5.00 | $2.00 |
| Conformal coating | $8.00 | $6.00 |
| S4 signal harness | $3.00 | $2.50 |
| **PCB + Assembly Total** | **$214.00** | **$155.50** |

---

## 3. Top 10 Cost Drivers

| Rank | Item | Part Number | Qty | Ext @100 | % of BOM |
|------|------|------------|-----|----------|----------|
| 1 | DAB SiC MOSFETs | MSC080SMA120B | 24 | $432.00 | 24.1% |
| 2 | Vienna PFC module | MSCSM120VR1M16CTPAG | 1 | $250.00 | 14.0% |
| 3 | AC-Entry PCB | — | 1 | $135.00 | 7.5% |
| 4 | DC-DC PCB | — | 1 | $120.00 | 6.7% |
| 5 | Cooling fans | 80 mm sidewall (4) + 60 mm fin-channel (2) | 6 | $144.00 | 7.9% |
| 6 | DAB heatsink | Al 6063-T5 | 1 | $75.00 | 4.2% |
| 7 | Enclosure | Sheet metal | 1 | $65.00 | 3.6% |
| 8 | CM choke (nanocrystalline) | VITROPERM W914 | 1 | $60.00 | 3.4% |
| 9 | PFC heatsink | Al 6063-T5 | 1 | $50.00 | 2.8% |
| 10 | DC bus electrolytics | Nichicon UBY 125 °C | 4 | $48.00 | 2.7% |

> Top 10 items account for **$1,340 (74.9%)** of the total BOM.

---

## 4. Cost by Component Type

| Type | @100 | @500 | % @100 |
|------|------|------|--------|
| SiC semiconductors | $682.00 | $536.00 | 38.1% |
| ICs (gate drivers, MCU, CAN, PLC) | $47.30 | $38.60 | 2.6% |
| Magnetics | $179.70 | $151.50 | 10.0% |
| EMI filter passives | $110.10 | $89.00 | 6.2% |
| DC bus capacitors | $90.00 | $72.00 | 5.0% |
| Thermal (heatsinks + TIM + fans + baffle) | $312.00 | $254.00 | 17.0% |
| Sensors | $32.00 | $26.00 | 1.8% |
| Enclosure + mechanical | $122.00 | $98.00 | 6.8% |
| PCB + assembly | $214.00 | $155.50 | 12.0% |
| Misc (NTC, relay, passives) | $44.10 | $34.60 | 2.5% |

---

## 5. Volume Scaling — Per Module

| Volume | Per-Module | Δ vs @100 |
|--------|-----------|-----------|
| @100 | $1,833.20 | Baseline |
| @500 | $1,455.20 | −20.6% |

---

## 6. 5-Module System Cost (150 kW)

| Item | @100 | @500 |
|------|------|------|
| 5 × PDU-Micro modules | $9,166.00 | $7,276.00 |
| System CAN bus + wiring | $150.00 | $120.00 |
| System enclosure / rack | $500.00 | $400.00 |
| **150 kW System Total** | **$9,816.00** | **$7,796.00** |

**Cost per kW:** $65/kW @100, $52/kW @500

---

## 7. Cost Optimization Opportunities

| Opportunity | Savings @100 | Confidence | Notes |
|-------------|-------------|-----------|-------|
| Chinese SiC alternates (BASiC, SICC) for DAB | $100–130 | Medium | Requires qualification testing |
| Magnetec M-403-A vs VITROPERM W914 | $25–35 | High | Drop-in core replacement |
| Chinese OEM fans (6 units) | $30–45 | High | Equivalent CFM/dB specs |
| Custom heatsink extrusion (NRE $2,500) | $15/unit | High | ROI at ~170 units |
| PCB panel optimization | $10–15 | Medium | Combine Ctrl + Aux PSU panel |
| Microchip Direct volume pricing (ICs) | $5–10 | High | Gate drivers + MCU |

**Total potential savings: $180–240 @100 → optimized BOM ~$1,549–$1,609**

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
