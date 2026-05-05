---
tags: [pdu-micro, research, DAB, Microchip, SiC, reference-design, DS70005603A, dsPIC33CK, authoritative]
created: 2026-04-22
status: approved
---

# Microchip 11 kW dsPIC33 DAB Demonstration Application (DS70005603A)

> [!summary] Authoritative DC-DC Per-Leg Reference
> The Microchip 11 kW dsPIC33 DAB Demonstration Application (document **DS70005603A**, 2025) is the authoritative per-leg reference for the PDU-Micro-30KW DC-DC stage. The 30 kW module uses **three copies** of this design, bus-paralleled and PWM phase-shifted 120°, to deliver 30 kW total with triplen-ripple cancellation, degraded-mode operation, and an output ceiling of 900 V (covers 400 V- and 800 V-class EVs).
>
> This note summarizes the reference, identifies the subset used per leg, and enumerates the deltas introduced by integrating three legs into a single module with a supervisor MCU.

> [!info] PDU-Micro Divergence (Rev 1.1, 2026-04-22)
> DS70005603A specifies a **PIC16F1764 primary-side aux MCU** on each leg, coupling V_BUS across the isolation barrier via a 10 kHz PWM + TLP2770E optocoupler + RC LPF + MCP6V91 op-amp chain (§4.1). **PDU-Micro does not use this chain** — all three DAB legs are bus-paralleled on the same 750 V DC link, and the PFC already measures that bus as its own regulation target and broadcasts it on intra-module CAN-FD. Per-leg primary-side V_BUS sense is therefore redundant and retired on all 3 legs (−3× MCU, −3× opto, −3× op-amp, XC8 toolchain retired). The description below is preserved verbatim as a reference for the Microchip design; lines describing the PIC16F1764/TLP2770E chain are **not** applied to PDU-Micro hardware. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] §4.3.

---

## 1. Reference Design Identity

| Field | Value |
|---|---|
| Document | **DS70005603A** — "11kW dsPIC33 Dual Active Bridge Demonstration Application — User Guide" |
| Publication | Microchip Technology Inc., 2025 |
| Primary MCU | dsPIC33CK256MP506 (on DP-PIM board) |
| Primary-side aux MCU | PIC16F1764 |
| Eval kit | EV66A94A (DAB Demonstration Development Board) + dsPIC33CK256MP506 DP-PIM + 2× SiC FET PIM |
| Target application | Automotive on-board charger (OBC); also industrial/telecom HVDC |
| Power flow | Bidirectional (hardware); single-direction control demonstrated |
| Useful links referenced in DS70005603A |  |
| - 11 kW DAB DC-DC Demo Landing Page | Microchip.com dev tool page for EV66A94A |
| - dsPIC33CK256MP506 DP-PIM User Guide | Microchip DS reference |
| - dsPIC33CK256MP506 Data Sheet | Microchip product page |
| - SiC FET PIM User Guide | Microchip DS reference |

---

## 2. Electrical Characteristics (from DS70005603A §1)

| Parameter | Unit | Min | Nom | Max |
|---|---|---|---|---|
| Input Working Voltage Range | V | 200 ¹ | 750 | 850 |
| Operating Input Voltage Range (full power) | V | 700 | 750 | 850 |
| Output Current | A | 0 | — | 27 ² |
| Output Power | kW | — | — | 10.8 |
| Output Voltage | V | — | 400 or 800 ³ | 950 ⁴ |
| Switching Frequency PWM | kHz | 65 | 100 | 230 |

**Notes (per DS70005603A):**
1. With external 24 V aux supply, power stage can operate from 0 V.
2. Max current at V_OUT = 400 V. For V_OUT > 400 V, I_OUT(MAX) is power-limited.
3. 400 V or 800 V EV battery system nominal voltage.
4. Overvoltage threshold.

### 2.1 Interpretation for PDU-Micro per-leg

Three copies of this design, sharing input and output DC buses, are phase-shifted 120° by the supervisor MCU. Per-leg duty in PDU-Micro:

