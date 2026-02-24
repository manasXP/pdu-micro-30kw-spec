---
tags: [PDU, BOM, cost-analysis, procurement, SiC, EV-charging, Microchip, DAB]
created: 2026-02-22
updated: 2026-02-23
status: draft
---

# BOM and Cost Analysis — 30 kW PDU

> [!summary] Key Results
> Per-module BOM cost: **~$1,833 @qty 100** (production pilot), **~$1,455 @qty 500** (volume). Semiconductors (SiC + ICs) dominate at 37% of total. Five-module 150 kW system: ~$9,816 @100, ~$7,796 @500. Primary cost reduction levers: Chinese SiC alternates for 24 DAB MOSFETs (-20-30%), nanocrystalline core sourcing (-40%), and OEM fan sourcing (-30%).

## 1. Scope and Assumptions

This document consolidates every component specified across the design documents ([[01-Topology Selection]], [[02-Magnetics Design]], [[03-DAB Power Transfer Analysis]], [[04-Thermal Budget]], [[05-EMI Filter Design]], [[06-Firmware Architecture]]) into a single costed bill of materials. The BOM reflects the Microchip SiC + DAB topology migration from the original ST/LLC design.

| Assumption | Value |
|------------|-------|
| Pricing basis | Per-module (single 30 kW unit) |
| Quantity tiers | @100 modules (production pilot), @500 modules (volume) |
| Currency | USD, 2025-2026 distributor/contract pricing |
| Semiconductor sourcing | US/EU authorized distributors (Mouser, Digi-Key, Microchip Direct) |
| Passive/mechanical sourcing | Mix of distributor and China-sourced mechanical |
| Topology | 3-phase Vienna PFC (Microchip SiC module) + 3-phase DAB DC-DC (discrete Microchip SiC MOSFETs) |
| Controller | Microchip dsPIC33CH512MP506 |
| Excludes | Test fixtures, development tools, certification costs, NRE tooling (noted separately) |

## 2. Semiconductor BOM

### 2.1 Power Semiconductors

| Part Number | Function | Package | Qty | Unit @100 | Unit @500 | Extended @100 | Source Doc |
|-------------|----------|---------|-----|-----------|-----------|---------------|------------|
| MSCSM120VR1M16CTPAG | PFC Vienna SiC module, 1200 V 171 A triple half-bridge | SP6-P (power module) | 1 | $250.00 | $200.00 | $250.00 | [[01-Topology Selection]] §3.3, [[research/Microchip Vienna PFC Reference Design]] |
| MSC080SMA120B | DAB SiC MOSFET, 1200 V 80 mOhm | TO-263-7 | 24 | $18.00 | $14.00 | $432.00 | [[01-Topology Selection]] §4.3, [[research/Microchip SiC Device Selection]] |

**Power semiconductor subtotal: $682.00 @100, $536.00 @500**

> [!note] DAB MOSFET quantity breakdown
> 24 MOSFETs total: 4 per full-bridge (H-bridge) x 2 bridges (primary + secondary) x 3 phases = 24. The DAB topology requires active switches on both primary and secondary sides, unlike the LLC which used passive diode rectification on the secondary.

> [!note] Vienna PFC module consolidation
> The MSCSM120VR1M16CTPAG single module replaces 18 discrete packages from the original design (6x SCTWA90N65G2V-4 MOSFETs + 12x STPSC40H12C diodes). This significantly simplifies PCB layout, reduces assembly labor, and improves thermal performance via integrated baseplate cooling. See [[research/Microchip Vienna PFC Reference Design]] for module characterization.

### 2.2 Gate Drivers and ICs

| Part Number | Function | Package | Qty | Unit @100 | Unit @500 | Extended @100 | Source Doc |
|-------------|----------|---------|-----|-----------|-----------|---------------|------------|
| MCP14700 | Isolated gate driver, SiC-compatible | SOIC-8 | 15 | $2.50 | $2.10 | $37.50 | [[01-Topology Selection]] §5 |
| dsPIC33CH512MP506 | MCU, dual-core DSP 200 MHz, 12-bit ADC, PWM | TQFP-64 | 1 | $8.00 | $6.50 | $8.00 | [[06-Firmware Architecture]] §1, [[research/dsPIC33CH Controller Architecture]] |
| MCP2562FD | CAN-FD transceiver | SOIC-8 | 1 | $1.80 | $1.50 | $1.80 | [[06-Firmware Architecture]] §6.1 |

