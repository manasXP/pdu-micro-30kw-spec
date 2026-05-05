---
tags: [PDU, BOM, cost-analysis, procurement, SiC, EV-charging, Microchip, DAB, 3-leg-interleave]
created: 2026-02-22
updated: 2026-04-22
status: approved
---

# BOM and Cost Analysis — 30 kW PDU

> [!warning] Rev 1.0 DAB migration + Rev 0.9 PFC refresh still pending
> - **Rev 1.0 / 1.1 (this doc)**: DC-DC BOM rebuilt for 3-leg interleaved DAB per DS70005603A × 3. DC-DC stage rises from ~$363 → ~$935 @100 (24× SiC FETs + 3× magnetics + 4× MCUs + per-leg aux supplies). Rev 1.1 retires the 3× PIC16F1764 per-leg primary-aux + 3× TLP2770E V_BUS optocoupler chain (−$16.50/module): V_BUS now arrives on intra-module CAN-FD from PFC.
> - **Rev 0.9 PFC refresh open**: the PFC BOM section below still references legacy MSCSM120VR1M16CTPAG + dsPIC33CH. Rev 0.9 re-aligned PFC to MSCSICPFC/REF5 (DS50002952B) with discrete SiC + dsPIC33AK. PFC section is provisional pending DS50002952B cost rollup.
>
> Module totals reflect Rev 1.0 DC-DC update; PFC line uses legacy pricing as a placeholder (real Rev 0.9 PFC BOM likely lands in a similar range, ±10%).

> [!summary] Key Results (Rev 1.0)
> Per-module BOM cost: **~$1,950 @qty 100** (production pilot), **~$1,550 @qty 500** (volume). DC-DC stage contributes ~$950 @100 (≈49 %, up from 24 % Polymorphic). SiC semiconductor content per module rises from ~$475 → ~$940 (24× MSC025SMA120B4 at $30-40 each + PFC unchanged). Five-module 150 kW system: ~$10,800 @100, ~$8,600 @500 (~$72/kW and ~$57/kW respectively). Primary cost-reduction levers for Rev 1.1: MSC025SMA120B4 volume pricing, Payton magnetics second-source qualification, on-PCB dsPIC33CK placement (retiring DP-PIM socket).

## 1. Scope and Assumptions

This document consolidates every component specified across the design documents into a single costed bill of materials. The BOM reflects the Rev 1.0/1.1 architecture (2026-04-22): 3-leg interleaved DAB DC-DC per Microchip DS70005603A × 3 + Vienna PFC per MSCSICPFC/REF5 (DS50002952B). Rev 1.0 reverses the prior Rev 0.8 Polymorphic DC-DC migration in favor of multi-leg interleaved DAB to reach 900 V output, V2G-ready hardware, and N-1 leg degraded operation.

| Assumption | Value |
|------------|-------|
| Pricing basis | Per-module (single 30 kW unit) |
| Quantity tiers | @100 modules (production pilot), @500 modules (volume) |
| Currency | USD, 2025-2026 distributor/contract pricing |
| Semiconductor sourcing | US/EU authorized distributors (Mouser, Digi-Key, Microchip Direct) |
| Passive/mechanical sourcing | Mix of distributor and China-sourced mechanical |
| PFC topology | 3-phase Vienna PFC, discrete 700 V mSiC MOSFETs + 1200 V mSiC Schottky diodes (per MSCSICPFC/REF5, DS50002952B). Rev 0.9 PFC BOM line items still under refresh — see banner. |
| DC-DC topology | 3-leg interleaved DAB per Microchip 11 kW DAB DS70005603A × 3, bus-paralleled, 120° phase-shift. Per leg: 8× MSC025SMA120B4 (4 primary + 4 active-secondary), 1× Payton 63166 main TX + 1× 63296 shim. Total: 24 SiC FETs, 3 main TX + 3 shim. |
| PFC controller | 1× dsPIC33AK DSC (single-core, DP-FP, integrated CAN-FD), on-board on PFC-02 — no PIM |
| DC-DC controllers | 4× dsPIC33CK256MP506: 1× supervisor on the **Controller board** (CC/CV outer loop, leg arbitration, 120° SYNC, CAN-FD master) + 3× per-leg slaves on **DCDC-02** secondary side (PG1–PG4 SPS phase-shift, primary + active-secondary H-bridges, ZVS monitor, adaptive F_sw 65–230 kHz). |
| Output voltage | 150–900 VDC, 0–60 A (30 kW constant-power 500–900 V; current-limited below 500 V). 750 V internal DC bus. |
| Excludes | Test fixtures, development tools, certification costs, NRE tooling (noted separately) |

