---
tags: [pdu-micro, research, DAB, 3-leg-interleave, topology, Microchip, SiC, trade-study]
created: 2026-03-12
updated: 2026-04-22
status: approved (Rev 1.0 verdict reversed)
aliases: [Polymorphic vs DAB, 30kW DC-DC Comparison]
---

# Polymorphic 30 kW DC-DC vs 3-Phase Interleaved DAB Comparison

> [!success] Verdict (Rev 1.0 — 2026-04-22)
> **Verdict reversed: 3-Leg Interleaved DAB re-adopted.**
>
> The original Rev 0.8 verdict (Polymorphic adopted, 800 V dropped, V2G dropped) is superseded by Rev 1.0 because of two inputs:
>
> 1. **Microchip released DS70005603A (2025)** — the 11 kW dsPIC33 DAB Demonstration Application. This is a turnkey per-leg building block (hardware + firmware + characterization) that eliminates the custom-DAB design risk that made Polymorphic attractive in Rev 0.8. Using three copies of this reference bus-paralleled and 120° phase-shifted gives us a 30 kW DAB with: (a) 800 V-class EV coverage (output to 900 V), (b) V2G-ready hardware (DAB active secondary), (c) triplen ripple cancellation on both DC bus and output, (d) degraded-mode operation (N-1 leg).
>
> 2. **The 800 V EV market is growing** — Hyundai Ioniq 5/6, Kia EV6, Porsche Taycan, Mercedes EQS, BMW i7, and more upcoming SKUs run ~700–900 V battery architectures. Locking the product at 650 V in 2026 would forfeit ~15 % of the addressable 2027+ charging market.
>
> Rev 0.8 cost savings (~$140–240/module vs custom DAB) erode in Rev 1.0 because each leg uses the turnkey DS70005603A reference — no custom firmware risk and no custom 3-phase magnetics design. The Rev 1.0 3-leg interleaved DAB is **~$410/module more expensive than Polymorphic** but now **turnkey** — buys 800 V coverage, V2G-ready hardware, and N-1 degraded mode at a manageable incremental cost.
>
> V2G: still firmware-disabled (hardware-capable), matching Rev 0.8 product-scope framing. PFC (Vienna per MSCSICPFC/REF5) unchanged — bidirectional V2G would require its own PFC rework as a future SKU.
>
> > **This supersedes the Rev 0.8 verdict below.** The original analysis is retained for historical context; the §15 summary table is re-reviewed through the Rev 1.0 lens in §17 at the end of this document.

> [!tip] Verdict (Rev 0.8 — superseded 2026-04-22)
> **Design B (Polymorphic DC-DC) is adopted for PDU-Micro.** The 650 V output ceiling is an accepted trade-off — the output specification is narrowed to **150–650 VDC** (400V-class EVs). This covers the majority of the current EV fleet (Model 3/Y, ID.3/4, Leaf, Bolt, etc.) and the dominant fast-charging demand. The benefits — lower cost (~$400–500 vs ~$642 for the DC-DC stage), faster time-to-market (turnkey vendor reference), lower firmware risk (single-core dsPIC33CK), and superior power density (7.2 kW/L) — outweigh the loss of 800V-class coverage and V2G capability. V2G is dropped from the product scope.

---

## 1. Introduction

Both designs target 30 kW isolated DC-DC conversion for EV fast charging, and both use Microchip SiC semiconductors and dsPIC digital control. They represent fundamentally different topology choices:

| | Design A — PDU-Micro | Design B — Polymorphic Reference |
|---|---|---|
| Document | This project | DS00005741A (12/2024) |
| Topology | 3-phase interleaved DAB | Asymmetric dual full-bridge |
| Secondary rectification | Active (SiC MOSFETs) | Passive (SiC Schottky diodes) |
| Controller | dsPIC33CH512MP506 (dual-core) | dsPIC33CK256MP506 (single-core) |
| Status | Custom design, in development | Vendor reference design, available |

This note evaluates whether the Polymorphic reference design could replace or inform the PDU-Micro DC-DC stage.

---

## 2. Topology & Architecture

### Design A — 3-Phase Interleaved DAB

