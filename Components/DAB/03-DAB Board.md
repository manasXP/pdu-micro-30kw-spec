---
tags: [pdu-micro, components, dc-dc, DAB, 3-leg-interleave, sic]
created: 2026-02-23
updated: 2026-04-22
---

# DC-DC Converter Board (3-Leg Interleaved DAB, Rev 1.0)

**Board designation:** DCDC-02 (Rev 1.0, replaces DCDC-01 Polymorphic)
**Board:** ~460 × 300 mm, 6-layer, 2 oz outer / 1 oz inner, FR4 TG170, ENIG
**Topology:** 3 single-phase Dual Active Bridge (DAB) legs, bus-paralleled, 120° PWM phase-shift. Each leg per Microchip 11 kW dsPIC33 DAB Demonstration Application (DS70005603A).
**Reference:** Microchip DS70005603A (2025) — see [[17-Microchip 11kW DAB Reference Design]]

> [!note] Rev 1.0 Architecture
> DCDC-02 replaces the Rev 0.8/0.9 single-leg Polymorphic DCDC-01 (4× MSC025SMA120B4 + 4× SiC Schottky diodes, ~$363 @100). Rev 1.0 triples the leg count and uses active secondaries (full DAB per leg) for: 900 V output, degraded-mode operation, triplen harmonic cancellation, V2G-ready hardware. Per-board cost rises ~$1,900 pilot / ~$950 post-cost-down @100. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] Rev 1.0 for the reversal rationale.

---

## 0. Per-Leg Architecture (×3)

Each leg is a near-verbatim copy of the DS70005603A Demonstration Application. The DCDC-02 board hosts three such legs tiled side-by-side on a shared heatsink (~150 × 300 mm thermal pocket per leg). Per-leg functional blocks:

- 1× primary full-bridge (4× MSC025SMA120B4)
- 1× secondary full-bridge (4× MSC025SMA120B4)
- 8× MCP14C1SS050 isolated SiC gate drivers
- 1× Payton 63166 main power transformer (2 mH primary, 30 µH leakage, 4 kV, 11 kW)
- 1× Payton 63296 shim inductor (47 µH, 31 A peak)
- 2× CST2020-100L current transformers (primary + secondary)
- 1× MCR1101-50-3 AMR battery-current sensor
- 1× dsPIC33CK256MP506 on secondary (PWM control, CAN-FD slave; V_BUS consumed from intra-module CAN-FD)
- 1× UCC28600 primary-side flyback (200–900 V → 24 V, 1 A — gate-driver bias only; no primary-side MCU)
- 1× MIC2176 5 V buck + 1× MCP1801 3V3 LDO (secondary-side aux)
- 1× ATA6563 CAN-FD transceiver
- 1× MCP6V91 sense op-amp (V_BATT / I_BATT signal conditioning)
- 1× TLV431BSN voltage reference
- Input + output bulk + snubber + safety-Y caps, fuses, misc

Designators in Sections 1–10 below use suffix `A/B/C` to distinguish Leg A, Leg B, Leg C (e.g., `Q_A1..Q_A8` for Leg A's 8 SiC FETs; `Q_B1..Q_B8` for Leg B; etc).

---

## 1. SiC Power MOSFETs (all 3 legs, primary + secondary FBs)

| # | Component | Part Number / Spec | Qty/leg | Qty total | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|---------|-----------|-----------|----------|-------|
| 1 | SiC MOSFET | **MSC025SMA120B4** (Microchip), 1200 V, 25 mΩ, TO-247-4 | 8 (4 pri + 4 sec) | **24** | $30.00 | **$720.00** | Primary FB + secondary active FB per leg (DS70005603A §3 Fig 3-1) |

**Key specs:**
- Qg: ~62 nC, Rth_jc: 0.35 °C/W, Tj_max: 175 °C
- 25 mΩ Rds(on) provides margin at 10 kW/leg
- TO-247-4 Kelvin source reduces gate-loop inductance
- Active secondary (vs Rev 0.8 passive Schottky) enables DAB SPS modulation, ZVS on all 8 FETs, and HW-bidirectional (V2G-ready)

> [!warning] Supply Risk
> 24× MSC025SMA120B4 per module × 100 pilot = 2 400 parts. Early PO + Wolfspeed C3M0030120K qualified as second-source candidate (30 mΩ, 1200 V, TO-247-4, electrically compatible with minor gate-drive retune).

---

## 2. Gate Drivers (all 3 legs, primary + secondary)

| # | Component | Part Number / Spec | Qty/leg | Qty total | Unit @100 | Ext @100 |
|---|-----------|-------------------|---------|-----------|-----------|----------|
| 2 | Isolated SiC gate driver | **MCP14C1SS050** (Microchip), 5 kV reinforced, UVLO, DESAT | 8 | **24** | $3.00 | **$72.00** |

Each MCP14C1SS050 drives one MSC025SMA120B4. Per DS70005603A Figure 3-1/3-2 gate-drive architecture. DESAT outputs routed to each leg's dsPIC33CK fault inputs for hardware latch.

---

## 3. Main Power Magnetics (per leg × 3)

| # | Component | Part Number / Spec | Qty/leg | Qty total | Unit @100 | Ext @100 |
|---|-----------|-------------------|---------|-----------|-----------|----------|
| 3 | Main transformer | **Payton Planar 63166** (20:14, 2 mH primary, 30 µH leakage, 4 kV, 11 kW) | 1 | **3** | $80.00 | **$240.00** |
| 4 | Shim inductor | **Payton Planar 63296** (47 µH, 31 A peak, 4 kV) | 1 | **3** | $25.00 | **$75.00** |

Spec flows from DS70005603A §4.4–§4.5. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/02-Magnetics Design]] for derivation. Long lead time (6–12 wk typical); PO placed early in EP-01.