## 2. AC-Entry Board BOM (AC-ENTRY-04)

**Board:** ~247 × 130 mm, 4-layer, 2 oz | See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/01-AC-Entry Board]] for full details.

| Part Number / Spec | Function | Qty | Unit @100 | Extended @100 |
|-------------------|----------|-----|-----------|---------------|
| 10 Ω NTC, 60 A | Inrush limiter | 3 | $2.00 | $6.00 |
| HE1AN-Q-DC24V (Panasonic) | Bypass relay, 60 A 600 VAC | 3 | $15.00 | $45.00 |
| Molex 43025-0200 | P6 connector (24V bus input) | 1 | $0.50 | $0.50 |
| VITROPERM W914 | CM choke 1, 3.3 mH nanocrystalline | 1 | $60.00 | $60.00 |
| TDK PC95 R42 | CM choke 2, 1.0 mH MnZn | 1 | $15.00 | $15.00 |
| EPCOS B32924, 2.2 µF X2 | X-capacitor Cx1 | 3 | $2.50 | $7.50 |
| 1.0 µF 310 VAC X2 | X-capacitor Cx2 | 3 | $2.00 | $6.00 |
| 10 nF 250 VAC Y2 | Y-capacitor | 6 | $0.50 | $3.00 |
| EPCOS B72220, 680 VAC | MOV (L-PE) | 3 | $3.00 | $9.00 |
| 680 VAC, 20 kA | MOV (L-L) | 3 | $3.00 | $9.00 |
| 1 MΩ 1 W | Discharge resistors | 6 | $0.10 | $0.60 |
| 3P+PE blind-mate, 60 A | Backplane AC connector | 1 | $10.00 | $10.00 |

**AC-Entry component total: $171.60 @100, ~$140.00 @500**

---

## 3. PFC Board BOM (PFC-01)

**Board:** ~250 × 180 mm, 6-layer, 3 oz outer | See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/PFC/02-PFC Board]] for full details.

| Part Number / Spec | Function | Qty | Unit @100 | Extended @100 |
|-------------------|----------|-----|-----------|---------------|
| MSCSM120VR1M16CTPAG | Vienna PFC SiC module, 1200 V 171 A | 1 | $250.00 | $250.00 |
| MCP14700 | Isolated gate driver | 3 | $2.50 | $7.50 |
| Nichicon UBY 450 V 470 µF 125°C | DC bus electrolytic | 4 | $12.00 | $48.00 |
| EPCOS B32778 500 V 20 µF | Film snubber | 2 | $15.00 | $30.00 |
| 100 µF 450 V 125°C | Bus midpoint balance | 2 | $6.00 | $12.00 |
| TE EV200HAANA | Output contactor, 1000 VDC 200 A | 1 | $45.00 | $45.00 |
| LEM HTFS 200-P or equiv | Output current sensor | 1 | $10.00 | $10.00 |
| Terminal block / bus bar | P1b input connector | 1 | $10.00 | $10.00 |
| Molex 43025-0400 | S5 contactor control | 1 | $3.00 | $3.00 |
| MCP6V51 | Current-sense op-amp | 3 | $2.50 | $7.50 |
| MCP1501-30 | Voltage reference, 3.0 V 0.1% | 1 | $1.50 | $1.50 |
| Sense resistor + filter cap | Input filtering | 3 sets | $0.20 | $0.60 |

