---
tags: [pdu-micro, components, dspic33ak, dspic33ck, DAB, 3-leg-interleave, can]
created: 2026-02-23
updated: 2026-04-22
---

# Controller Board — PFC dsPIC33AK + DC-DC Supervisor dsPIC33CK (Rev 1.0)

> [!note] Architecture Update (2026-04-22, Rev 1.0)
> The Controller domain splits across three boards in Rev 1.0:
> - **PFC-02 board** (on-board, no PIM): **dsPIC33AK DSC** per MSCSICPFC/REF5 (DS50002952B). Single-core DP-FP, integrated CAN-FD. Runs dq current control (PG1–PG3 @ 140 kHz), 750 V bus voltage loop, SRF-PLL, NP balance, system FSM, inter-module CAN-FD master, intra-module CAN-FD peer to DC-DC supervisor.
> - **Controller board** (this doc): **DC-DC Supervisor** = 1× dsPIC33CK256MP506 — new in Rev 1.0. Arbitrates 3 DAB legs, runs CC/CV outer loop, distributes 120° phase-offset SYNC pulse + CAN-FD setpoints to the 3 legs. Not in the PWM fast path.
> - **DCDC-02 board** (on-board, no PIM): 3× per-leg **dsPIC33CK256MP506** (secondary-side only) — placed directly on DCDC-02, counted in [[__Workspaces/Energy/PDU/PDU-Micro-50KW/Components/03-DAB Board]] BOM. Identical per-leg firmware, differentiated by LEG_ID strap. No primary-side MCU per leg (Rev 1.1 — V_BUS consumed from intra-module CAN-FD).
>
> **Migration deltas vs Rev 0.9:**
> - DC-DC supervisor dsPIC33CK added (was not present in Polymorphic Rev 0.9).
> - Inter-leg SYNC pulse distribution (buffer + board-to-board connector pins) added.
> - CAN-FD bus has 5 intra-module nodes (PFC + supervisor + 3 legs) vs 2 prior. PFC broadcasts V_BUS at 1 kHz for leg-side consumption.
> - PIM sockets already retired in Rev 0.9; retained retired.
>
> **PFC controller** (dsPIC33AK) remains on the **PFC-02 board** — not on this Controller board. This document covers the Controller board which hosts the DC-DC supervisor + CAN-FD/SYNC infrastructure.

**Board:** Controller — ~100 × 80 mm, 4-layer, 1 oz (tidy daughter board piggybacked on PFC-02 or shared with Meanwell DIN-rail in cabinet)
**Functional role:** DC-DC supervisor + intra-module CAN-FD hub + SYNC distribution + system housekeeping

---

## 1. DC-DC Supervisor MCU + Support (×1, on Controller board)

| # | Component | Part Number / Spec | Qty | Unit @100 | Notes |
|---|-----------|-------------------|---------|-----------|-------|
| 1 | **DC-DC Supervisor** | dsPIC33CK256MP506 (Microchip), 100 MIPS, 48-TQFP | 1 | $6.00 | CC/CV outer loop, 3-leg arbitration, 120° phase distribution, CAN-FD master (intra-module) |
| 2 | 3.3V LDO | MCP1802T-3302I/OT | 1 | $0.45 | 3V3 rail for MCU + aux |
| 3 | Crystal oscillator | 8 MHz, ±30 ppm, 3.2×2.5 mm | 1 | $0.50 | Optional — dsPIC33CK has internal FRC |
| 4 | Load capacitors | 22 pF C0G, 0402 | 2 | $0.03 | Crystal load caps |
| 5 | Decoupling caps | 1 µF / 10V X7R, 0402 | 4 | $0.05 | VDD pins |
| 6 | Bulk capacitor | 10 µF / 10V X5R, 0603 | 1 | $0.08 | 5V input bulk |
| 7 | ICSP header | 1×6, 2.54 mm, male | 1 | $0.30 | Programming / debug |
| 8 | User LEDs | 0402 × 3 + 1 kΩ resistors | 3 | $0.07 | Per-leg status + aggregate status |
| 9 | MCLR pull-up + cap | 10 kΩ + 100 nF, 0402 | 1 | $0.05 | Reset circuit |
| 10 | SYNC pulse buffer | 74LVC1G125-style (1-ch tri-state, 5 V tol) | 3 | $0.30 | Distributes 100 kHz SYNC to 3 legs via board-to-board |
| 11 | CAN-FD transceiver | ATA6563-GBQW1 (Microchip), 8 Mbps | 1 | $1.80 | Intra-module master port |
| 12 | CAN termination | 120 Ω + stitch cap | 1 lot | $0.30 | For intra-module bus |
| 13 | Board-to-board connector | Hirose DF40 60-pin or similar (to DCDC-02) | 1 | $4.00 | CAN + SYNC + aux rails |
| 14 | Board-to-board connector (to PFC-02) | Hirose DF40 20-pin | 1 | $2.00 | CAN + power + status |
| 15 | Misc passives (pull-ups, anti-alias caps, LED resistors) | Various | lot | $3.00 | Housekeeping |
| 14 | PCB placement | On-board (direct mount on PFC-02), no separate PIM board | — | — | Card-edge carrier eliminated in Rev 0.9 |
| | **PFC controller unit cost (placeholder)** | | | **TBD** | Refresh after dsPIC33AK pricing + support-circuit count finalized |