Three identical DAB full-bridge phases, each rated at 10 kW, phase-shifted 120° apart. Both primary and secondary use active SiC MOSFET H-bridges. Power transfer is controlled by phase-shift angle between primary and secondary bridges. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/DAB/03-DAB Power Transfer Analysis]] for detailed analysis.

### Design B — Asymmetric Dual Full-Bridge

A single-stage converter with an active full-bridge primary and a **diode-rectified** secondary using SiC Schottky barrier diodes. The schematic shows an asymmetric topology with an active output snubber circuit. PWM duty-cycle modulation controls power transfer rather than phase-shift.

**Key architectural difference:** Design B's diode secondary means power can only flow from input to output — the converter is inherently **unidirectional**.

---

## 3. Voltage & Current Ranges

| Parameter | Design A (PDU-Micro) | Design B (Polymorphic) |
|-----------|---------------------|----------------------|
| Input voltage | 650–920 VDC (from Vienna PFC) | 650–750 VDC |
| Output voltage | **150–1000 VDC** | **150–650 VDC** |
| Max output current | 100 A (30 kW / 300 V) | 60 A |
| Power | 30 kW constant-power | 30 kW peak |

> [!warning] Accepted Limitation — 650 V Output Ceiling
> Design B's 650 V output maximum excludes 800 V-class EVs (Hyundai Ioniq 5/6, Kia EV6, Porsche Taycan, Mercedes EQS, BMW i7). This is an **accepted trade-off** for Rev 0.8: the PDU-Micro output spec is narrowed to **150–650 VDC**, targeting 400V-class EVs which represent the vast majority of the installed fleet and charging sessions. An 800V-class product variant using the 3-phase DAB (Design A) can be developed as a future SKU if market demand warrants.

Design A's active bus voltage adjustment (PFC outputs 650–920 V depending on requested output voltage) keeps the DAB voltage ratio near unity across the full range. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] for the bus voltage strategy.

---

## 4. Semiconductor Devices

| Parameter | Design A | Design B |
|-----------|----------|----------|
| Primary MOSFETs | 24× MSC080SMA120B (80 mΩ, 31 A, TO-263-7) | 4× MSC025SMA120B4 (25 mΩ, 103 A, TO-263-7) |
| Secondary switches | 24× MSC080SMA120B (same as primary) | SiC Schottky diodes (MSC050SDA120BCT + MSC010SDA120B) |
| Total active switches | 48 MOSFETs | 4 MOSFETs + diodes |
| Rds(on) budget | 8 × 80 mΩ = 640 mΩ per phase | 4 × 25 mΩ = 100 mΩ total |
| Gate drive channels | 12 (4 per phase × 3 phases) | 4 |

Design B uses far fewer but lower-Rds(on) MOSFETs. The MSC025SMA120B4 at 25 mΩ is a premium device (likely $40–60 each at volume), but only 4 are needed. Design A's 24× MSC080SMA120B at $18 each totals $432 — see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/03-Microchip SiC Device Selection]] for device details.

The diode secondary in Design B eliminates 24 MOSFETs and 12 gate drivers at the cost of:
- Higher secondary conduction loss (diode Vf ~1.5 V vs MOSFET Rds(on) drop)
- No bidirectional capability                                                                                   
- No active secondary control

---

## 5. Magnetics

| Parameter | Design A | Design B |
|-----------|----------|----------|
| Transformers | 3× E65/32/27 (3C97), 10 kW each | 1× larger transformer (30 kW) |
| Turns ratio | 1:1 (n = 1.0), Np = 20 | Asymmetric (estimated ~1:0.8 for 650 V out) |
| External inductors | 3× Kool Mu toroid, 37 µH each | Integrated leakage (no external inductor shown) |
| Total magnetics cost | ~$180 @100 | Estimated $80–120 (single transformer) |

Design A's three smaller transformers are individually more manageable for winding and thermal dissipation. The 120° interleaving cancels triplen harmonics in the DC bus capacitor current, reducing capacitor stress. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/02-Magnetics Design]] for detailed transformer and inductor specifications.