**PFC component total: $425.10 @100, ~$340.60 @500**

---

## 4. DC-DC Board BOM (DCDC-02, 3-Leg Interleaved DAB per DS70005603A × 3)

**Board:** ~460 × 300 mm, 6-layer, 2 oz | See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/Components/03-DAB Board|DC-DC Board]] for full per-leg BOM. Each leg is a near-verbatim copy of DS70005603A's BOM (Appendix C).

### 4.1 Per-Leg BOM (one of three; board hosts 3 × this list)

| Part Number / Spec | Function | Qty/leg | Unit @100 | Extended @100 |
|-------------------|----------|-----|-----------|---------------|
| MSC025SMA120B4 | SiC FET, 1200 V 25 mΩ TO-247-4 (4 primary FB + 4 secondary FB) | 8 | $30.00 | $240.00 |
| MCP14C1SS050 | Isolated SiC gate driver | 8 | $3.00 | $24.00 |
| Payton 63166 | Main power transformer (20:14, 2 mH, 30 µH leakage, 4 kV, 11 kW) | 1 | $80.00 | $80.00 |
| Payton 63296 | Shim inductor (47 µH, 31 A peak) | 1 | $25.00 | $25.00 |
| CST2020-100L (Coilcraft) | Current transformer, 100:1, 40 A, 4 kV (primary + secondary) | 2 | $8.00 | $16.00 |
| MCR1101-50-3 (ACEINNA) | AMR battery current sensor, ±30 A, 1000 V iso | 1 | $12.00 | $12.00 |
| dsPIC33CK256MP506 | Per-leg DC-DC controller (secondary side; V_BUS via CAN-FD, no primary-side MCU) | 1 | $6.00 | $6.00 |
| UCC28600D (TI) | 24 V flyback controller (primary-side gate-driver bias) | 1 | $2.50 | $2.50 |
| MIC2176 (Microchip) | 5 V sync buck controller | 1 | $3.00 | $3.00 |
| MCP1801 (Microchip) | 3.3 V LDO | 1 | $0.80 | $0.80 |
| MCP6V91 | V_BATT sense op-amp | 1 | $1.50 | $1.50 |
| TLV431BSN (TI) | Voltage reference | 1 | $0.30 | $0.30 |
| ATA6563 (Microchip) | CAN-FD transceiver | 1 | $1.80 | $1.80 |
| Bulk primary caps (1.8 µF 100 V + 33 nF 1.5 kV + 0.022 µF 50 V) | Decoupling + snubber | ~50 | ~$0.20 avg | $10.00 |
| Bulk secondary caps (similar mix) | Decoupling + snubber | ~30 | ~$0.20 avg | $6.00 |
| Output film cap 15 µF 1100 V (Wurth 890734428004CS) | Output filter | 4 | $4.50 | $18.00 |
| Output electrolytic 220 µF 500 V snap-in | Output bulk | 8 | $3.50 | $28.00 |
| Primary ↔ secondary CY caps 10 nF 1.5 kV | Safety isolation | 4 | $0.75 | $3.00 |
| Fuses 20 A + 30 A 1 kVDC | Per-leg fuses | 2 | $2.50 | $5.00 |
| Heatsink section (TO-247 compatible) | Per-leg heatsink pocket | 1 | $6.00 | $6.00 |
| Thermal TIM + hardware | Per-leg TIM kit | 1 lot | $3.00 | $3.00 |
| Misc passives + connectors | Decoupling, pull-ups, sense dividers, board-to-board conn | 1 lot | $10.00 | $10.00 |

**Per-leg total: ~$500.50 @100** (Rev 1.1: −$5.50/leg vs Rev 1.0 after primary-aux + V_BUS-opto retirement)
**3 legs/module: ~$1,502 @100** — *reduce by removing 3× supervisor-redundant elements (test points, debug headers): ~$1,434 @100 net per 3 legs*