| PDU-Micro per-leg target | Value | Reference mapping |
|---|---|---|
| Power | 10 kW nominal | Below 10.8 kW rated |
| Input (from PFC bus) | 750 V nominal, 700–850 V full-power | Matches nominal exactly |
| Output | 150–900 V | Covered by 950 V OVP; 400 V and 800 V nominal both supported |
| Output current | 0–20 A per leg at full module current share | Within 27 A cap |
| Switching freq | 100 kHz nominal | Matches |
| Modulation | SPS baseline, DPS optional | Reference uses SPS |

---

## 3. Theory of Operation (DS70005603A §2)

The DAB operates as an AC-coupled power-transfer stage through a series inductance `L` between two active H-bridges. Power transfer is governed by the phase displacement θ between primary and secondary square-wave voltages V_1 and V_2:

```
            n · V_BUS · V_OUT
      P =  ───────────────── · D · (1 − D)
            2 · F_sw · L
```

where `D = θ / π`. For SPS (single phase shift) modulation, both bridges run 50% duty with a fixed phase offset; power magnitude and direction are controlled by θ alone.

Key properties (DS70005603A §2.2):
- **Gyrator behavior.** Output acts as a current source proportional to V_BUS, decoupled from V_OUT by the series inductance. Enables wide buck/boost range without transformer-ratio constraints.
- **Natural paralleling.** Gyrator output allows multiple DAB stages to be tied in parallel — foundational for our 3-leg interleave.
- **Soft switching.** ZVS achievable across most of the operating range with adaptive F_sw + SPS phase-shift.
- **Bidirectional.** Reverse θ → reverse power flow. Hardware capable, firmware-gated.

---

## 4. System Overview (DS70005603A §4, Figure 4-1)

### 4.1 Power Stage (per leg)

```
V_PFC (750 V) ──┬── C_bulk ──┬── Primary HF HB × 2 (4× MSC025SMA120B4) ──┐
                │            │                                           │
                │            └──────────── TR_primary CT ────────────    │
                │                                                        │
                │                                                        Shim Choke (47 µH)
                │                                                         + Main TX (Payton)
                │                                                        │
                │            ┌── TR_secondary CT ──────────              │
                │            │                                           │
V_OUT (150-900V)┴─ C_bulk ──┴── Secondary HF HB × 2 (4× MSC025SMA120B4) ──┘
```

Per-leg power stage ingredients (DS70005603A Figure 4-1):
- **4× MSC025SMA120B4** primary FETs, 2 half-bridges
- **4× MSC025SMA120B4** secondary FETs, 2 half-bridges
- **8× MCP14C1SS050** isolated gate drivers
- **Shim choke** (storage inductor) — Payton 63296, 47 µH, 31 A peak
- **Main power transformer** — Payton 63166, 20:14 turns, 2 mH primary, 30 µH leakage, 4 kV
- **V_PFC sense** — PIC16F1764 on primary, TLP2770E opto, RC LPF on secondary, dsPIC33CK ADC
- **V_BATT sense** — on-board resistive divider, MCP6V91 op-amp
- **Primary + secondary current transformers** — 2× CST2020-100L (Coilcraft), 100:1
- **Battery current sensor** — MCR1101-50-3 AMR, ±30 A, 1000 V isolation

### 4.2 Primary (Bus) Voltage Sensing (DS70005603A §4.1)

Because the dsPIC33CK sits on the secondary side, V_BUS sensing must cross the isolation barrier. The reference uses:
1. PIC16F1764 on primary reads V_BUS via its on-board ADC (100 µs period).
2. PIC16F1764 modulates a PWM duty cycle proportional to V_BUS (10 kHz, 5–95% range, K_v ≈ 0.91 V/400 V).
3. TLP2770E optocoupler (5 kV, 10 Mbps push-pull) carries the PWM across the barrier.
4. Secondary-side 2 kHz RC low-pass + op-amp (MCP6V91) converts PWM to analog for the dsPIC33CK ADC.

### 4.3 Current Sensing (DS70005603A §4.2)

- **Primary TX current**: CST2020-100L (100:1), burden to 76.2 mV/A. Bridge-rectified on secondary side. Used for overcurrent protection.
- **Secondary TX current**: CST2020-100L (100:1), 60.19 mV/A. Used for overcurrent protection.
- **Bandwidth** requirement: 500 kHz, <200 ns propagation delay, 4 kV isolation.