Design B's single transformer handles the full 30 kW, requiring a larger core but simpler assembly (one transformer vs three + three inductors).

---

## 6. Switching Frequency & Modulation

| Parameter | Design A | Design B |
|-----------|----------|----------|
| Switching frequency | 100 kHz (fixed) | 140 kHz (fixed) |
| Modulation | Single-Phase-Shift (SPS) | Pulse-Width Modulation (PWM) |
| Soft switching | ZVS via phase-shift control | Partial ZVS + active snubber |
| Future modulation | DPS/TPS for extended ZVS range | N/A (topology-limited) |

Design B's higher 140 kHz frequency enables smaller passives (contributing to 7.2 kW/L density) but increases switching losses. The active output snubber mitigates secondary diode reverse-recovery and ringing.

Design A's SPS modulation at 100 kHz provides a wider controllability range and natural ZVS across most operating points. The lower frequency reduces core loss and allows use of standard ferrite grades.

---

## 7. Efficiency

### Design A (from [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/DAB/03-DAB Power Transfer Analysis]])

| V_out (V) | System η (%) |
|-----------|-------------|
| 300 | 98.1 |
| 400 | 98.4 |
| 600 | 98.6 |
| 800 | **98.7** |
| 1000 | 98.7 |

Peak: **~98.7%** at 800–1000 V. Efficiency >97% across the entire 300–1000 V range.

### Design B (from DS00005741A efficiency contour map)

| Region | η (%) |
|--------|-------|
| Peak (350 V, 35 A) | **98.5** |
| 650 V, 45 A | ~98.0 |
| 200 V, 60 A | ~97.5 |
| Low-load (<10 A) | ~96.0 |

Peak: **98.5%** at ~350 V / 35 A (~12 kW). The contour map shows >98% efficiency across a wide island centered around 300–500 V, 20–50 A.

### Comparison

Both designs achieve >98% peak efficiency — world-class for isolated DC-DC converters. Design A's peak is slightly higher (98.7 vs 98.5%) and occurs at its most common operating point (800 V). Design B's peak occurs at moderate voltage/current where diode Vf losses are minimized relative to power throughput. Design A maintains >97% over a much wider voltage range due to active rectification and variable bus voltage.

---

## 8. Power Density

| Metric | Design A | Design B |
|--------|----------|----------|
| Rated power | 30 kW | 30 kW |
| Volume (estimated) | ~12–15 L (DAB board + magnetics + heatsink share) | 4.17 L (30 kW / 7.2 kW/L) |
| Power density | ~2.0–2.5 kW/L (DAB stage only) | **7.2 kW/L** |

> [!note]
> Design B wins decisively on power density. The 140 kHz frequency, single transformer, fewer components, and optimized PCB layout yield nearly 3× the volumetric density. However, Design A's lower density is partly structural — 3-phase interleaving and active rectification require more components but deliver wider voltage range, bidirectional capability, and fault tolerance.

---

## 9. Control Complexity

| Aspect | Design A | Design B |
|--------|----------|----------|
| Controller | dsPIC33CH512MP506 (dual-core, 200 MHz) | dsPIC33CK256MP506 (single-core, 100 MHz) |
| PWM channels needed | 12 (PG1–PG6 on slave core × 2 outputs each) | 4 |
| Control variables | Phase-shift angle (φ), future D1/D2 for DPS/TPS | Duty cycle |
| ADC channels | V_out, I_out, V_bus, 3× I_phase, 3× T_heatsink | V_out, I_out, V_in, T_heatsink |
| Firmware complexity | High (dual-core, inter-core comms, CAN-FD stack) | Moderate (single-core, straightforward PWM) |

Design A requires the dual-core dsPIC33CH to generate 12 synchronized PWM signals with precise phase relationships. The slave core handles real-time phase-shift control while the master runs the CC/CV loop and CAN-FD communications. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] and [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/09-Microchip DAB Firmware Reference]].

Design B needs only 4 PWM channels — well within the dsPIC33CK single-core capability.

---

## 10. Bidirectionality & V2G