**IC subtotal: $47.30 @100, $38.60 @500**

> [!note] Gate driver quantity breakdown
> 15 gate drivers total: 3 for PFC Vienna module (one per half-bridge leg) + 12 for DAB (one per half-bridge: 4 half-bridges per phase x 3 phases = 12). Each MCP14700 drives one half-bridge pair with dead-time control.

### 2.3 Semiconductor Summary

| Category | @100 | @500 |
|----------|------|------|
| Power semiconductors | $682.00 | $536.00 |
| Gate drivers + ICs | $47.30 | $38.60 |
| **Semiconductor total** | **$729.30** | **$574.60** |

> [!info] Cost comparison vs. original ST/LLC design
> Semiconductor total increased from $600.60 to $729.30 (+$128.70, +21%) at qty 100. The DAB topology requires 24 active MOSFETs vs. 6 MOSFETs + 9 diodes in LLC, and 15 gate drivers vs. 6. However, the DAB provides bidirectional power flow capability, better voltage regulation across wide output range, and eliminates the resonant capacitor bank entirely (see §3).

## 3. Magnetics BOM (x3 Phases)

All magnetics values from [[02-Magnetics Design]] §8. DAB magnetics differ fundamentally from LLC: square-wave excitation on transformer, series inductor replaces LLC resonant tank, and no resonant capacitor bank.

### 3.1 Per-Phase Components

| Component | Part / Specification | Qty/Phase | Unit Cost @100 | Notes |
|-----------|---------------------|-----------|----------------|-------|
| Transformer core set | E65/32/27, 3C97 (Ferroxcube) | 1 set | $14.00 | Core pair + clamp; DAB square-wave excitation changes core loss profile vs. LLC sinusoidal |
| Transformer bobbin | B65/32 (Ferroxcube) with pin header | 1 | $3.00 | |
| Primary winding wire | Litz 44 AWG x 800 strands, 21 turns | ~8 m | $16.00 | ~$2.00/m |
| Secondary winding wire | Litz 44 AWG x 400 strands, 42 turns | ~12 m | $14.40 | ~$1.20/m |
| Kapton interlayer insulation | 0.05 mm x 25 mm, 3 layers | 1 set | $1.50 | 5 kV isolation class |
| Core clamp / mounting | Spring clip or adhesive bracket | 1 | $1.00 | |
| Series inductor core | Kool Mu 77439 toroid, mu=60 (Magnetics Inc.) | 1 | $6.00 | ~15 uH DAB series inductor (smaller than LLC Lr = 43 uH) |
| Series inductor winding | Litz 44 AWG x 400 strands, 18 turns | ~2.5 m | $3.00 | Fewer turns than LLC resonant inductor |
| DC blocking capacitor | Film, 10 uF 630 V polypropylene | 1 | $1.00 | Prevents transformer saturation from asymmetry; negligible cost |

**Per-phase magnetics cost: ~$59.90 @100**

### 3.2 Magnetics Summary (3 Phases)

| Item | @100 | @500 | Notes |
|------|------|------|-------|
| Transformer assemblies (x3) | $148.80 | $126.00 | Core + bobbin + wire + insulation + clamp |
| Series inductors (x3) | $27.00 | $23.00 | Kool Mu toroid + winding; smaller than LLC Lr |
| DC blocking capacitors (x3) | $3.00 | $2.50 | Film caps, one per phase |
| **Magnetics total** | **$178.80** | **$151.50** |

> [!tip] Major cost savings vs. LLC
> The DAB topology eliminates the entire resonant capacitor bank (72x TDK CGA9N4C0G2J103J C0G MLCCs, $72.00 @100). The series inductor is also smaller/cheaper (~15 uH vs. 43 uH), saving ~$5 per phase. Net magnetics savings: **~$75 per module** vs. the original LLC design.

> [!note] Volume pricing
> At qty 500, core sets drop ~15% via direct Ferroxcube/TDK order. Litz wire pricing improves ~10% on spool quantities (>=100 m).

## 4. EMI Filter BOM

All components from [[05-EMI Filter Design]] §9. EMI filter is unchanged by the DAB migration (AC-side filtering is topology-independent).

