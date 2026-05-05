---
tags: [pdu-micro, components, pfc, vienna, MSCSICPFC-REF5]
created: 2026-02-24
updated: 2026-04-22
---

# PFC Board Components (PFC-02)

> [!note] Rev 1.0 (2026-04-22): Bus setpoint + minor
> Rev 1.0 DAB migration bumps the PFC DC-bus setpoint **700 → 750 V** to match the DS70005603A DAB nominal input (700–850 V full-power). Rev 0.9 PFC BOM (discrete SiC per MSCSICPFC/REF5) is unchanged; only the firmware constant and bus-capacitor rating margin callout update. The output contactor is uprated to 1000 VDC / 100 A (vs 650 V / 100 A in Rev 0.8) to handle the Rev 1.0 900 V output ceiling — see item 10 below.

> [!warning] Rev 0.9 — PFC BOM under revision
> Zone B has been re-scoped to the current Microchip **MSCSICPFC/REF5 (DS50002952B)** reference, which uses a discrete SiC power stage (6× 700 V mSiC MOSFETs + 12× 1200 V mSiC Schottky diodes) rather than the earlier MSCSM120VR1M16CTPAG triple Vienna module. Exact SKUs, unit prices, and gate-driver channel count must be refreshed from DS50002952B before sending to procurement. Zone C / Zone D / connectors / signal conditioning remain as-is.

**Board:** ~250 × 180 mm, 6-layer, 3 oz outer / 2 oz inner / 1 oz signal, FR4 TG170, ENIG
**Zones:** B (Vienna PFC) → C (DC bus) → D (DC output/contactor)

> [!note] Origin
> These components were previously part of the AC-Entry board (AC-ENTRY-01) zones B, C, and D. They were migrated to the dedicated PFC board (PFC-01) as part of the 5-board restructure for the 3U rack Option A layout.

---

## 1. Zone B — Vienna PFC (per MSCSICPFC/REF5 DS50002952B)

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 1a | Vienna MOSFETs | Microchip 700 V mSiC MOSFET (SKU per DS50002952B BOM) | 6 | TBD | TBD | Bidirectional switch pair per phase |
| 1b | Vienna rectifier diodes | Microchip 1200 V mSiC Schottky barrier diode (SKU per DS50002952B BOM) | 12 | TBD | TBD | 4 per phase (upper/lower commutation) |
| 2 | PFC gate drivers | Isolated SiC-compatible driver per DS50002952B reference schematic | 6 ch | TBD | TBD | One channel per MOSFET; with UVLO/DESAT |

**Zone B subtotal: TBD** *(refresh from DS50002952B; the $257.50 / $250 module line from Rev 0.7 no longer applies).*

> [!info] Rationale (Rev 0.9)
> Microchip's current MSCSICPFC/REF5 reference (DS50002952B) moved off the MSCSM120VR1M16CTPAG triple Vienna module to discrete 700 V mSiC MOSFETs + 1200 V mSiC Schottky diodes. This removes the single-source/long-lead-time risk on the module and improves second-source feasibility, at the cost of additional PCB area and more thermal/gate-drive interfaces. The reference layout validates parasitic-inductance and thermal approach for the discrete stage.

---

## 2. Zone C — DC Bus Capacitors

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 3 | Main bus electrolytic | Nichicon UBY 450 V 470 µF **125 °C** | 4 | $12.00 | $48.00 | 2 series per rail, split bus **750 VDC nominal** (Rev 1.0 setpoint for DAB full-power window 700–850 V) |
| 4 | Film snubber | EPCOS B32778 500 V 20 µF polypropylene | 2 | $15.00 | $30.00 | Low-ESR, high-frequency bypass |
| 5 | Bus midpoint balance | 100 µF 450 V electrolytic 125 °C | 2 | $6.00 | $12.00 | Voltage balancing |

**Zone C subtotal: $90.00 @100**

---

## 3. Zone D — DC Output / Contactor

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 6 | Output contactor | TE EV200HAANA, 1000 VDC, 200 A, 24 VDC coil | 1 | $45.00 | $45.00 | 1000 V rated (matches Rev 1.0 900 V output ceiling). Pre-charge via firmware-controlled ramp |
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

## 4a. Signal Conditioning

Signal-conditioning ICs (op-amps, voltage references) carried over from the Rev 0.8 Polymorphic-era component selection — the ICs themselves remain appropriate for the Rev 1.0 3-leg DAB topology since they are topology-agnostic ADC front-end parts. Selected to fill the signal conditioning gap left by CTRL-01 board elimination. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] §14 for original adoption rationale.

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 10 | Current-sense op-amp | **MCP6V51** (Microchip), 45 V, 2 MHz, zero-drift | 3 | $2.50 | $7.50 | One per phase — conditions I_A/B/C into PFC controller ADC inputs. Zero-drift eliminates offset error near SiC devices |
| 11 | Voltage reference | **MCP1501-30** (Microchip), 3.0 V, 0.1% | 1 | $1.50 | $1.50 | Provides VREF+ to PFC controller ADC. 0.1% accuracy vs ~1% internal bandgap |
| 12 | Sense resistor + filter cap | 10 kΩ / 100 nF per channel | 3 sets | $0.20 | $0.60 | Input filtering for MCP6V51 |

**Signal conditioning subtotal: $9.60 @100**

---

## 5. Component Count Summary

| Category | Unique Parts | Total Qty | Cost @100 |
|----------|-------------|-----------|-----------|
| Vienna PFC (Zone B) | 3 | 24+ (6 MOSFET + 12 SBD + 6 drivers) | **TBD** (per DS50002952B) |
| DC bus caps (Zone C) | 3 | 8 | $90.00 |
| DC output (Zone D) | 2 | 2 | $55.00 |
| Connectors | 2 | 2 | $13.00 |
| Signal conditioning | 3 | 7 | $9.60 |
| **PFC Board Total** | **13+** | **40+** | **pending Zone B cost refresh** |

| Volume | Board Cost |
|--------|-----------|
| @100 | pending Zone B refresh (was $425.10 in Rev 0.7 with module) |
| @500 | pending Zone B refresh (was $340.60 in Rev 0.7 with module) |

---

## 6. PCB Cost

| Item | @100 | @500 |
|------|------|------|
| PFC PCB fab (6L, 3 oz, ~250×180 mm) | $125.00 | $88.00 |

---

## 7. Related Notes

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/03-Microchip SiC Device Selection]] — PFC module trade study
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/01-AC-Entry Board]] — Upstream AC input and EMI filter
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/Components/03-DAB Board|DC-DC Board]] — Downstream 3-leg interleaved DAB (Rev 1.0)
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/PFC/__init|PFC Board Layout]] — PCB layout documentation