### 4.4 Battery Current Sense (DS70005603A §4.3)

- **MCR1101-50-3** AMR sensor. ±30 A range, 0–3.3 V output, 1000 V working isolation. 100 kHz bandwidth, ~1 W max power. RC pole at 7.2 kHz filters switching ripple before ADC.

### 4.5 Power Transformer (DS70005603A §4.4, Table 4-2)

Payton 63166 (2335 Rev00):

| Spec | Value |
|---|---|
| Primary inductance | 2 mH ±5% |
| Leakage inductance | ≤30 µH |
| Volt-second product | 3920 Vµs |
| Turns ratio | 1.35:1 – 1.45:1 (Payton 63166 is 20:14 ≈ 1.43) |
| Coupling capacitance | ≤50 pF |
| Primary current | 22 A RMS @ 100 kHz |
| Secondary current | 31 A RMS @ 100 kHz |
| Isolation (primary ↔ secondary) | 4 kV RMS |
| Working frequency | 65–230 kHz |
| Power loss | ≤300 W |

Rationale: turns ratio picks the unity operating point (peak η) at V_BUS / (V_OUT_min + V_OUT_max)/2. For our 150–900 V range at 750 V bus, unity around 400 V; for 800 V-class charging at 750 V out, operating near unity.

### 4.6 Shim Inductor (DS70005603A §4.5, Table 4-3)

Payton 63296 (2409 Rev01):

| Spec | Value |
|---|---|
| Inductance | 47 µH ±5% @ 31 A peak |
| Current RMS | 20 A |
| Current peak-to-peak | 62 A @ 100 kHz |
| Parasitic capacitance | ≤50 pF |
| Voltage sustain | 2000 V |
| Working frequency | 65–230 kHz |
| Power loss | ≤30 W |

Design note: total series inductance is L_total = L_shim + L_leakage = 47 + 30 = 77 µH (per DS70005603A §4). L_shim / L_leakage ≈ 2:1 by Microchip design guidance.

### 4.7 Inductance Calculation (DS70005603A §4.6)

The DAB behaves as a gyrator. Maximum power at θ = 90° (D = 0.5). For lossless approximation (P_MAX_IN = P_MAX_OUT):

```
                nV_1 V_2
    P_MAX =  ─────────────
              8 · L · F_sw
```

Gyrator resistance R = (1/N) · 8 · F_sw · L. L sized for required I_OUT at nominal V_IN and F_sw, with 3% loss margin.

### 4.8 Aux Power Architecture (DS70005603A §4.7, Figure 4-7)

Per-leg auxiliary supply chain:

```
V_BUS (200–900 V) ──► UCC28600 flyback ──► 24 V / 1 A (primary-referenced)
                                │
                                ├─► 12 V bias winding → PIC16F1764 + TLP2770E (primary aux)
                                │
                                └─► 24 V → fans, aux I/O
                                    │
                                    └─► MIC2176 buck → 5 V / 2 A ──┬─► dsPIC33CK DP-PIM
                                                                    │
                                                                    └─► 4× SiC PIMs (gate drivers)
                                    └─► MCP1801 LDO → 3V3 / 150 mA ──► Current sensors

Isolation: 4 kV reinforced (primary ↔ secondary), matches main transformer.
```

Rail summary (DS70005603A Table 4-4):

| Rail | V_in range | Topology | I_out | P_out | Part |
|---|---|---|---|---|---|
| 24 V | 200–900 V | Flyback | 1 A | 24 W | UCC28600 |
| 5 V | 7–30 V | Sync buck | 2 A | 10 W | MIC2176 |
| 3.3 V | 4–10 V | LDO | 150 mA | 0.5 W | MCP1801 |

---

## 5. Bill of Materials Highlights (DS70005603A Appendix C)

### 5.1 SiC + Passives

