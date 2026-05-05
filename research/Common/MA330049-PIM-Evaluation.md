---
tags: [PDU, research, MA330049, PIM, dsPIC33CH, digital-power]
created: 2026-02-26
status: evaluation
---

# MA330049 Digital Power PIM — Evaluation for PDU-Micro

> [!important] Architecture Update (Rev 0.8)
> As of Rev 0.8, the DC-DC converter uses a **dsPIC33CK256MP506** (single-core) on the Polymorphic reference design board — not a PIM. The custom PIM-equivalent is now used **only for the PFC stage** (dsPIC33CH512MP506). The DAB PIM sections below are retained for historical reference but are no longer applicable. See [[16-dsPIC33CK Controller Architecture]] for the current DC-DC controller.

> [!note] Purpose
> This document evaluates the **Microchip MA330049 Digital Power Plug-In Module (PIM)** as a drop-in replacement for the custom Controller board (CTRL-01). Originally two PIMs were proposed (PFC + DAB); as of Rev 0.8, only the **PFC PIM** remains. The DC-DC stage uses the Microchip Polymorphic reference design with an on-board dsPIC33CK256MP506.

## 1. PIM Overview

| Parameter | Value |
|-----------|-------|
| Microchip Part Number | MA330049 |
| User Guide | DS50002853A |
| MCU | dsPIC33CH512MP506 (same as CTRL-01) |
| Package | 64-pin TQFP |
| Card-Edge Connector | 60-pin (30 per side), gold-finger edge connector |
| Board Dimensions | 51 × 38.5 mm (per DS50002853A, page 10) |
| On-Board Regulator | 3.3V LDO from 5V input (VDD_PIM pin) |
| Crystal | 8 MHz on-board |
| Programming | ICSP/PICkit header on-board |
| Price (qty 1) | ~$50–70 USD (development tool) |

## 2. Card-Edge Connector Pinout

The MA330049 PIM uses a 60-pin card-edge connector (30 pins per side). The mating socket is the **Samtec MECF-30-01-L-DV-WT** (or equivalent).

### 2.1 Key Signal Groups Available on Edge Connector

| Signal Group | Pins Available | PFC PIM Usage | DAB PIM Usage |
|-------------|---------------|---------------|---------------|
| HS-PWM outputs (PGxH/PGxL) | Up to 16 (PG1–PG8 × H/L) | PG1–PG3 (6 pins): Vienna 3-phase | PG1–PG6 (12 pins): DAB 6 legs |
| ADC inputs (ANx) | Up to 16 analog channels | AN0–AN6 (PFC currents, voltages), AN7–AN12 (slow) | AN0–AN4 (DAB V_out, I_out, I_phase) |
| CAN-FD (C1TX, C1RX) | 2 pins | CAN-FD to MCP2562FD on PFC board | CAN-FD to MCP2562FD on DAB board |
| GPIO | Multiple digital I/O | Relay drives (3), contactor drive (1), fan PWM, DIP switch (3) | Spare GPIO |
| SPI/UART | Available | UART (debug CLI) | UART (debug CLI) |
| PWM Fault inputs (FLTx) | Up to 4 | FLT1 (FAULT_PFC from LM393) | FLT1 (FAULT_DAB from LM393) |
| VDD (5V input) | Power pins | From on-board 5V regulator (derived from 24V bus) | From on-board 5V regulator |
| GND | Multiple | Common ground | Common ground |

### 2.2 Pin Mapping Verification Status

> [!warning] Go/No-Go Requirement
> The full 60-pin mapping must be verified against the DS50002853A user guide to confirm all required signals are routed to the card edge. The dsPIC33CH512MP506 has multiplexed pin functions (PPS), so some signals may conflict. Key risks:
> - HS-PWM outputs are on fixed pins (not PPS-remappable) — must verify they appear on the edge connector
> - CAN-FD TX/RX are PPS-remappable — likely available
> - ADC inputs are fixed-pin — must verify analog channels are on the edge connector
> - GPIO for relay/contactor drives — need at least 4 GPIOs on PFC PIM edge

**Verification checklist (verified against DS50002853A Table A-1, 2026-02-26):**