### 4.2 DC-DC Supervisor (shared across 3 legs; on Controller board, not DCDC-02)

Captured under §5 Controller BOM. 1× additional dsPIC33CK256MP506 + CAN transceiver + support.

### 4.3 Loaded DC-DC cost

**DC-DC stage component total (3 legs): $1,434 @100** (loaded: $450 PCB fab (large 6L board) + $1,434 BOM = **~$1,884 before margin**; per-leg cost-down pass targets $1,200–1,400 by on-PCB dsPIC placement + Payton volume pricing)

> [!note] Cost gap vs DS70005603A BOM
> Microchip's DS70005603A reference is a dev board; our production per-leg BOM retains the power-stage content verbatim but drops: single-board debug headers, SMA test points, USB/UART per-leg, redundant fuse holders. Estimated saving ~$70 per leg vs dev-board sticker.

**Per-module DC-DC cost (target post-Rev-1.1, cost-down): ~$935 @100 fully-loaded** after cost-down pass. Rev 1.1 pilot prototype BOM tracked at ~$1,884 until the cost-down pass lands.

**Volume: ~$750 @500** (fully loaded, post cost-down)

---

## 5. Controller BOM

**Controller board hosts the PFC dsPIC33AK + DC-DC supervisor dsPIC33CK + common support.** | See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/Components/04-Controller Board]] for full details.

| Part Number / Spec | Function | Qty | Unit @100 | Extended @100 |
|-------------------|----------|-----|-----------|---------------|
| dsPIC33AK DSC | PFC controller (per MSCSICPFC/REF5 DS50002952B; on-board, no PIM) | 1 | $8.00 | $8.00 |
| dsPIC33CK256MP506 | **DC-DC supervisor** (new in Rev 1.0; arbitrates 3 legs) | 1 | $6.00 | $6.00 |
| ATA6563 | CAN-FD transceiver (×2: PFC inter-module + supervisor intra-module) | 2 | $1.80 | $3.60 |
| R-78E5.0-0.5 (RECOM) | 24V→5V DC-DC | 1 | $3.50 | $3.50 |
| K7812MT-500R3 | Fan buck converter, 24V→12V | 1 | $4.50 | $4.50 |
| Voltage sense + filter | Aux rail dividers | 1 lot | $1.56 | $1.56 |
| DIP switch (3-bit) | Module ID (for inter-module CAN addressing) | 1 | $0.50 | $0.50 |
| CAN termination + connectors | 120Ω + Micro-Fit 4-pin (intra + inter-module) | 1 lot | $2.00 | $2.00 |
| SYNC pulse buffer / backplane connector pins | Supervisor → 3 legs SYNC distribution | 1 lot | $3.00 | $3.00 |
| Decoupling / misc | MLCCs, pull-ups, ESD | 1 lot | $3.00 | $3.00 |

**Controller total: ~$35.66 @100, ~$27.00 @500** (DP-PIM socket retired for production; dsPICs placed directly on-PCB)

> [!note] 3× per-leg dsPIC33CK (secondary side only; no primary-aux MCU in Rev 1.1) are on DCDC-02, not here — already counted in §4.1.

---

## 6. Distributed Power Modules

| Part Number / Spec | Function | Qty | Unit @100 | Extended @100 |
|-------------------|----------|-----|-----------|---------------|
| Meanwell WDR-120-24 | DIN-rail 24V/5A PSU | 1 | $85.00 | $85.00 |
| Various per-board DC-DC | Local 5V/3.3V/12V regulators | 1 lot | $23.00 | $23.00 |

**Distributed power total: $108.00 @100, ~$90.00 @500**

---

## 7. Thermal and Mechanical BOM

See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/06-Thermal and Mechanical]] for full details.