| Qty | Part | Function |
|---|---|---|
| 8 | MSC025SMA120B4 (Microchip) | 1200 V / 25 mΩ SiC FET (primary + secondary FBs) |
| 1 | Payton 63166 | Main power transformer |
| 1 | Payton 63296 | Shim inductor |
| 2 | CST2020-100L (Coilcraft) | 100:1 current transformers |
| 8 | MCP14C1SS050 | Isolated gate drivers |
| Varies | 14× C228 1500 V 0.033 µF + 20× C401 100 V 1.8 µF + many small | Primary/secondary decoupling and snubber caps |
| 4 | 1.5 kVDC C505 film 10 nF | Primary–secondary CY isolation |

### 5.2 Control and Aux

| Qty | Part | Function |
|---|---|---|
| 1 | dsPIC33CK256MP506 on DP-PIM | Main controller (secondary) |
| 1 | PIC16F1764 (U207) | Primary V_BUS sense aux MCU |
| 1 | TLP2770E (U208) | Primary → secondary V_BUS optocoupler |
| 1 | UCC28600D (U200) | Flyback controller |
| 1 | MIC2176 (U205) | 5 V buck |
| 1 | MCP1801 (U206) | 3V3 LDO |
| 1 | ATA6563 (U600) | CAN-FD transceiver |
| 1 | MCP6V91 (U100) | V_BATT sense op-amp |
| 1 | TLV431BSN1 (U204) | Voltage reference |
| 1 | MCR1101-50-3 (U500) | AMR battery current sensor |

### 5.3 Mechanical / Safety

- 1× MECH HW FUSE HOLDER (0751.0505) + 1× F400 20 A 1 kVDC fuse + 1× F501 30 A 1 kVDC fuse
- 1× FK243MI247V Fischer Elektronik heatsink (TO-247 form)
- 1× LAIRD THER-T-LARGE thermal insulator tube

---

## 6. Per-Module Integration (PDU-Micro Deltas)

### 6.1 What we copy verbatim from DS70005603A (×3)

- Entire power stage BOM per leg (SiC FETs, gate drivers, magnetics, CTs, bulk caps, snubbers, aux supplies)
- V_BUS sense chain (PIC16F1764 + TLP2770E + MCP6V91 on each leg)
- V_BATT / I_BATT sense chain (MCR1101 on each leg battery return — note: three legs share a common battery bus, so in practice we instrument only the *aggregate* output MCR1101 once; per-leg MCR1101 kept for share balancing)
- Per-leg firmware from Microchip reference — identical across all 3 legs, differentiated at runtime by a 2-bit leg-ID pin

### 6.2 What we add

- **DC-DC Supervisor MCU** — 1× extra dsPIC33CK256MP506 on Controller board. CC/CV outer loop, leg setpoint arbitration, 120° phase distribution (CAN-FD + SPI SYNC edge), fault aggregation.
- **Inter-leg SYNC signal** — supervisor generates a 100 kHz SPI CS-edge (or dedicated GPIO pulse) that each leg's dsPIC33CK uses to align its PWM base phase. CAN-FD heartbeats (1 kHz) carry slow drift correction.
- **Shared output cap bank** — single 300–500 µF film/electrolytic hybrid bank downstream of all 3 legs. Triplen cancellation means RMS ripple is ~40% of one leg's ripple.
- **Shared DC bus connection** — three legs bus-parallel on the PFC-side capacitor bank.
- **Degraded-mode logic** — supervisor FSM arbitrates continued operation at 20 kW on 2 legs or 10 kW on 1 leg following a per-leg fault.

### 6.3 What we change

- **F_sw** — DS70005603A nominal 100 kHz retained. Per-leg adaptive range 65–230 kHz preserved.
- **V_BATT range** — reference supports 400 V or 800 V nominal; we use full 150–900 V. Turns-ratio (Payton 63166) handles both ends with gyrator flexibility; derate at 150 V low end.
- **I_OUT per leg** — 20 A nominal per leg (full-module at 60 A / 3); reference rates 27 A.
- **Battery current path** — 3 legs' secondaries bus-parallel on a shared output. Each leg's local MCR1101 is used for share balancing; a fourth MCR1101 on the aggregate output confirms total I.

### 6.4 What we do *not* need from DS70005603A