- [x] PG1H/PG1L — Edge pins 45/47 (RC10/RC11) ✓
- [x] PG2H/PG2L — Edge pins 42/40 (RC4/RC5) ✓
- [x] PG3H/PG3L — Edge pins 37/41 (RD4/RD3) ✓
- [x] PG4H/PG4L — Edge pins 43/44 (RD1/RD0) ✓
- [ ] **PG5H/PG5L — NOT ON EDGE CONNECTOR** (RB9/RB8, device pins 48/47 — not routed to card edge) ⛔
- [x] PG6H/PG6L — Edge pins 31/33 (RD6/RD5) ✓
- [ ] **PG7H/PG7L — NOT ON EDGE CONNECTOR** (RB7 not routed) ⛔
- [ ] **PG8H/PG8L — NOT ON EDGE CONNECTOR** (not routed) ⛔
- [x] Analog inputs — 17 analog channels on edge connector (pins 3–20): AN0, AN1, S1AN0, S1AN1, S1AN4, S1AN10, S1AN13, S1AN14, S1AN16, S1AN17, AN15, S1ANA0, S1ANA1, S1CMP1B, S1CMP3B ✓
- [x] CAN-FD TX/RX — PPS-remappable to any RP pin on edge (RP44, RP45, RP46, RP47, RP56, RP61, RP66 available) ✓
- [ ] FLT1–FLT4 — PWM fault inputs: need to verify PPS remapping to edge connector pins (TBD)
- [x] GPIO — Multiple digital I/O on edge (pins 24–28, 34–36, 38, 46, 48, 50, 52–55): adequate for relay/contactor/DIP switch ✓
- [x] UART TX/RX — PPS-remappable to RP pins on edge ✓
- [x] ICSP — On-board 6-pin header (J1), not needed on edge connector ✓

> [!danger] Critical Finding: PG5 Not on Edge Connector
> The COTS MA330049 PIM exposes only **5 of 8 slave PWM generators** on the card-edge connector: PG1, PG2, PG3, PG4, PG6. **PG5, PG7, and PG8 are NOT routed to the edge connector.** The dsPIC33CH512MP506 has these PWM outputs on pins RB7 (PG7H), RB8 (PG5L), RB9 (PG5H) — but the PIM PCB does not route them to gold fingers.
>
> **Impact:**
> - **PFC PIM (needs PG1–PG3):** No issue — all 3 generators available ✓
> - **DAB PIM (needs PG1–PG6):** **SHOWSTOPPER** — only 5 of 6 required PWM generators available. PG5 is missing. ⛔
>
> **Mitigation:** Both PIMs use a single **custom PIM-equivalent** board that routes all 8 PGs (including PG5 on RB8/RB9) to the card-edge connector. Same board, firmware determines role. See §9 Decision.

## 3. Physical Integration

### 3.1 Card-Edge Socket

| Parameter | Value |
|-----------|-------|
| Socket Part Number | Samtec MECF-30-01-L-DV-WT |
| Pitch | 1.27 mm (50 mil) |
| Contacts | 60 (30 per side) |
| Height above board | ~8 mm (socket) + ~38.5 mm (PIM board width = vertical height) = ~47 mm total |
| Mounting | SMD or through-hole to power board |
| Mating cycles | >500 (adequate for development; production may use soldered PIM-equivalent) |

### 3.2 Height Budget in 3U Enclosure

```
133.5 mm   ← Enclosure internal height (3U)
 -50 mm    ← Heatsink (approximate fin height)
  -1.6 mm  ← Power board PCB
 -47 mm    ← PIM socket (~8 mm) + PIM board (38.5 mm vertical)
  -1.6 mm  ← TIM + mounting hardware
────────
  33.3 mm  ← Remaining clearance to enclosure lid
```

Adequate clearance (33 mm margin). The PIM stands vertically in the signal/driver zone of each power board, away from high-voltage components and within the forced-air cooling path.

> [!warning] Dimensions Corrected
> User's Guide DS50002853A (page 10) specifies PIM board dimensions as **51 mm (length) × 38.5 mm (width)**. When inserted vertically into the card-edge socket, the 38.5 mm dimension becomes the vertical height above the socket. Previous estimates of "~76 × 25 mm" and "~25 mm above board" were incorrect.