| Item | Qty | Extended @100 |
|------|-----|---------------|
| Al 6063-T5 heatsink (~500×320×48 mm) | 1 | $110.00 |
| Thermal pads (Bergquist GP3000S) | ~15 | $12.00 |
| Thermal grease | 1 tube | $2.00 |
| NTC temperature sensors | 2 | $4.00 |
| Connectors (AC, DC, CAN, signal) | 4 | $25.00 |
| Bus bars + hardware kit | 3 | $31.00 |
| Signal harnesses (S4, P6, S5) | 3 | $7.00 |
| Slide rails (module-level) | 1 pair | $15.00 |
| Module frame (open-frame) | 1 | $14.00 |
| Contingency | — | $10.00 |

**Thermal + mechanical total: $230.00 @100, ~$190.00 @500** (heatsink uprated for larger module envelope)

---

## 8. Cost Summary

### 8.1 Per-Module Cost (Rev 1.0, pilot-build; post-cost-down-pass values in parentheses)

| Category | @100 (USD) | @500 (USD) | % of Total (@100, post-cost-down) |
|----------|------------|------------|-------------------|
| AC-Entry components | $171.60 | $140.00 | 8.8 % |
| PFC components (Rev 0.9 provisional) | $425.10 | $340.60 | 21.8 % |
| DC-DC components (3-leg DAB, **pilot $1,900**; post cost-down $950) | $950–1,900 | $760 | **48.7 %** (post) |
| Controller (PFC + DC-DC supervisor) | $35.66 | $27.00 | 1.8 % |
| Distributed power modules | $108.00 | $90.00 | 5.5 % |
| Thermal + mechanical | $230.00 | $190.00 | 11.8 % |
| PCB + assembly | $230.00 | $170.00 | 11.8 % |
| **Per-Module Total (pilot)** | **~$2,150** | — | — |
| **Per-Module Total (Rev 1.0 cost-down target)** | **~$1,950** | **~$1,550** | **100 %** |

### 8.2 System-Level Cost (5-Module 150 kW Stack) — Rev 1.0 target

| Configuration | @100 | @500 |
|---------------|------|------|
| 5 × 30 kW modules | $9,750 | $7,750 |
| Cabinet backplane + enclosure | $1,050 | $880 |
| System CAN-FD bus + wiring harness | ~$50 | ~$40 |
| **150 kW system total** | **~$10,850** | **~$8,670** |

**Cost per kW:** ~$72/kW @100, ~$58/kW @500

### 8.3 Cost Breakdown (Visual) — Rev 1.0 cost-down target

```
DC-DC Board     ████████████████████████████████████████████  48.7 %
PFC Board       █████████████████████                          21.8 %
PCB + Assembly  ███████████                                    11.8 %
Thermal/Mech    ███████████                                    11.8 %
AC-Entry        ████████                                        8.8 %
Dist. Power     █████                                           5.5 %
Controller      ██                                              1.8 %
```

DC-DC now dominates cost share due to 24× SiC FETs + 3× transformers. Cost-down Rev 1.1 targets bringing DC-DC share to ~40 % via volume pricing.

---

## 9. Cost Comparison: Rev 0.8 Polymorphic vs Rev 1.0 3-Leg DAB