- Standalone HMI LEDs / Reset button (only on supervisor, not per leg)
- SMA test points for manual bring-up (retained on a single bring-up board only)
- USB/UART debug on each leg (kept on supervisor; legs are CAN-FD accessible)

---

## 7. Key Reference Sections (DS70005603A) and Where They Land in Our Spec

| DS70005603A section | Our spec landing |
|---|---|
| §1 Electrical Characteristics | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] §4.3 |
| §2 Theory Of Operation | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/DAB/03-DAB Power Transfer Analysis]] |
| §3 Key Features | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/07-PCB-Layout/DCDC/__init]] |
| §4.1 V_BUS sensing | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/06-ADC Pipeline and DMA Configuration]] |
| §4.2 Current sensing | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/06-ADC Pipeline and DMA Configuration]] |
| §4.3 Battery current sense | Same as above |
| §4.4 Power transformer | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/02-Magnetics Design]] |
| §4.5 Shim inductor | Same as above |
| §4.6 Inductance calculation | Same as above |
| §4.7 Aux power | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/Components/03-DAB Board]] |
| Appendix A Schematics | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/07-PCB-Layout/DCDC/02-Power Loop Analysis]] |
| Appendix C BOM | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/07-BOM and Cost Analysis]] |

---

## 8. Known Gaps vs DS70005603A

- The reference ships with a PIC16F1764 on primary for V_BUS. → **Decided in Rev 1.1 (2026-04-22):** primary-side V_BUS sense chain (PIC16F1764 + TLP2770E + MCP6V91 + RC LPF) removed on all 3 legs. V_BUS sourced from PFC intra-module CAN-FD broadcast (the 3 legs share the same 750 V DC link). Saves 3× MCU + 3× opto + 3× op-amp and retires the XC8 toolchain. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] §4.3.
- Microchip's recommended inrush limiter is passive only ("no inrush current control is provided"). Per-module inrush is handled at the AC-Entry / cabinet MCB level. Per-leg bring-up uses the 1 V/ms slew cap.
- Thermal data for a 3-leg collective heatsink is not in the reference; extrapolated from single-leg 300 W worst-case TX loss + FET losses in [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]].

---

## 9. Procurement

- **Microchip EV66A94A DAB Demo Board** — order 1× for leg-level bring-up (firmware port, magnetics characterization, ZVS boundary verification). See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-PM/Epics/EP-01 Design Review and Procurement]].
- **dsPIC33CK256MP506 DP-PIM** — ships with the demo board; additional units from Microchip direct.
- **SiC FET PIM** — 2× per demo board (1 primary + 1 secondary).
- **Payton 63166 main TX + Payton 63296 shim** — long-lead items; early PO recommended.

---

## 10. References

- **DS70005603A** — 11 kW dsPIC33 DAB Demonstration Application User Guide, Microchip Technology Inc., 2025 *(primary reference; local copy at [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/11kW-dsPIC33-DAB-Demonstration-Application-User-Guide-DS70005603]] — add once uploaded)*
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/08-Microchip DAB Reference Design]] — prior DAB reference (un-archived in Rev 1.0)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/09-Microchip DAB Firmware Reference]] — prior DAB firmware reference (un-archived in Rev 1.0)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] — Rev 1.0 verdict reversal
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/Common/03-Microchip SiC Device Selection]] — MSC025SMA120B4 rationale
- [[16-dsPIC33CK Controller Architecture]] — supervisor + leg partition

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 1.0 | 2026-04-22 | Manas Pradhan | Initial — authoritative per-leg reference anchor for Rev 1.0 DAB migration. Covers DS70005603A §1–4 + Appendix C; enumerates PDU-Micro per-module deltas (supervisor, inter-leg sync, shared buses, degraded mode). |
| 1.1 | 2026-04-22 | Manas Pradhan | Added PDU-Micro divergence callout at top: primary-side V_BUS sense chain (PIC16F1764 + TLP2770E + MCP6V91 + RC LPF, DS70005603A §4.1) not used — V_BUS arrives on intra-module CAN-FD from PFC. §8 (Gaps) updated: decision recorded (was "deferred to Rev 1.1 cost-down pass"). Body text describing the Microchip reference retained verbatim. |