---

## 4. Current Sensing (per leg × 3)

| # | Component | Part Number / Spec | Qty/leg | Qty total | Unit @100 | Ext @100 |
|---|-----------|-------------------|---------|-----------|-----------|----------|
| 5 | Primary/Secondary CT | **CST2020-100L** (Coilcraft), 100:1, 40 A, 4 kV | 2 | **6** | $8.00 | **$48.00** |
| 6 | Battery current sensor | **MCR1101-50-3** (ACEINNA), AMR ±30 A, 1000 V iso | 1 | **3** | $12.00 | **$36.00** |
| 7 | V_BATT sense op-amp | **MCP6V91** (Microchip) | 1 | **3** | $1.50 | **$4.50** |
| 8 | Voltage reference | **TLV431BSN1** (TI) | 1 | **3** | $0.30 | **$0.90** |

Per DS70005603A §4.2–§4.3. Burdens scaled to match dsPIC33CK ADC 0–3.3 V range.

---

## 5. Controllers (per leg × 3)

| # | Component | Part Number / Spec | Qty/leg | Qty total | Unit @100 | Ext @100 |
|---|-----------|-------------------|---------|-----------|-----------|----------|
| 9 | Per-leg secondary-side controller | **dsPIC33CK256MP506** (Microchip), 100 MIPS | 1 | **3** | $6.00 | **$18.00** |

On-PCB placement (no PIM socket in production). Each leg's dsPIC33CK runs identical firmware ported from DS70005603A (with primary-side V_BUS sense chain stripped — V_BUS is consumed from intra-module CAN-FD instead, relayed by supervisor from PFC), differentiated by LEG_ID strap (2-bit). No primary-side MCU per leg.

> [!note] DC-DC Supervisor
> 1× additional dsPIC33CK256MP506 serves as DC-DC supervisor (arbitrates 3 legs, enforces 120° phase sync, runs CC/CV outer loop, CAN-FD master). Supervisor is on the **Controller board**, not DCDC-02. See [[__Workspaces/Energy/PDU/PDU-Micro-50KW/Components/04-Controller Board]].

---

## 6. Primary↔Secondary Isolation Chain (per leg × 3)

| # | Component | Part Number / Spec | Qty/leg | Qty total | Unit @100 | Ext @100 |
|---|-----------|-------------------|---------|-----------|-----------|----------|
| 12 | Primary↔secondary Y-caps | 10 nF 1.5 kVDC X7R | 4 | **12** | $0.75 | **$9.00** |

4 kV reinforced isolation per leg provided by the Payton main TX (primary-to-secondary 4 kV). DS70005603A §4.1 V_BUS-sense optocoupler chain (TLP2770E + PIC16F1764 + MCP6V91 + RC LPF) is not used in Rev 1.1 — V_BUS arrives on intra-module CAN-FD from PFC. If a primary-side UV fault interlock is retained, a dedicated single-channel optocoupler (not part of Payton TX) couples an opto-GPIO to the leg dsPIC33CK IRQ; this is tracked as an optional bring-up item, not costed here.

---

## 7. Per-Leg Aux Power (per leg × 3)