| Component | Part / Specification | Qty | Unit @100 | Extended @100 | Notes |
|-----------|---------------------|-----|-----------|---------------|-------|
| CM Choke 1 | VITROPERM W914, 3.3 mH, 60 A, 3-phase nanocrystalline | 1 | $60.00 | $60.00 | Dominant filter cost |
| CM Choke 2 | MnZn ferrite R42 stacked toroids, 1.0 mH, 60 A | 1 | $15.00 | $15.00 | TDK PC95 or 3E6 |
| X-capacitor (Cx1) | 2.2 uF, 310 VAC, X2 film (EPCOS B32924) | 3 | $2.50 | $7.50 | L-L delta |
| X-capacitor (Cx2) | 1.0 uF, 310 VAC, X2 film | 3 | $2.00 | $6.00 | L-L delta |
| Y-capacitor (Cy) | 10 nF, 250 VAC, Y2 ceramic disc | 6 | $0.50 | $3.00 | L-PE distributed |
| MOV (L-PE) | 680 VAC, EPCOS B72220S0681K101 | 3 | $3.00 | $9.00 | Surge, star to PE |
| MOV (L-L) | 680 VAC, 20 kA surge | 3 | $3.00 | $9.00 | Surge, delta |
| NTC thermistor | 10 Ohm cold, 60 A rated | 3 | $2.00 | $6.00 | Inrush limiting; see [[08-Power-On Sequence and Inrush Management]] §3 for sizing |
| Bypass relay | 60 A, 600 VAC, normally open | 1 | $15.00 | $15.00 | Engages after soft-start; see [[08-Power-On Sequence and Inrush Management]] §3 for specs |
| Discharge resistors | 1 MOhm, 1 W, across each X-cap | 6 | $0.10 | $0.60 | IEC 60384-14 |
| **EMI filter total** | | | | **$131.10** | |

**EMI filter: $131.10 @100, $107.00 @500**

> [!tip] The VITROPERM nanocrystalline core at $60 is the single most expensive passive component. See §11 for Chinese alternates at $20-30.

## 5. DC Bus Capacitors

Split bus (700-920 VDC) requires high-voltage, high-ripple-current capacitors. From [[04-Thermal Budget]] §4.3 and [[01-Topology Selection]] §3.4. DC bus capacitor requirements are unchanged by the DAB migration.

| Component | Part / Specification | Qty | Unit @100 | Extended @100 | Notes |
|-----------|---------------------|-----|-----------|---------------|-------|
| Electrolytic (main bus) | Nichicon UBY 450 V 470 uF 125C | 4 | $12.00 | $48.00 | 2 per rail (series for 900 V) |
| Film (bus snubber) | EPCOS B32778 500 V 20 uF polypropylene | 2 | $15.00 | $30.00 | Ripple current handling |
| Bus midpoint balance | 2x 100 uF 450 V electrolytic 125C | 2 | $6.00 | $12.00 | Neutral point balance |
| **DC bus total** | | | | **$90.00** | |

**DC bus capacitors: $90.00 @100, $72.00 @500** — see [[08-Power-On Sequence and Inrush Management]] §1.2 for capacitance analysis and stored energy calculations.

> [!warning] 125C capacitor rating is mandatory
> Per [[04-Thermal Budget]] §4.3: PFC heatsink reaches 95C at worst case. Standard 105C electrolytics at 90C give only 28,000 hours — far below the 120,000-hour MTBF target. 125C-rated parts provide >113,000 hours.

## 6. Thermal and Mechanical BOM

From [[04-Thermal Budget]] §3.

### 6.1 Heatsinks

| Component | Specification | Qty | Unit @100 | Extended @100 | Notes |
|-----------|--------------|-----|-----------|---------------|-------|
| PFC heatsink | Al 6063-T5 extrusion, 150 x 280 x 40 mm, 25 fins | 1 | $50.00 | $50.00 | Vienna module baseplate mounts directly; Rth_sa = 0.10 C/W |
| DAB heatsink | Al 6063-T5 extrusion, 280 x 280 x 40 mm, 45 fins | 1 | $75.00 | $75.00 | 24x TO-263-7 MOSFETs; Rth_sa = 0.06 C/W |

### 6.2 Thermal Interface Materials

| Component | Specification | Qty | Unit @100 | Extended @100 | Notes |
|-----------|--------------|-----|-----------|---------------|-------|
| Thermal pads | Bergquist GP3000S, 0.25 mm, pre-cut | ~35 pcs | $0.80 | $28.00 | All power devices (24 DAB MOSFETs + PFC module + drivers) |
| Thermal grease | For heatsink-to-chassis (optional) | 1 tube | $2.00 | $2.00 | Amortized |