### 3.3 PIM Placement on Power Boards

**PFC Board (PFC-02):**
- PIM socket placed in Zone E, near gate driver area (signal zone, away from high-voltage switching nodes)
- PIM stands ~47 mm above board (51 × 38.5 mm board, 38.5 mm vertical)
- CAN transceiver (MCP2562FD) adjacent to PIM socket
- External CAN connector on board edge facing rear panel

**DAB Board (DAB-02):**
- PIM socket placed in output/signal zone near transformer/driver zone boundary (signal side)
- PIM stands ~47 mm above board (51 × 38.5 mm board, 38.5 mm vertical)
- CAN transceiver (MCP2562FD) adjacent to PIM socket
- External CAN connector on board edge facing front panel

## 4. Power Supply for PIM

The PIM requires 5V input on its VDD_PIM pin. On the original dev board, this comes from USB. In the PDU application:

| Board | 5V Source | Notes |
|-------|-----------|-------|
| PFC board | Small isolated DC-DC (24V→5V, e.g., R-78E5.0-0.5) + LDO if needed | ~0.5W PIM + ~0.2W CAN transceiver |
| DAB board | Same | ~0.5W PIM + ~0.2W CAN transceiver |

The existing 24V bus (WDR-120-24) feeds each board via P6 connector. A small 24V→5V step-down on each board powers the PIM and CAN transceiver.

## 5. PFC PIM Signal Requirements

| Signal | dsPIC Pin(s) | Function | Edge Connector? |
|--------|-------------|----------|-----------------|
| PG1H/PG1L | Fixed | Vienna Phase A PWM | TBD |
| PG2H/PG2L | Fixed | Vienna Phase B PWM | TBD |
| PG3H/PG3L | Fixed | Vienna Phase C PWM | TBD |
| AN0–AN2 | Fixed | Phase currents I_A, I_B, I_C | TBD |
| AN3–AN5 | Fixed | Grid voltages V_A, V_B, V_C | TBD |
| AN6 | Fixed | V_DC_bus | TBD |
| AN7–AN8 | Fixed | V_cap_top, V_cap_bot | TBD |
| AN9–AN12 | Fixed | V_aux_12V, V_aux_3V3, V_aux_5V, V_24V_bus | TBD |
| C1TX/C1RX | PPS | CAN-FD to MCP2562FD | TBD |
| FLT1 | Fixed | FAULT_PFC from LM393 | TBD |
| GPIO ×3 | PPS | Relay drives (RELAY_A/B/C_DRV) | TBD |
| GPIO ×1 | PPS | Contactor drive (CONT_DRV) | TBD |
| GPIO ×1 | PPS | Contactor aux feedback (CONT_AUX_FB) | TBD |
| GPIO ×3 | PPS | Module ID DIP switch (3-bit) | TBD |
| GPIO ×1 | PPS | Fan PWM output | TBD |

**Total PFC PIM pins needed:** ~30 signal + power/GND = within 60-pin budget

## 6. DAB PIM Signal Requirements