| Capability | Design A | Design B |
|-----------|----------|----------|
| Hardware bidirectional | **Yes** — active MOSFETs on both bridges | **No** — diode secondary |
| V2G ready | Yes (firmware-enabled, no hardware change) | Impossible without secondary redesign |
| Reverse power flow | Controlled via phase-shift reversal | N/A |

> [!note] V2G Dropped (Rev 0.8)
> V2G and V2H capabilities are **dropped from the PDU-Micro product scope** as of Rev 0.8. While ISO 15118-20 mandates bidirectional capability in future standards, the current market demand for V2G in commercial DC fast chargers is minimal. Dropping V2G eliminates the need for active secondary rectification and enables the simpler, lower-cost Polymorphic topology. V2G can be revisited in a future product variant using the 3-phase DAB (Design A) if regulatory or market requirements change.

---

## 11. Cost Implications

| Cost Element | Design A | Design B (estimated) |
|-------------|----------|---------------------|
| SiC MOSFETs | $432 (24× MSC080SMA120B) | ~$200 (4× MSC025SMA120B4) |
| SiC diodes | — | ~$60–80 (Schottky rectifiers) |
| Gate drivers | $30 (12× MCP14700) | ~$10 (4 channels) |
| Magnetics | $180 (3 transformers + 3 inductors) | ~$80–120 (1 transformer) |
| Controller (PIM) | ~$17.50 (custom PIM with dsPIC33CH) | ~$15–20 (dsPIC33CK board) |
| Signal conditioning | ~$20 | ~$20 (MCP6V51 / MCP1501) |
| **DAB stage total** | **~$642** (@100, from [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/DAB/03-DAB Board]]) | **~$400–500** (estimated) |

Design B is ~$140–240 cheaper per unit at 100-piece volume. The primary savings come from fewer MOSFETs (4 vs 24) and simpler magnetics (1 vs 6 wound components). However, the cost delta narrows at higher volumes where SiC MOSFET pricing drops more steeply than diode pricing.

---

## 12. Scalability & Fault Tolerance

| Aspect | Design A | Design B |
|--------|----------|----------|
| Interleaving | 3-phase, 120° offset | Single-phase |
| Ripple cancellation | Triplen harmonics cancel at DC bus | None — full ripple at output |
| Degraded-mode operation | Can run on 2/3 phases (20 kW) if one phase faults | All-or-nothing |
| DC bus capacitor stress | Reduced by ~60% via interleaving | Full switching ripple |
| Output filter | Smaller due to interleaved ripple cancellation | Larger capacitor bank needed |

> [!info] Degraded-Mode Advantage
> In a 5-module cabinet (150 kW), if a single DAB phase faults in Design A, the module can continue at 20 kW rather than shutting down entirely. The cabinet delivers 140 kW instead of 120 kW — a meaningful availability improvement for fleet charging.

---

## 13. Risk & Maturity

| Factor | Design A | Design B |
|--------|----------|----------|
| Design status | Custom, in development | **Turnkey vendor reference** |
| Hardware available | No (Rev A prototype pending) | Yes (reference board + BOM) |
| Firmware reference | Partial (see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/09-Microchip DAB Firmware Reference]]) | Complete (application code from Microchip) |
| Vendor support | Standard Microchip FAE | Enhanced (reference design program) |
| Design risk | Higher (custom magnetics, 12-channel PWM, dual-core firmware) | **Lower (proven, characterized)** |

Design B's primary strength is **maturity and lower risk**. It ships with tested hardware, characterized efficiency data, and complete firmware — significantly reducing time-to-market. The single-core dsPIC33CK firmware is simpler than the dual-core dsPIC33CH DAB firmware, reducing firmware development risk. For a first product targeting 400V-class EVs, Design B offers the fastest path to market with the lowest engineering risk.

---

## 14. Elements Evaluated from Design B

While Design B is not suitable as a drop-in replacement, several design elements were evaluated for adoption into PDU-Micro:

| Element | Component | PDU-Micro Application | Status | Reference |
|---------|-----------|----------------------|--------|-----------|
| RC snubber + TVS | 10 Ω + 1 nF + SMBJ1100CA per MOSFET | Passive protection on 12× DAB secondary MOSFETs. RC damps ringing, TVS clamps transient overshoot (1288 V → 1100 V at V_out = 1000 V) | **Adopted** | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/DAB/03-DAB Board]] §3a, [[__Workspaces/Energy/PDU/PDU-ST/docs/07-PCB-Layout/DC-DC/02-Power Loop Analysis]] §7.3 |
| MCP6V51 op-amp | 45 V, 2 MHz, zero-drift | 3× DAB phase-current conditioning (AN2–AN4) + 3× PFC phase-current conditioning (AN0–AN2). Fills gap from CTRL-01 elimination | **Adopted** | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/DAB/03-DAB Board]] §3a, [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/PFC/02-PFC Board]] §4a, [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/06-ADC Pipeline and DMA Configuration]] §4.2 |
| MCP1501 voltage ref | 3.0 V, 0.1% precision | 1× per PIM (2 total) providing VREF+ to dsPIC33CH ADC. 0.1% vs ~1% internal bandgap — matters for CC/CV accuracy per CCS2 | **Adopted** | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/DAB/03-DAB Board]] §3a, [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/PFC/02-PFC Board]] §4a, [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/06-ADC Pipeline and DMA Configuration]] §4.2 |
| MCP3221 ext ADC | 12-bit, I²C | Supplemental slow-speed monitoring — **not needed**, DAB PIM slave core ADC is entirely unused with ample spare channels | **Declined** | — |
| Active RCD snubber | Full active snubber circuit | Overkill — Design B's diode secondary hard-switches every cycle; Design A's active secondary achieves ZVS in steady state. Passive RC + TVS is sufficient | **Declined** (adapted to passive RC + TVS) | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/DAB/03-DAB Board]] §3a |

**Cost impact:** With Polymorphic adoption, the DC-DC stage cost drops from ~$642 to ~$400–500, contributing to a per-module total of ~$1,400–1,550 @100. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/07-Total Component Cost]] for updated rollup.

---

## 15. Summary Verdict Table

| Criterion | Winner | Reasoning |
|-----------|--------|-----------|
| Output voltage range | **Design A** | 150–1000 V vs 150–650 V |
| Peak efficiency | **Tie** | 98.7% vs 98.5% — within measurement uncertainty |
| Power density | **Design B** | 7.2 kW/L vs ~2.0–2.5 kW/L |
| Bidirectionality / V2G | **Design A** | Hardware-ready vs impossible (V2G dropped from scope) |
| Component cost | **Design B** | ~$400–500 vs ~$642 |
| Control simplicity | **Design B** | 4 PWM channels vs 12; single-core vs dual-core |
| Fault tolerance | **Design A** | 2/3 phase degraded mode vs all-or-nothing |
| Ripple / EMI | **Design A** | 3-phase interleaving cancels harmonics |
| Scalability (stacking) | **Design A** | Interleaved ripple supports cleaner bus sharing |
| Time-to-market | **Design B** | Turnkey reference vs custom development |
| Firmware risk | **Design B** | Proven single-core vs custom dual-core |
| 800 V EV compatibility | **Design A** | Required for Ioniq 5/6, EV6, Taycan, EQS, etc. |

> [!success] Final Assessment (Rev 0.8)
> **Design B (Polymorphic DC-DC) is adopted for PDU-Micro.** The 650 V output limit is an accepted trade-off: the output specification is narrowed to **150–650 VDC**, targeting 400V-class EVs which dominate the current market. V2G is dropped from the product scope. The decision is driven by:
>
> 1. **Lower cost** — ~$140–240 savings per module on the DC-DC stage alone, bringing total module cost to ~$1,400–1,550
> 2. **Faster time-to-market** — turnkey Microchip reference design with proven hardware and complete firmware
> 3. **Lower firmware risk** — single-core dsPIC33CK with 4 PWM channels vs dual-core dsPIC33CH with 12 channels
> 4. **Superior power density** — 7.2 kW/L vs ~2.0–2.5 kW/L
>
> Design A (3-Phase DAB) remains a viable future SKU for 800V-class EV support if market demand warrants. The PFC stage (Vienna rectifier, MSCSM120VR1M16CTPAG) is unchanged.

---