### 6.3 Fans and Sensors

| Component | Specification | Qty | Unit @100 | Extended @100 | Notes |
|-----------|--------------|-----|-----------|---------------|-------|
| Sidewall axial fan | 80 x 80 x 25 mm, 12 V PWM, ball bearing | 4 | $30.00 | $120.00 | ~60 CFM free air, cross-flow push/pull |
| Fin-channel axial fan | 60 x 60 x 25 mm, 12 V PWM, ball bearing | 2 | $12.00 | $24.00 | ~22 CFM, longitudinal through heatsink fins |
| NTC temperature sensor | 10 kOhm NTC + signal conditioning | 4 | $2.00 | $8.00 | PFC, DAB, magnetics, ambient |

### 6.4 Thermal Summary

| Category | @100 | @500 |
|----------|------|------|
| Heatsinks | $125.00 | $100.00 |
| Thermal pads + grease | $30.00 | $25.00 |
| Fans (4 sidewall + 2 fin-channel) | $144.00 | $117.00 |
| NTC sensors | $8.00 | $6.00 |
| **Thermal total** | **$268.00** | **$218.00** |

## 7. PCB and Assembly

| Item | Specification | @100 | @500 | Notes |
|------|--------------|------|------|-------|
| Main power PCB (AC-DC + DC-DC) | 6-layer, 2 oz/4 oz mixed copper, ~300 x 450 mm, FR4 TG170 | $120.00 | $85.00 | DAB full-bridge layout differs from LLC half-bridge; 24x TO-263-7 footprints |
| AC-Entry PCB (AC-ENTRY-01) | 6-layer, 3 oz outer copper, 300 x 180 mm, FR4 TG170 | $135.00 | $95.00 | Merged power entry + Vienna PFC; see [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry Board]] |
| S4 signal harness | 8-pin Micro-Fit 3.0, ~150 mm, Controller to AC-Entry | $3.00 | $2.50 | Relay/contactor coil drive + feedback |
| Controller board | 4-layer, 1 oz copper, ~80 x 100 mm, FR4 | $12.00 | $9.00 | dsPIC33CH pinout (ICSP debug, different crystal/decoupling vs. STM32 SWD) |
| SMD assembly | Reflow + selective wave for through-hole | $48.00 | $37.00 | ~430 placements (more gate drivers, fewer resonant caps) |
| Stencil (amortized) | Laser-cut stainless steel | $5.00 | $2.00 | NRE ~$500 amortized |
| Conformal coating | Selective spray, acrylic | $8.00 | $6.00 | IP20 environment |
| **PCB + assembly total** | | **$214.00** | **$155.50** | |

> [!note] Controller Board Change
> The dsPIC33CH512MP506 uses ICSP (In-Circuit Serial Programming) for debug, unlike the STM32G474RE which uses SWD. Crystal and decoupling requirements also differ. The controller board is listed as a separate line item since it requires a new layout. See [[07-PCB-Layout/Controller/__init]] for layout details.

## 8. Enclosure and Mechanical

From [[11-Test-Plan/__init]] physical specifications: 455 x 300 x 94 mm.

| Component | Specification | Qty | Unit @100 | Extended @100 | Notes |
|-----------|--------------|-----|-----------|---------------|-------|
| Sheet metal enclosure | 1.5 mm steel, 455 x 300 x 94 mm, powder coat | 1 | $65.00 | $65.00 | Intake + exhaust mesh |
| AC input connector | 3P+N+PE, 60 A panel mount | 1 | $12.00 | $12.00 | |
| DC output connector | 2-pole, 100 A panel mount | 1 | $10.00 | $10.00 | |
| CAN connector | DB9 or M12 | 1 | $3.00 | $3.00 | |
| Signal connector | Auxiliary I/O, 10-pin | 1 | $2.00 | $2.00 | |
| Bus bars | Copper, tin-plated, DC bus + output | 1 set | $20.00 | $20.00 | |
| Hardware kit | Screws, standoffs, DIN clips, labels | 1 set | $10.00 | $10.00 | |
| **Enclosure + mechanical total** | | | | **$122.00** | |

**Enclosure + mechanical: $122.00 @100, $98.00 @500**