| Signal | dsPIC Pin(s) | Function | Edge Connector? |
|--------|-------------|----------|-----------------|
| PG1H/PG1L | Fixed | DAB Ph1 Primary | TBD |
| PG2H/PG2L | Fixed | DAB Ph1 Secondary | TBD |
| PG3H/PG3L | Fixed | DAB Ph2 Primary | TBD |
| PG4H/PG4L | Fixed | DAB Ph2 Secondary | TBD |
| PG5H/PG5L | Fixed | DAB Ph3 Primary | TBD |
| PG6H/PG6L | Fixed | DAB Ph3 Secondary | TBD |
| AN0 | Fixed | V_out | TBD |
| AN1 | Fixed | I_out | TBD |
| AN2–AN4 | Fixed | I_DAB_ph1/2/3 | TBD |
| C1TX/C1RX | PPS | CAN-FD to MCP2562FD | TBD |
| FLT1 | Fixed | FAULT_DAB from LM393 (OR'd 3 phases) | TBD |

**Total DAB PIM pins needed:** ~20 signal + power/GND = within 60-pin budget

## 7. Benefits vs. Custom Controller Board

| Aspect | Custom CTRL-01 | Dual MA330049 PIMs |
|--------|---------------|-------------------|
| PWM generators | 8 PGs shared (9 needed → hack required) | 8 PGs per PIM (3 for PFC, 6 for DAB) — no shortage |
| PWM signal path | 100–250 mm harness (S1, S2) | Direct plug-in (<5 mm) |
| ADC signal path | 100–250 mm harness | Direct plug-in (<5 mm) |
| Inter-stage comms | MSI mailbox (1 ms, zero jitter) | CAN-FD (1 ms, ~0.5 ms jitter) |
| CAN nodes per module | 1 | 2 (PFC + DAB) |
| Board design effort | Custom 4L board | Custom PIM-equiv (small 4L, 51×38.5 mm) + socket footprint on power boards |
| Production path | Same custom board | Custom PIM-equivalent from Rev A onward (single design, both roles) |
| Firmware | Single monolithic project | Two independent projects (PFC + DAB) |
| Cost delta @100 | Baseline | −$2 per module (custom PIM-equiv at $17.50 each) |
| Debugging | Single ICSP | Independent ICSP per PIM |

## 8. Risks

| Risk | Severity | Status | Mitigation |
|------|----------|--------|------------|
| **PG5 not on COTS MA330049 edge** | **Critical** | **RESOLVED** | Custom PIM-equiv routes all 8 PGs (PG1–PG8) to gold fingers. Both PFC and DAB use same custom board. |
| Edge connector doesn't expose all needed pins | High | **RESOLVED** | Custom PIM-equivalent PCB routes PG5 (RB8/RB9) plus PG7/PG8 to edge connector. Same Samtec MECF-30-01-L-DV-WT mating socket. |
| PIM is a dev tool, not production-qualified | — | **ELIMINATED** | Custom PIM-equiv replaces COTS dev board from Rev A. No prototype→production transition needed. |
| CAN latency between PIMs | Low | Accepted | Only outer loops cross boundary. Inner loops (140 kHz PFC, 100 kHz DAB) fully local. |
| CAN bus congestion (10 nodes, 5 modules) | Medium | Accepted | 35% utilization at 2 Mbps data phase. Can reduce intra-module rate if needed. |
| PIM height interferes with enclosure | Low | **Verified OK** | 47 mm above board + 52 mm heatsink = 99 mm < 133.5 mm (34 mm margin). |

## 9. Decision

> [!important] Pin Mapping Verification Complete (2026-02-26)
> The 60-pin edge connector has been verified against DS50002853A Table A-1. **PG5 (S1PWM5H/S1PWM5L on RB9/RB8) is NOT routed to the card-edge connector.** This is a confirmed showstopper for the DAB PIM, which requires 6 PWM generators (PG1–PG6).

**Decision:**
- **Both PFC and DAB PIMs:** Use a **single custom PIM-equivalent** board design for both roles. The custom board routes all 8 slave PWM generators (PG1–PG8) to the gold-finger edge, resolving the PG5 gap. Firmware determines the role (PFC uses PG1–PG3, DAB uses PG1–PG6) — no hardware variants needed.
- **COTS MA330049 retired:** The custom PIM-equiv costs ~$17.50 @100 vs ~$60 for the COTS dev board, saving **$85.00 per module** ($120 → $35 for 2× PIMs). This brings the dual-PIM architecture to **cost parity** with the former CTRL-01 board. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/04-Controller Board]] for full BOM.

**Architecture impact:** The dual-PIM concept remains valid. The Samtec MECF-30-01-L-DV-WT socket on both power boards is unchanged. The custom PIM uses the same dsPIC33CH512MP506, same 51 × 38.5 mm form factor, same card-edge interface, but with all 8 PGs routed plus the standard analog/digital/CAN signals.

## References

- Microchip DS50002853A — dsPIC33CH512MP506 Digital Power PIM User Guide
- Samtec MECF series — Card-Edge Socket datasheet
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] — Firmware split between PFC and DAB PIMs
- [[__Workspaces/Energy/PDU/PDU-ST/docs/07-PCB-Layout/00-Board Partitioning]] — Board architecture with dual-PIM integration

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-26 | Manas Pradhan | Initial evaluation for dual-PIM controller architecture |