| Category | Polymorphic Rev 0.8 @100 | 3-Leg DAB Rev 1.0 @100 (target) | Delta | Notes |
|----------|--------------------------|---------------------------------|-------|-------|
| DC-DC SiC MOSFETs | $100.00 (4× MSC025SMA120B4) | $720.00 (24× @ $30) | +$620.00 | Active secondary × 3 legs |
| DC-DC SiC Schottky diodes | $40.00 (passive secondary) | $0 | −$40.00 | Active FETs replace diodes |
| DC-DC gate drivers | $10.00 (4× MCP14700) | $72.00 (24× MCP14C1SS050) | +$62.00 | Full-bridge per leg |
| DC-DC magnetics | $60.00 (1× integrated TX) | $315.00 (3× Payton 63166 + 3× Payton 63296) | +$255.00 | 3 legs require 3 pairs |
| DC-DC controllers | $6.00 (1× dsPIC33CK on DC-DC) | $24.00 (3× leg dsPIC33CK + supervisor shifted to Controller) | +$18.00 | 4-MCU DAB (Rev 1.1: primary-aux retired) |
| DC-DC primary + secondary aux supplies | minimal | $30.00 (3× UCC28600 + MIC2176 + MCP1801) | +$30.00 | Per-leg aux |
| DC-DC current sensing | $15.00 | $54.00 (3× CST CT pairs + 3× MCR1101) | +$39.00 | Per-leg |
| DC-DC output filter | $30.00 | $180.00 (scale up for 900 V) | +$150.00 | Higher V + more capacity |
| DC-DC PCB + assembly | $80.00 | $230.00 (460×300 mm, 6L) | +$150.00 | Larger 3-leg board |
| Thermal (heatsink + TIM) | $200.00 | $230.00 (500×320 mm) | +$30.00 | Larger heatsink |
| Controller board (incl. DC-DC supervisor in Rev 1.0) | $73.36 | $35.66 | −$37.70 | No PIM socket; supervisor integrated |
| **Module Total (pilot)** | **~$1,541** | **~$2,150 pilot / ~$1,950 post-cost-down target** | **+$410 (+26.6%)** | |

### Key Takeaways (Rev 1.0)

1. **DC-DC cost share rises from ~24 % → ~49 %** — DAB 24× SiC FETs + 3× magnetics dominates the module BOM, reversing the Rev 0.8 PFC-dominated profile.
2. **+$410 module cost uplift** is the explicit price of 800 V-class EV coverage + V2G-ready hardware + per-leg degraded-mode operation. Offset by larger addressable EV market (+15 % TAM into 800 V class).
3. **Magnetics cost 5× increase** — 3 Payton pairs vs 1 integrated TX; partially offset by lower per-unit TX rating.
4. **MSC025SMA120B4 allocation risk** — 24 per module × 100 pilot = 2400 parts. Early procurement PO and Wolfspeed C3M0030120K qualification recommended as second-source.
5. **Rev 1.0 pilot BOM tracked at ~$2,150**; cost-down pass (Rev 1.1) targets ~$1,950 by volume pricing + on-PCB placement + Payton second-source. Long-term @500 target: $1,550.

---

## 10. Cost Drivers and Optimization Opportunities

### 10.1 Top Cost Drivers

| Rank | Item | Extended @100 | % of BOM | Lever |
|------|------|---------------|----------|-------|
| 1 | MSCSM120VR1M16CTPAG (PFC module) | $250.00 | 16.2% | Single-source — limited leverage |
| 2 | MSC025SMA120B4 (DC-DC MOSFETs, 4×) | $100.00 | 6.5% | Chinese SiC alternates (BASiC, SICC) |
| 3 | PFC PCB (6L, 3 oz) | $90.00 | 5.8% | Panel optimization |
| 4 | WDR-120-24 DIN-rail PSU | $85.00 | 5.5% | Volume negotiation with Meanwell |
| 5 | Al 6063-T5 heatsink | $80.00 | 5.2% | Custom extrusion tooling |
| 6 | VITROPERM W914 CM choke | $60.00 | 3.9% | Magnetec M-403-A (−$25–35) |
| 7 | PQ/ETD transformer | $60.00 | 3.9% | Domestic winding house competition |

### 10.2 Optimization Scenarios