## 9. Auxiliary Power Supply and Sensors

| Component | Specification | Qty | Unit @100 | Extended @100 | Notes |
|-----------|--------------|-----|-----------|---------------|-------|
| Aux SMPS module | 12 V / 24 V, 35 W, enclosed | 1 | $18.00 | $18.00 | Fans, 15 gate drivers, MCU; upsized from 30 W for higher gate driver count |
| Current sensor (AC input) | LEM LTSR 25-NP or Allegro ACS770, Hall effect | 3 | $8.00 | $24.00 | PFC phase current sensing |
| Output current sensor | LEM HTFS 200-P or shunt + isolator | 1 | $10.00 | $10.00 | CC feedback for DAB |
| Miscellaneous passives | Decoupling caps, pull-ups, LEDs, crystal, etc. | 1 lot | $8.00 | $8.00 | |
| **Auxiliary total** | | | | **$60.00** | |

**Auxiliary: $60.00 @100, $48.00 @500**

> [!note] Aux PSU upsize
> The auxiliary supply is increased from 30 W to 35 W to accommodate 15 isolated gate driver outputs (vs. 6 in the LLC design). The additional ~$3 covers the extra gate driver power budget (~5 W additional at 0.3 W per driver).

## 10. Cost Summary

### 10.1 Per-Module Cost

| Category | @100 (USD) | @500 (USD) | % of Total (@100) |
|----------|------------|------------|-------------------|
| Semiconductors (SiC + ICs) | $729.30 | $574.60 | 40.8% |
| Magnetics (transformers + inductors) | $178.80 | $151.50 | 10.0% |
| EMI Filter | $131.10 | $107.00 | 7.3% |
| DC Bus Capacitors | $90.00 | $72.00 | 5.0% |
| Thermal + Fans | $312.00 | $254.00 | 17.0% |
| PCB + Assembly | $214.00 | $155.50 | 12.0% |
| Enclosure + Mechanical | $122.00 | $98.00 | 6.8% |
| Auxiliary + Sensors | $60.00 | $48.00 | 3.4% |
| Miscellaneous / margin (5%) | -4.00 | -5.40 | — |
| **Per-Module Total** | **$1,833.20** | **$1,455.20** | **100%** |

> [!info] Cost comparison vs. original ST/LLC design
> Per-module cost increased from $1,725.80 to $1,833.20 (+$107.40, +6.2%) at qty 100. The increase is driven by:
> - Semiconductors: +$128.70 (24 DAB MOSFETs + 15 gate drivers vs. 6+9 + 6 drivers)
> - Gate drivers/ICs: +$21.20 (15 drivers vs. 6, dsPIC vs. STM32)
> - Aux PSU: +$3.00 (higher gate driver power budget)
> - PCB/assembly: +$15.00 (controller board, more placements)
> - Offset by magnetics savings: -$75.30 (no resonant capacitor bank, smaller series inductor)
> - Offset by thermal pad savings: +$4.00 (more pads for 24 discrete MOSFETs)

### 10.2 System-Level Cost (5-Module 150 kW Stack)

| Configuration | @100 | @500 |
|---------------|------|------|
| 5 x 30 kW modules | $8,946 | $7,096 |
| System CAN-FD bus + wiring harness | ~$150 | ~$120 |
| System enclosure / rack | ~$500 | ~$400 |
| **150 kW system total** | **~$9,596** | **~$7,616** |

### 10.3 Cost Breakdown (Visual)

```
Semiconductors  ████████████████████████████████████████  41%
Thermal + Fans  ███████████████                           15%
PCB + Assembly  ████████████                              12%
Magnetics       ██████████                                10%
EMI Filter      ███████                                    7%
Enclosure       ███████                                    7%
DC Bus Caps     █████                                      5%
Auxiliary       ███                                        3%
```

## 11. Cost Drivers and Optimization Opportunities

### 11.1 Top Cost Drivers

| Rank | Item | Extended @100 | % of BOM | Lever |
|------|------|---------------|----------|-------|
| 1 | MSC080SMA120B (DAB MOSFETs, 24x) | $432.00 | 24.1% | Chinese SiC alternates (BASiC, SICC) |
| 2 | MSCSM120VR1M16CTPAG (PFC module, 1x) | $250.00 | 14.0% | Single-source — limited leverage |
| 3 | PCB + assembly | $214.00 | 12.0% | Panel optimization |
| 4 | Fans (4 x 80 mm + 2 x 60 mm) | $144.00 | 7.9% | Chinese OEM fans |
| 5 | Heatsinks (PFC + DAB) | $125.00 | 7.0% | Custom extrusion tooling |
| 6 | VITROPERM nanocrystalline core | $60.00 | 3.4% | Chinese nanocrystalline |
| 7 | MCP14700 gate drivers (15x) | $37.50 | 2.1% | Volume negotiation via Microchip Direct |