## 16. References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/DAB/03-DAB Power Transfer Analysis]] — Design A efficiency, ZVS, and operating point analysis
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/03-Microchip SiC Device Selection]] — SiC device specifications and selection rationale
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/DAB/03-DAB Board]] — Design A DAB board BOM and component costs
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/02-Magnetics Design]] — Design A transformer and inductor specifications
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] — Original topology trade study (LLC vs DAB vs PSFB)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/08-Microchip DAB Reference Design]] — Microchip 10 kW DAB reference platform
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/09-Microchip DAB Firmware Reference]] — DAB firmware reference analysis
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/13-Architecture A Trade Study]] — Cabinet backplane architecture decision
- Microchip DS00005741A, "30 kW SiC-Based Polymorphic DC-DC Converter Reference Design," Dec 2024 *(superseded for PDU-Micro in Rev 1.0)*
- Microchip DS70005603A, "11kW dsPIC33 Dual Active Bridge Demonstration Application — User Guide," 2025 *(Rev 1.0 authoritative per-leg reference)*

---

## 17. Rev 1.0 Re-Review of §15 Verdict Table

Re-reading the §15 summary with the **Rev 1.0 3-leg interleaved DAB** (per DS70005603A × 3) in place of the Rev 0.8 Design A (custom 3-phase DAB):

| Criterion | Rev 1.0 Winner | Rev 0.8 Winner | Delta |
|-----------|----------------|-----------------|-------|
| Output voltage range | **3-Leg DAB** (150–900 V) | Design A | Same conclusion, different upper bound (900 V vs 1000 V) |
| Peak efficiency | **3-Leg DAB** (~98 %) | Tie | Per DS70005603A measured data |
| Power density | Polymorphic | Polymorphic | Still true — but less critical at $410/module uplift we're willing to pay |
| Bidirectionality / V2G | **3-Leg DAB** (HW-ready) | Design A | V2G re-classified from "dropped" to "firmware-disabled" |
| Component cost | Polymorphic | Polymorphic | Rev 1.0 DAB costs ~$410 more than Polymorphic @100 |
| Control simplicity | Polymorphic | Polymorphic | Still true — but supervisor + 3 leg partition is manageable thanks to DS70005603A firmware reuse |
| Fault tolerance | **3-Leg DAB** | Design A | Degraded-mode N-1 leg restored |
| Ripple / EMI | **3-Leg DAB** | Design A | 120° cancellation restored |
| Scalability (stacking) | **3-Leg DAB** | Design A | Cleaner bus current sharing |
| Time-to-market | **3-Leg DAB** (now turnkey per leg) | Polymorphic | DS70005603A turnkey at leg level changes the calculus vs custom 3-phase DAB |
| Firmware risk | Polymorphic | Polymorphic | Still true — but supervisor is a well-scoped new component; leg firmware is reference-ported |
| 800 V EV compatibility | **3-Leg DAB** | Design A | Required for market coverage |

**Rev 1.0 Net**: 8 of 12 criteria favor 3-Leg DAB. Cost + density + control simplicity favor Polymorphic but the 3-Leg DAB's **turnkey per-leg availability (DS70005603A, 2025)** materially reduces the risk that drove Rev 0.8's decision. Combined with the 800 V market need and V2G-ready optionality, Rev 1.0 adoption of 3-Leg Interleaved DAB is justified.

---

## Revision History

| Rev | Date       | Author        | Changes                                |
| --- | ---------- | ------------- | -------------------------------------- |
| 0.1 | 2026-03-12 | Manas Pradhan | Initial draft in consultation with OEM |
| 0.8 | 2026-03-12 | Manas Pradhan | Polymorphic adopted; output 150–650 V; V2G dropped |
| **1.0** | **2026-04-22** | **Manas Pradhan** | **Verdict reversed** — 3-Leg Interleaved DAB re-adopted based on DS70005603A (Microchip 11 kW DAB Demo, 2025) availability as turnkey per-leg block. Output extends 650 → 900 V. V2G reclassified "dropped" → "hardware-capable, firmware-disabled." §17 added: Rev 1.0 re-review of §15 criteria table. |