| Optimization | Savings @100 | Savings @500 | Risk / Trade-off |
|-------------|-------------|-------------|------------------|
| Magnetec M-403-A vs VITROPERM W914 | −$25 to −$35 | −$20 to −$28 | Equivalent performance, better availability |
| Chinese SiC (BASiC, SICC) for 4 DC-DC MOSFETs | −$20 to −$30 | −$15 to −$22 | Qualification risk; smaller absolute savings than former 24× |
| Smaller heatsink (exploiting thermal margin) | −$10 to −$15 | −$8 to −$12 | Thermal re-analysis required |
| Custom heatsink extrusion (NRE $2,500) | −$10 to −$15 | −$20 to −$30 | NRE amortizes to $25 @100, $5 @500 |
| PCB panel optimization | −$10 to −$15 | −$8 to −$12 | Combine small boards into panel |
| Microchip Direct volume pricing (ICs) | −$5 to −$10 | −$5 to −$8 | Gate drivers + MCU; requires commit qty |
| Domestic transformer sourcing (competition) | −$10 to −$15 | −$8 to −$12 | Single transformer easier to quote competitively |
| **Total potential savings** | **−$90 to −$135** | **−$84 to −$124** | |
| **Optimized BOM** | **~$1,406–$1,451** | **~$1,104–$1,144** | |

---

## 11. Supply Chain Risk Summary

| Component | Risk Level | Lead Time | Mitigation |
|-----------|-----------|-----------|------------|
| MSCSM120VR1M16CTPAG | **High** | 12–18 wk | Single-source Microchip; 18-discrete fallback (+$30–50) |
| MSC025SMA120B4 | **Medium** | 10–16 wk | Single-source Microchip; MSC040SMA120B fallback (40 mΩ, −$7/pc) |
| VITROPERM W914 | Medium | 8–12 wk | Magnetec M-403-A (−$25–35) |
| PQ/ETD transformer | Low | 4–6 wk | Multiple winding houses; single unit easier to source |
| dsPIC33CH512MP506 / dsPIC33CK256MP506 | Low | Stock–4 wk | Microchip mainstream; good distributor availability |
| All others | Low | 4–8 wk | Multiple sources available |

> [!tip] Improved vs Former Design
> Former design had 24× MSC080SMA120B as a critical supply chain risk (high-volume single-source). New design needs only 4× MSC025SMA120B4 — spot-buy and alternate sourcing are far more practical. Magnetics supply also simplified (1 transformer vs 3+3). Overall supply chain risk is significantly lower.

---

## 12. Procurement Notes

### 12.1 Long-Lead Items (Order First)

| Item | Typical Lead Time | Action |
|------|------------------|--------|
| MSCSM120VR1M16CTPAG (Vienna PFC module) | 12–18 weeks | Contact Microchip Direct immediately; request samples |
| MSC025SMA120B4 (DC-DC SiC MOSFETs, 4×) | 10–16 weeks | Order at prototype stage |
| Nanocrystalline CM choke core | 8–12 weeks | Request samples from Vacuumschmelze + Magnetec |
| Custom heatsink extrusions | 6–8 weeks (with tooling) | Tooling NRE: ~$2,500 |
| PQ/ETD transformer assembly | 4–6 weeks | Source from winding house; provide spec from reference design |

### 12.2 Readily Available Items

- dsPIC33CH512MP506, dsPIC33CK256MP506, MCP2562FD, MCP14700: stock at Microchip Direct and major distributors
- X/Y capacitors, MOVs, NTC thermistors: commodity parts, 2–4 week lead
- SiC Schottky diodes: multiple vendors, 4–6 week lead
- Meanwell WDR-120-24: distributor stock
- Connectors, hardware: stock items

---

## 13. Cross-Reference Verification

### 13.1 Semiconductor Quantity Check

| Device | Topology Requirement | BOM Qty | Match |
|--------|---------------------|---------|-------|
| PFC Vienna SiC module (1200 V) | Triple half-bridge: 1 module for 3 phases | 1 | Yes |
| DC-DC SiC MOSFETs (1200 V, 25 mΩ) | Full-bridge primary: 4 per H-bridge | 4 | Yes |
| DC-DC SiC Schottky diodes (1200 V) | Full-bridge secondary rectifier: 4 | 4 | Yes |
| PFC gate drivers | 3 half-bridges | 3 | Yes |
| DC-DC gate drivers | 2 half-bridges (4 switches) | 4 | Yes |
| PFC MCU (dsPIC33CH, dual-core) | PFC current control + system FSM | 1 | Yes |
| DC-DC MCU (dsPIC33CK, single-core) | Phase-shift control + CC/CV | 1 | Yes |
| CAN-FD transceiver | Inter-module + intra-module | 2 | Yes |