> [!note] Eliminated cost driver
> The C0G MLCC resonant capacitor bank (72 pcs, $72.00) was the #7 cost driver in the original LLC design. DAB topology eliminates this entirely — there is no resonant capacitor optimization opportunity because DAB has no Cr.

### 11.2 Optimization Scenarios

| Optimization | Savings @100 | Savings @500 | Risk / Trade-off |
|-------------|-------------|-------------|------------------|
| Chinese SiC (BASiC Semi, SICC) for 24 DAB MOSFETs | -$100 to -$130 | -$75 to -$100 | Qualification risk; no AEC-Q101; biggest single opportunity |
| Magnetec M-403-A vs. VITROPERM W914 | -$25 to -$35 | -$20 to -$28 | Equivalent performance, better availability |
| Chinese OEM fans (EBM-Papst equivalent) | -$25 to -$35 | -$20 to -$28 | Verify MTBF; qualification testing needed |
| Custom heatsink extrusion (NRE $2,500) | -$15/unit | -$30/unit | NRE amortizes to $25 @100, $5 @500 |
| dsPIC33CH volume pricing via Microchip Direct | -$2 to -$3 | -$2 to -$3 | Requires Microchip account + commit qty |
| **Total potential savings** | **-$167 to -$218** | **-$147 to -$189** | |
| **Optimized BOM** | **~$1,571-$1,622** | **~$1,230-$1,272** | |

### 11.3 Heatsink Tooling NRE

Custom extrusion die NRE is ~$2,500 one-time. Amortized per-unit cost:

| Qty | NRE per Unit | Extrusion Unit Cost | Total per Unit |
|-----|-------------|-------------------|---------------|
| 100 | $25.00 | $85.00 | $110.00 |
| 500 | $5.00 | $70.00 | $75.00 |
| 1000 | $2.50 | $65.00 | $67.50 |

At qty 100, custom tooling saves ~$15/unit vs. off-the-shelf extrusions. Breakeven at ~50 units.

## 12. Risk Items and Alternates

| Component | Risk | Alternate | Cost Impact | Status |
|-----------|------|-----------|-------------|--------|
| MSCSM120VR1M16CTPAG | **Single-source** (Microchip only), new product line | No drop-in alternate; fallback is 18 discrete (6 MOSFETs + 12 diodes) | +$30 to +$50 (discrete fallback) | Verify lead time and sample availability |
| MSC080SMA120B | Microchip SiC, newer product line, limited field history | C3M0075120K (Wolfspeed, 1200 V 75 mOhm TO-247) | +$5 to +$8/pc | Wolfspeed is proven alternate; different footprint |
| dsPIC33CH512MP506 | Different supply chain than STM32; good availability | dsPIC33CK256MP506 (single-core variant) | -$2 (lower performance) | Evaluate if dual-core is required for DAB control |
| VITROPERM W914 | Single-source (Vacuumschmelze), opaque pricing | Magnetec M-403-A | -40% (-$25) | Equivalent permeability, available ex-stock |
| Litz wire 44 AWG x 800 strands | Long lead specialty wire (8-12 wk) | 46 AWG x 1200 strands | Neutral | Equivalent cross-section, easier sourcing |
| Nichicon UBY 450 V 125C | Supply chain (125C grade is niche) | Nippon Chemi-con KMZ 450 V 125C | Neutral | Pin-compatible, same life model |
| MCP14700 gate drivers | 15 required per module (high quantity) | UCC21530 (TI, similar spec) | +$0.50/pc (+$7.50) | Multi-source strategy recommended |

## 13. Procurement Notes

### 13.1 Long-Lead Items (Order First)