> [!info] Card-edge socket eliminated (Rev 0.9)
> Prior revisions routed the PFC MCU onto a 51×38.5 mm gold-finger PIM-equivalent sub-board plugged into a Samtec card-edge socket on PFC-02. With the move to dsPIC33AK + MSCSICPFC/REF5 layout, the MCU is placed directly on PFC-02. This eliminates the PIM PCB fab line, the Samtec socket, and the routing overhead for all eight slave PGs — at the cost of binding the PFC board more tightly to a specific controller SKU.

---

## 1a. DC-DC Per-Leg Controllers (On DCDC-02 Board, ×3)

The DC-DC board (DCDC-02) hosts 3× per-leg slave MCUs directly on-board, one per DAB leg, per Microchip 11 kW DAB reference (DS70005603A). Each leg runs an identical firmware port (LEG_ID strap differentiation):

| # | Component | Part Number / Spec | Qty | Unit @100 | Notes |
|---|-----------|-------------------|-----|-----------|-------|
| 1 | dsPIC33CK256MP506 (per-leg slave) | TQFP-48 | 3 | $6.00 | Single-core, 100 MIPS, PG1–PG4 driving primary + active-secondary H-bridges per leg in single phase-shift (SPS) mode @ 100 kHz nominal (65–230 kHz adaptive) |
| 2 | Support circuitry per leg | Crystal, LDO, decoupling, ICSP | 3 lots | $3.00 | One set per leg on DCDC-02 |
| 3 | LEG_ID strap | 2-bit GPIO pull, leg-discriminator | 3 | $0.05 | Differentiates Leg A / B / C in identical firmware |

**Per-leg controller cost: ~$9.00 @100 × 3 legs = ~$27 @100** (counted in DCDC-02 BOM, not double-counted here)