| # | Component | Part Number / Spec | Qty/leg | Qty total | Unit @100 | Ext @100 |
|---|-----------|-------------------|---------|-----------|-----------|----------|
| 13 | Primary flyback controller | **UCC28600D** (TI), 8–21 V bias; 200–900 V input, 24 W out | 1 | **3** | $2.50 | **$7.50** |
| 14 | Flyback transformer | Würth 750371683 (10.38:1:7.5:1), 11 kW-class | 1 | **3** | $6.00 | **$18.00** |
| 15 | 5 V sync buck | **MIC2176** (Microchip), 75 V, 2 A | 1 | **3** | $3.00 | **$9.00** |
| 16 | 3V3 LDO | **MCP1801** (Microchip), 150 mA | 1 | **3** | $0.80 | **$2.40** |
| 17 | Aux flyback misc (1 N4148, SiA18BDN, TLV431, Si2318DS) | Per DS70005603A BOM | 1 lot | 3 lots | $2.50 | **$7.50** |

Per DS70005603A §4.7 Figure 4-7 verbatim.

---

## 8. CAN-FD Communications (per leg × 3)

| # | Component | Part Number / Spec | Qty/leg | Qty total | Unit @100 | Ext @100 |
|---|-----------|-------------------|---------|-----------|-----------|----------|
| 18 | CAN-FD transceiver | **ATA6563** (Microchip), 8 Mbps | 1 | **3** | $1.80 | **$5.40** |
| 19 | CAN termination + TVS | 120 Ω, TVS pair | 1 lot/leg | 3 lots | $0.30 | **$0.90** |

Each leg is a CAN-FD slave to the DC-DC supervisor on the Controller board. SYNC pulse from supervisor distributes over an additional GPIO pair (not CAN).

---

## 9. Power Filtering, Snubbers, Isolation Caps

All multiplied × 3 legs. Based on DS70005603A Appendix C groupings.

| # | Component | Part Number / Spec | Per-leg qty | Total qty | Unit @100 | Ext @100 |
|---|-----------|-------------------|-------------|-----------|-----------|----------|
| 20 | Primary-side decoupling (C401–C460 per DS70005603A): 1.8 µF 100 V X7R 1812 | KEMET C1812C185J1RACAUTO | 20 | 60 | $1.60 | **$96.00** |
| 21 | Secondary-side decoupling: 5 kVdc 10 nF (C505–C511): film cap | TDK EPCOS B32021A3103M289 | 4 | 12 | $1.80 | **$21.60** |
| 22 | Bulk input caps: 220 µF 500 V 500 V snap-in | TDK EPCOS B43544A6227M000 | 8 | 24 | $3.50 | **$84.00** |
| 23 | Film output cap: 15 µF 1100 V | Wurth 890734428004CS | 4 | 12 | $4.50 | **$54.00** |
| 24 | Output film: 5 µF 1200 V | Wurth 890744427005CS | 2 | 6 | $3.00 | **$18.00** |
| 25 | Small snubber caps 0.033 µF 1500 V | KEMET C1210X333KFRACAUTO | 14 | 42 | $0.70 | **$29.40** |
| 26 | RC snubber film 47 nF 1 kV, PP-type | Wurth 890744427001CS | 3 | 9 | $1.50 | **$13.50** |
| 27 | Aux/bias MLCC assortment (100 nF, 4.7 nF, 22 nF, etc.) | Various 0603/0805 | ~30 | ~90 | $0.10 avg | **$9.00** |
| 28 | Resistor assortment (gate, burden, sense) | 0603/1206 | ~80 | ~240 | $0.03 avg | **$7.20** |

---

## 10. Protection (per leg × 3)

| # | Component | Part Number / Spec | Per-leg qty | Total qty | Unit @100 | Ext @100 |
|---|-----------|-------------------|-------------|-----------|-----------|----------|
| 29 | Input fuse 20 A 1 kVDC 10.3×38 fast | Littelfuse 0SPF020.H | 1 | **3** | $2.50 | **$7.50** |
| 30 | Output fuse 30 A 1 kVDC 10.3×38 fast | Littelfuse 0SPF030.H | 1 | **3** | $2.50 | **$7.50** |
| 31 | Fuse holder 13/32" TH | Schurter 0751.0505 | 2 | **6** | $1.20 | **$7.20** |
| 32 | Output TVS array 900 V V_WM | SMCJ-type bidirectional TVS | 2 | **6** | $1.80 | **$10.80** |

---

## 11. Connectors + Interfaces

| # | Component | Part Number / Spec | Qty total | Unit @100 | Ext @100 |
|---|-----------|-------------------|-----------|-----------|----------|
| 33 | DC bus input (PFC→DCDC-02) bus-bar contact | M3 threaded lug + screw, 100 A | 2 | $2.00 | **$4.00** |
| 34 | DC output bus-bar contact | M3 threaded lug + screw, 60 A | 2 | $2.00 | **$4.00** |
| 35 | Signal/CAN/SYNC board-to-board | Hirose DF40 60-pin (to Controller board) | 1 | $4.00 | **$4.00** |
| 36 | Per-leg test + JTAG header (ICSP, populated on pilot only) | 6-pin NL | 3 | $0.20 | **$0.60** |