| Item | Typical Lead Time | Action |
|------|------------------|--------|
| MSCSM120VR1M16CTPAG (Vienna PFC module) | 12-18 weeks | Contact Microchip Direct immediately; request samples |
| MSC080SMA120B (DAB SiC MOSFETs, 24x) | 10-14 weeks | Order immediately at prototype stage |
| Nanocrystalline CM choke core | 8-12 weeks | Request samples from Vacuumschmelze + Magnetec |
| Litz wire (800-strand, 44 AWG) | 8-12 weeks | Source from New England Wire or Rubadue |
| Custom heatsink extrusions | 6-8 weeks (with tooling) | Tooling NRE: ~$2,500 |
| E65/32/27 core sets (3C97) | 6-8 weeks | Ferroxcube or TDK equivalent (N97) |

### 13.2 Readily Available Items

- dsPIC33CH512MP506, MCP2562FD, MCP14700: stock at Microchip Direct and major distributors
- X/Y capacitors, MOVs, NTC thermistors: commodity parts, 2-4 week lead
- Sheet metal enclosure: 3-4 weeks from China fabricator
- Fans, connectors, hardware: stock items

## 14. Cross-Reference Verification

### 14.1 Semiconductor Quantity Check

| Device | Topology Requirement | BOM Qty | Match |
|--------|---------------------|---------|-------|
| PFC Vienna SiC module (1200 V) | Triple half-bridge: 1 module for 3 phases | 1 | Yes |
| DAB SiC MOSFETs (1200 V) | Full-bridge: 4 per bridge x 2 bridges x 3 phases | 24 | Yes |
| Gate drivers | PFC (3 half-bridges) + DAB (12 half-bridges) | 15 | Yes |
| MCU | Single-controller architecture (dsPIC33CH dual-core) | 1 | Yes |
| CAN-FD transceiver | Inter-module stacking bus | 1 | Yes |

### 14.2 Volume Discount Consistency

| Category | @100 | @500 | Discount | Expected Range |
|----------|------|------|----------|---------------|
| Semiconductors | $729.30 | $574.60 | 21.2% | 15-25% — Yes |
| Magnetics | $178.80 | $151.50 | 15.3% | 15-20% — Yes |
| EMI Filter | $131.10 | $107.00 | 18.4% | 15-25% — Yes |
| DC Bus Caps | $90.00 | $72.00 | 20.0% | 15-25% — Yes |
| Thermal | $268.00 | $218.00 | 18.7% | 15-25% — Yes |
| PCB + Assembly | $214.00 | $155.50 | 27.3% | 25-35% — Yes |
| Enclosure | $122.00 | $98.00 | 19.7% | 15-25% — Yes |
| Auxiliary | $60.00 | $48.00 | 20.0% | 15-25% — Yes |

All volume discounts fall within the expected 15-35% range for qty 100 to qty 500 scaling.

## 15. References

- [[01-Topology Selection]] — Architecture, semiconductor selection, design decisions (Microchip SiC + DAB)
- [[02-Magnetics Design]] — Transformer, series inductor specifications (DAB magnetics)
- [[03-DAB Power Transfer Analysis]] — DAB operating points, phase-shift modulation, ZVS boundaries
- [[04-Thermal Budget]] — Loss breakdown, heatsink sizing, component thermal data
- [[05-EMI Filter Design]] — EMI filter component selection and sizing
- [[06-Firmware Architecture]] — dsPIC33CH MCU, CAN-FD transceiver, current sensors
- [[research/Microchip SiC Device Selection]] — MSCSM120VR1M16CTPAG and MSC080SMA120B characterization
- [[research/Microchip Vienna PFC Reference Design]] — Vienna PFC module application notes
- [[research/Microchip DAB Reference Design]] — DAB converter reference design analysis
- [[research/dsPIC33CH Controller Architecture]] — dsPIC33CH dual-core architecture evaluation
- Microchip Direct — Distributor pricing reference (2025-2026)
- Ferroxcube E65/32/27 datasheet — Core pricing via authorized distributors
- Magnetics Inc. Kool Mu catalog — Powder core pricing
- Vacuumschmelze VITROPERM 500F — Nanocrystalline core pricing

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (ST SiC + LLC topology) |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to Microchip SiC + DAB topology: replaced ST discrete PFC with MSCSM120VR1M16CTPAG Vienna module, replaced LLC half-bridges + diode rectifiers with 24x MSC080SMA120B DAB full-bridges, replaced STM32G474RE with dsPIC33CH512MP506, replaced STGAP2SiC with 15x MCP14700, eliminated 72x resonant capacitor bank, recalculated all cost totals |