> [!info] Why dsPIC33CK256MP506 per leg
> Per-leg single-leg DAB primary + active-secondary control needs 4 PWM channels (PG1–PG4), inner current loop, ZVS monitor, and adaptive F_sw — all within single-core capability per DS70005603A. V_BUS is consumed via intra-module CAN-FD broadcast from the PFC (Rev 1.1 — replaces the DS70005603A reference's per-leg PIC16F1764 + TLP2770E primary-aux V_BUS sense chain). Identical firmware on all 3 legs simplifies validation; differentiation via LEG_ID strap.

---

## 2. Carrier Components (on PFC-02 board)

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Location | Notes |
|---|-----------|-------------------|-----|-----------|----------|----------|-------|
| 1 | Card-edge socket | — | 0 | — | — | — | **Eliminated in Rev 0.9** (dsPIC33AK placed directly on PFC-02) |
| 2 | CAN-FD transceiver | **MCP2562FD** | 2 | $1.80 | $3.60 | PFC + DC-DC | SOIC-8, 8 Mbps. Note: dsPIC33AK has integrated CAN-FD controller — an external transceiver is still required on the line side |
| 3 | 24V→5V DC-DC | **R-78E5.0-0.5** (RECOM) | 1 | $3.50 | $3.50 | PFC | SIP-3, 0.5A, powers PIM + CAN xcvr |
| 4 | Fan buck converter | **K7812MT-500R3** | 1 | $4.50 | $4.50 | PFC board | 24V→12V, 0.5A, fans only |
| 5 | Voltage sense resistors | 10k/100k/27k/22k/68k/150k ±1%, 0402 | 8 | $0.17 | $1.36 | PFC board | Aux rail dividers AN9–AN12 |
| 6 | Anti-alias filter caps | 10nF / 16V X7R, 0402 | 4 | $0.05 | $0.20 | PFC board | fc ≈ 16 kHz, AN9–AN12 |
| 7 | DIP switch (3-bit) | 3-position SMD | 1 | $0.50 | $0.50 | PFC board | Module ID |
| 8 | CAN termination | 120Ω, 0402 + solder jumper | 2 | $0.10 | $0.20 | PFC + DC-DC | Selectable termination |
| 9 | CAN connector (external) | Molex Micro-Fit 3.0, 4-pin | 1 | $1.00 | $1.00 | PFC (rear) | CANH/CANL/GND/Shield (inter-module) |
| 10 | Decoupling / misc passives | MLCCs, pull-ups, ESD | 1 lot | $3.00 | $3.00 | PFC board | ~20 placements |

| | **Carrier subtotal** | | | | **~$17.86** | | Was $25.86 at Rev 0.8 before card-edge socket elimination. |

> [!note] Carrier Reduction
> Rev 0.7 dual-PIM carrier: 2× card-edge sockets ($16), 2× R-78E5.0 ($7), 2× external CAN connectors ($2) — $38.36 total.
> Rev 0.8 single-PIM (PFC only): $25.86.
> **Rev 0.9 dsPIC33AK on-board:** card-edge socket removed (−$8), placement moves on-board on PFC-02. Effective carrier cost drops to **~$17.86** pending final carrier-BOM review against MSCSICPFC/REF5. The DC-DC board's CAN transceiver is included here but physically resides on the DC-DC board.

---

## 3. Combined Controller Cost

| Item | Qty | @100 (USD) | @500 (USD) |
|------|-----|-----------|-----------|
| PFC dsPIC33AK DSC + on-board support (no PIM sub-board) | 1 | **TBD** | **TBD** |
| DC-DC on-board controller (dsPIC33CK + support) | 1 | $9.00 | $7.00 |
| Carrier components (on PFC board) | — | ~$17.86 | ~$12.50 |
| **Controller Total** | | **TBD** | **TBD** |

> [!note] Cost Allocation (under refresh)
> Rev 0.9 re-sources the PFC controller from a custom dsPIC33CH PIM-equivalent ($17.50) to a directly-placed dsPIC33AK DSC. Pricing and the final support-circuit BOM must be refreshed before the controller total can be updated. The DC-DC supervisor (this board, ~$9.00) and the 3× per-leg dsPIC33CK256MP506 (~$27.00) are included in the DCDC-02 BOM ([[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/DAB/03-DAB Board|DC-DC Board]]).

---

## 4. Eliminated Components (from former CTRL-01)

| Component | Reason | Savings @100 |
|-----------|--------|-------------|
| QCA7000 PLC modem | OCPP/ISO 15118 handled by external SECC | −$5.00 |
| W5500 Ethernet (if any) | Same — external SECC | −$3.00 |
| B2405S-2WR3 (24V→5V isolated) | PIM has on-board 3.3V regulator; R-78E5.0-0.5 replaces | −$4.50 |
| TPS7A2033 (5V→3.3V LDO) | PIM has on-board LDO | −$1.50 |
| OPA2376 (2×) | ADC front-ends now on power boards | −$3.00 |
| Controller PCB fab (4L, 120×100mm) | Board eliminated | −$12.00 |
| 2nd custom PIM (former DAB PIM) | DC-DC uses on-board dsPIC33CK | −$17.50 |
| 2nd card-edge socket | Only one PIM now | −$8.00 |

---

## 5. Related Notes

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/MA330049-PIM-Evaluation]] — PIM evaluation, pinout verification, PG5 finding
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/07-Total Component Cost]] — BOM rollup
- [[__Workspaces/Energy/PDU/PDU-ST/docs/07-PCB-Layout/00-Board Partitioning]] — Board architecture
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/PFC/02-PFC Board]] — PFC board components (hosts PFC PIM carrier components)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/DAB/03-DAB Board|DC-DC Board]] — DC-DC board components (includes 3× on-board per-leg dsPIC33CK256MP506)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] — DC-DC topology migration rationale

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial draft — CTRL-01 components |
| 0.2 | 2026-02-24 | Manas Pradhan | Added aux voltage sense components |
| 0.3 | 2026-02-24 | Manas Pradhan | Aux PSU eliminated, power from 24V bus |
| 0.4 | 2026-02-26 | Manas Pradhan | CTRL-01 eliminated: replaced with dual MA330049 PIMs + carrier components |
| 0.5 | 2026-02-26 | Manas Pradhan | Custom PIM-equiv replaces COTS MA330049 for both PFC and DAB |
| 1.0 | 2026-03-12 | Manas Pradhan | **DC-DC migrated to Polymorphic reference design**: DAB PIM eliminated, DC-DC uses on-board dsPIC33CK256MP506 (~$6). Only PFC retains custom PIM (dsPIC33CH). Carrier cost reduced (1× socket, 1× R-78E5.0). |
| 1.1 | 2026-04-21 | Manas Pradhan | PFC controller migrated to dsPIC33AK per MSCSICPFC/REF5 (DS50002952B); PIM retired. |
| **2.0** | **2026-04-22** | **Manas Pradhan** | **Rev 1.0 DAB migration.** DC-DC supervisor dsPIC33CK256MP506 added on Controller board (new in Rev 1.0 — arbitrates 3 DAB legs, runs CC/CV outer loop, distributes 120° SYNC pulse + CAN-FD setpoints). SYNC pulse buffer + per-leg board-to-board pins added. 3× per-leg dsPIC33CK + 3× per-leg PIC16F1764 live on DCDC-02 (counted in [[__Workspaces/Energy/PDU/PDU-Micro-50KW/Components/03-DAB Board]]), not here. Controller BOM simplified (no PIM). |
| **2.1** | **2026-04-22** | **Manas Pradhan** | Per Rev 1.1 spec change: 3× PIC16F1764 per-leg primary-aux MCUs removed from DCDC-02 (V_BUS now via intra-module CAN-FD). Controller board itself unchanged — supervisor dsPIC33CK retained, SYNC + CAN-FD infrastructure retained. Intra-module CAN-FD bus now 5 nodes (PFC + supervisor + 3 legs). Tag `PIC16F1764` removed from frontmatter. |