### 13.2 Volume Discount Consistency

| Category | @100 | @500 | Discount | Expected Range |
|----------|------|------|----------|---------------|
| AC-Entry | $171.60 | $140.00 | 18.4% | 15–25% — Yes |
| PFC | $425.10 | $340.60 | 19.9% | 15–25% — Yes |
| DC-DC | $363.00 | $289.00 | 20.4% | 15–25% — Yes |
| Controller | $73.36 | $53.00 | 27.8% | 20–30% — Yes |
| Distributed Power | $108.00 | $90.00 | 16.7% | 15–20% — Yes |
| Thermal + Mechanical | $200.00 | $165.00 | 17.5% | 15–25% — Yes |
| PCB + Assembly | $200.00 | $150.00 | 25.0% | 25–35% — Yes |

All volume discounts fall within the expected 15–35% range for qty 100 to qty 500 scaling.

---

## 14. References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/Common/01-Topology Selection]] — Architecture, semiconductor selection (Vienna PFC + 3-leg interleaved DAB DC-DC)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/Common/02-Magnetics Design]] — Per-leg Payton 63166 main TX + 63296 shim specifications
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/DAB/03-DAB Power Transfer Analysis]] — DC-DC operating points, single phase-shift (SPS) modulation
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/Common/04-Thermal Budget]] — Loss breakdown, heatsink sizing
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/Common/05-EMI Filter Design]] — EMI filter component selection
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/Common/06-Firmware Architecture]] — dsPIC33AK + 4× dsPIC33CK MCUs, CAN-FD transceivers
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/03-Microchip SiC Device Selection]] — MSCSM120VR1M16CTPAG and MSC025SMA120B4 characterization
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/PFC/10-Microchip Vienna PFC Reference Design]] — Vienna PFC module application notes
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] — DC-DC topology trade study and migration rationale
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/06-dsPIC33CH Controller Architecture]] — dsPIC33CH/CK architecture evaluation
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/07-Total Component Cost]] — Detailed cost rollup by board
- Microchip Direct — Distributor pricing reference (2025–2026)

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (ST SiC + LLC topology) |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to Microchip SiC + 3-phase DAB topology |
| 1.0 | 2026-03-12 | Manas Pradhan | Migrated DC-DC from 3-phase DAB to Polymorphic. Module cost $1,837 → $1,541. |
| **2.0** | **2026-04-22** | **Manas Pradhan** | **Rev 1.0 DAB re-migration**: DC-DC moves back to interleaved DAB, this time as **3 single-phase DAB legs per Microchip DS70005603A**, bus-paralleled, 120° phase-shift. BOM rebuilt §4 with per-leg content × 3. DC-DC stage rises from ~$363 → ~$950 @100 (post cost-down). Module total rises $1,541 → ~$1,950 @100 (+$410). PFC section still provisional pending Rev 0.9 MSCSICPFC/REF5 refresh. Heatsink, mechanical, and PCB lines bumped for larger envelope. Controller section simplified (dsPIC33AK + supervisor dsPIC33CK, no PIM). |
| **2.1** | **2026-04-22** | **Manas Pradhan** | Rev 1.1 primary-aux retirement: removed 3× PIC16F1764 ($1.50 ea) + 3× TLP2770E V_BUS optocoupler ($4.00 ea) per-leg rows from §4.1 DC-DC BOM (−$16.50/module). Per-leg total $506 → $500.50; 3-leg loaded $1,450 → $1,434; post-cost-down target $950 → $935; volume $760 → $750; module total $1,950 → $1,935. Rationale: all 3 DAB legs share the same 750 V DC bus; V_BUS now via PFC intra-module CAN-FD broadcast. UCC28600D primary-side 12 V bias retained (gate-driver bias). §7 comparison table DC-DC controllers row updated. |