---

## 12. Heatsink + Thermal Interface (included in Thermal & Mechanical BOM)

- 1× Al 6063-T5 extrusion ~500 × 320 × 48 mm (shared with PFC-02)
- Per-FET TIM: Sil-Pad 1500 or equivalent × 24
- Per-TX mounting: M4 screws + spring washers × 3
- Per-shim mounting: M4 × 3

See [[__Workspaces/Energy/PDU/PDU-Micro-50KW/Components/06-Thermal and Mechanical]] for full thermal BOM (shared with PFC).

---

## 13. Cost Summary (DCDC-02)

| Category | Qty total | Ext @100 | Ext @500 (est) |
|---|---|---|---|
| SiC FETs (24× MSC025SMA120B4) | 24 | $720.00 | $540.00 |
| Gate drivers (24× MCP14C1SS050) | 24 | $72.00 | $54.00 |
| Magnetics (3× TX + 3× shim) | 6 | $315.00 | $260.00 |
| Current sense (CTs + AMR + op-amps + refs) | 15 | $89.40 | $70.00 |
| Controllers (3× dsPIC33CK256MP506) | 3 | $18.00 | $14.00 |
| Isolation (Y-caps only; V_BUS opto chain retired Rev 1.1) | 12 | $9.00 | $7.00 |
| Per-leg aux supply (UCC28600 + TX + MIC2176 + MCP1801 + misc) | lots | $44.40 | $34.00 |
| CAN (ATA6563 + termination) | 6 | $6.30 | $5.00 |
| Power filtering + snubbers + bulk caps | ~500 | $332.70 | $260.00 |
| Protection (fuses + TVS) | 18 | $33.00 | $26.00 |
| Connectors + board-to-board | 8 | $12.60 | $10.00 |
| Subtotal component | | **$1,652.40** | **$1,279.00** |
| PCB fab (460×300 mm, 6L, 2 oz, HV class) | 1 | $230.00 | $170.00 |
| **DCDC-02 component + PCB total** | | **~$1,885 @100 (pilot)** | **~$1,450 @500** |
| **Volume cost-down target** (volume MSC025, on-PCB retire DP-PIM, Payton second-source) | | **~$935 @100** | **~$750 @500** |

---

## 14. Related Documents

- [[17-Microchip 11kW DAB Reference Design]] — DS70005603A authoritative per-leg reference
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] — Rev 3.0 DC-DC decision rationale
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/02-Magnetics Design]] — Per-leg TX + shim inductor design
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/DAB/03-DAB Power Transfer Analysis]] — SPS modulation math
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] — Per-leg slave firmware partition + V_BUS CAN-FD distribution
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/07-PCB-Layout/DAB/__init|DCDC/__init]] — DCDC-02 PCB layout (stale, pending PCB design kickoff)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/07-BOM and Cost Analysis]] — Module BOM rollup
- [[__Workspaces/Energy/PDU/PDU-Micro-50KW/Components/04-Controller Board]] — DC-DC supervisor + PFC dsPIC33AK

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial draft (3-phase DAB, 24 MOSFETs) |
| 1.0 | 2026-03-12 | Manas Pradhan | Polymorphic reference design: 4× MSC025 + 4× SiC Schottky, single TX, $363 target |
| **2.0** | **2026-04-22** | **Manas Pradhan** | **Rev 1.0 3-leg interleaved DAB rewrite.** 3 copies of DS70005603A × 3 per module. BOM 24× MSC025SMA120B4 + 24× MCP14C1SS050 + 3× Payton 63166 TX + 3× Payton 63296 shim + 3× dsPIC33CK + 3× PIC16F1764 + 3× per-leg aux supplies. Target cost ~$1,900 pilot / ~$950 post-cost-down @100. Board designation DCDC-01 → **DCDC-02**. |
| **2.1** | **2026-04-22** | **Manas Pradhan** | **Removed 3× PIC16F1764 (BOM line 10) + 3× TLP2770E V_BUS optocoupler (BOM line 11) per Rev 1.1 spec change.** V_BUS now sourced from PFC intra-module CAN-FD broadcast (all 3 legs share same 750 V DC bus). BOM lines 10–11 retired; lines 12+ retain original numbering. Subtotal drops $1,668.90 → $1,652.40 (−$16.50/module); pilot target ~$1,900 → ~$1,885; volume target ~$950 → ~$935. UCC28600D primary-side 12 V bias retained (gate-driver bias). MCP6V91 op-amp retained for V_BATT / I_BATT signal conditioning. |
