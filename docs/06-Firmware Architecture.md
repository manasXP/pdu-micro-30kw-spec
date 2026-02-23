---
tags: [PDU, firmware, dsPIC33CH, HS-PWM, Vienna-PFC, DAB, control]
created: 2026-02-22
---

# 06 – Firmware Architecture: dsPIC33CH512MP506 Control of Vienna PFC + 3-Phase Interleaved DAB

This document covers the complete firmware design for the 30 kW PDU using the dsPIC33CH512MP506 dual-core DSC to control a Vienna rectifier PFC front-end followed by a 3-phase interleaved DAB (Dual Active Bridge) DC-DC stage.

---

## 1. dsPIC33CH512MP506 HS-PWM Resource Map

### 1.1 HS-PWM Architecture

- dsPIC33CH512MP506 dual-core: Master (100 MIPS, 200 MHz Fcy) and Slave (100 MIPS)
- High-Speed PWM module: 8 PWM generators (PG1–PG8), each with 2 outputs (PGxH/PGxL)
- Resolution: 250 ps (4 GHz effective clock via PWM clock divider)
- 16 total PWM outputs
- Independent or complementary mode per generator
- Dead-time: programmable per generator (PGxDT register)
- ADC triggers: each PG can trigger ADC at configurable compare event
- Fault inputs: up to 4 per PG (FLTx pins mapped in PGxFPCI register)

### 1.2 Dual-Core Resource Allocation

**Slave Core → PFC Control (PG1–PG3):**

| PWM Gen | Output Pair | Function | Switching Freq |
|---------|-------------|----------|----------------|
| PG1 | PG1H / PG1L | Vienna Phase A (S_A+, S_A−) | 140 kHz |
| PG2 | PG2H / PG2L | Vienna Phase B (S_B+, S_B−) | 140 kHz |
| PG3 | PG3H / PG3L | Vienna Phase C (S_C+, S_C−) | 140 kHz |

- Dead-time: ~200 ns (SiC MOSFET in MSCSM120VR1M16CTPAG module)
- Phase interleaving: PG1/PG2/PG3 synchronized with 120° offset via MPHASE register
- Duty cycle updated each PWM period by slave core current-loop ISR

**Master Core → DAB Control (PG4–PG8):**

DAB has 3 phases, each with primary and secondary full bridges. Each full bridge needs 2 complementary pairs (4 switches total), but since DAB uses 50% duty cycle with phase-shift between primary and secondary, we need:

- PG4: DAB Phase 1 primary H-bridge (PG4H/PG4L = leg A)
- PG5: DAB Phase 1 secondary H-bridge (PG5H/PG5L = leg B) — phase-shifted relative to PG4
- PG6: DAB Phase 2 primary (120° offset from PG4)
- PG7: DAB Phase 2 secondary (phase-shifted relative to PG6)
- PG8: DAB Phase 3 primary (240° offset from PG4)

> [!note] PWM resource constraint
> With 8 PWM generators and 3 DAB phases needing 4 legs each (12 PWM pairs needed vs 5 available for DAB), the implementation uses PG4–PG8 as follows: Each DAB phase primary bridge uses one PG in complementary mode; the secondary bridge of phases 1–2 each use one PG; phase 3 secondary shares timing with PG8 using the SWAP output feature. Alternatively, external gate driver logic can derive the secondary bridge signals from the primary with a programmable delay. The exact mapping depends on final gate driver IC selection.

| PWM Gen | Function | Switching Freq |
|---------|----------|----------------|
| PG4 | DAB Ph1 Primary H-bridge | 100 kHz (fixed) |
| PG5 | DAB Ph1 Secondary H-bridge | 100 kHz (phase-shifted) |
| PG6 | DAB Ph2 Primary | 100 kHz |
| PG7 | DAB Ph2 Secondary | 100 kHz |
| PG8 | DAB Ph3 Primary + Secondary | 100 kHz |

- Dead-time: 100–200 ns per leg
- Phase-shift control: PHASE register on secondary PGs controls φ (power transfer angle)
- Fixed frequency (100 kHz) — power controlled by phase shift, not frequency
- 120° interleaving between phases via MPHASE registers

### 1.3 Inter-Core Communication

- Mailbox system: MSI (Master-Slave Interface) with 16 mailbox registers
- Slave→Master: PFC status (V_bus, I_phase_rms, PFC_state, fault_flags)
- Master→Slave: V_bus setpoint, enable/disable, fault commands
- Mailbox protocol at 1 kHz update rate
- FIFO interrupt on data ready

---

## 2. ADC Requirements

### 2.1 dsPIC33CH ADC Architecture

- Each core has its own dedicated ADC module
- Slave core: 12-bit SAR ADC, up to 3.5 Msps, multiple S&H channels
- Master core: 12-bit SAR ADC, up to 3.5 Msps
- PWM-triggered conversions: each PG can trigger ADC via ADTRG event
- Shared ADC channels can be assigned to either core

### 2.2 Signal List and ADC Allocation

**Slave Core (PFC):**

| Signal | Description | Sample Rate | Trigger |
|--------|-------------|-------------|---------|
| I_A | Phase A current | 140 kHz | PG1 center-of-PWM |
| I_B | Phase B current | 140 kHz | PG2 center-of-PWM |
| I_C | Phase C current | 140 kHz | PG3 center-of-PWM |
| V_DC_bus | PFC bus voltage | 140 kHz | PG1 trigger |
| V_A, V_B, V_C | Grid voltages | 140 kHz | PG1 trigger |
| V_cap_top, V_cap_bot | DC-link cap voltages | 1 kHz | Timer |

**Master Core (DAB):**

| Signal | Description | Sample Rate | Trigger |
|--------|-------------|-------------|---------|
| V_out | Output voltage | 100 kHz | PG4 trigger |
| I_out | Output current | 100 kHz | PG4 trigger |
| I_DAB_ph1-3 | DAB phase currents | 100 kHz | PG4/6/8 triggers |

**Background (either core):**

| Signal | Description | Rate |
|--------|-------------|------|
| T_SiC_PFC | PFC module NTC | 100 Hz |
| T_SiC_DAB | DAB heatsink NTC | 100 Hz |
| T_magnetics | Transformer NTC | 100 Hz |
| T_ambient | Inlet air | 10 Hz |
| V_aux_12V | Aux rail monitor | 100 Hz |

### 2.3 ADC Triggering

- PWM generators have dedicated ADC trigger outputs (ADTRGx)
- PFC: center-of-PWM sampling for average current sensing
- DAB: trigger at start of switching period for voltage/current sampling
- Background: timer-triggered scan mode

---

## 3. Microchip Reference Firmware Architecture

### 3.1 Software Layer Structure

Based on Microchip MSCSICPFC/REF5 (PFC) and 11kW DAB demo (DS70005603):

```
Slave Core (PFC Control)
├── PFC Current Control ISR  [140 kHz, ~2 µs budget]
│   ├── ADC readback (phase currents, bus voltage, grid voltages)
│   ├── Clarke / Park transforms (abc → αβ → dq)
│   ├── SRF-PLL update (grid angle θ)
│   ├── d-axis and q-axis current PI controllers
│   ├── Inverse Park + SVM
│   └── HS-PWM duty update (PG1/PG2/PG3)
│
├── Bus Voltage Loop  [1 kHz, outer loop]
│   ├── V_DC filtered (2nd-order IIR)
│   ├── Voltage PI → I_d* reference
│   └── Anti-windup
│
└── Neutral Point Balance  [1 kHz]
    └── V_cap differential P → modulation offset

Master Core (DAB + System)
├── Application State Machine  [1 kHz main loop]
├── DAB Phase-Shift Control ISR  [100 kHz]
│   ├── ADC readback (V_out, I_out, I_phase)
│   ├── CC/CV outer loop → phase-shift command φ*
│   ├── Phase-shift update (PGx PHASE register)
│   └── Current balancing across 3 phases
│
├── CAN-FD Communication  [10 ms broadcast]
├── OCPP/ISO 15118 Interface (via CAN to SECC)
├── Thermal Management  [100 Hz]
└── Fault Coordination (both cores)
```

### 3.2 ISR Timing Budget

| ISR | Core | Trigger | Period | Est. Execution |
|-----|------|---------|--------|----------------|
| PFC_CurrentControl | Slave | PG1 period | 7.14 µs (140 kHz) | 2.0–2.5 µs |
| BusVoltage_Loop | Slave | Timer | 1 ms | 0.5 µs |
| DAB_PhaseShift_ISR | Master | PG4 period | 10 µs (100 kHz) | 1.5–2.0 µs |
| CAN_Rx_ISR | Master | CAN-FD Rx | On demand | 0.3 µs |
| Fault_ISR | Both | PWM FLT | On demand | 0.1 µs (HW) |

At 100 MIPS, 140 kHz ISR with 2.5 µs execution = 35% of slave core CPU. Master core: 100 kHz ISR with 2 µs = 20%. Both within budget.

---

## 4. Vienna PFC Digital Control

### 4.1 dq-Frame Current Control

Same control structure as before but running on slave core:
- I_d controls active power, I_q = 0 for unity PF
- Clarke→Park→PI→InversePark→SVM→PWM duty update
- Decoupling terms: V_d* = V_d_PI - ω·L·I_q + V_d_grid, etc.

Typical PI gains (140 kHz sampling, L_boost ≈ 200 µH, 700–920 V bus):

| Loop | Bandwidth | K_p | K_i |
|------|-----------|-----|-----|
| d-axis current | 2–4 kHz | 0.8–1.5 Ω | 1000–3000 rad/s |
| q-axis current | 2–4 kHz | 0.8–1.5 Ω | 1000–3000 rad/s |
| DC bus voltage | 20–50 Hz | 0.01–0.05 | 5–20 rad/s |

> [!note] Bandwidth improvement
> Higher current loop bandwidth possible (vs STM32 design) due to 140 kHz vs 48–65 kHz sampling.

### 4.2 Software PLL (SRF-PLL)

Same SRF-PLL structure; runs on slave core at 140 kHz sample rate.

### 4.3 Bus Voltage Loop

- Target: 700–920 VDC (variable per output demand, see [[01-Topology Selection]])
- Slave core computes, sends V_bus measurement to master via mailbox
- Neutral point balance: same P-controller algorithm

---

## 5. DAB Phase-Shift Control

### 5.1 Phase-Shift Modulation via HS-PWM PHASE Register

The DAB is controlled by **phase-shift modulation (PSM)**. Power transfer is set by the phase angle φ between primary and secondary H-bridges. In the dsPIC33CH, this maps directly to the PHASE register of the secondary bridge PWM generators.

**Phase-shift to power relationship:**

```
P = (n · V1 · V2 · φ · (π − |φ|)) / (2π² · fs · Ls)

Where:
  n = transformer turns ratio
  V1 = primary voltage (V_bus)
  V2 = secondary voltage (V_out)
  φ = phase shift angle (radians, −π to +π)
  fs = switching frequency (100 kHz, fixed)
  Ls = series inductance (power transfer element)
```

**PHASE register update:**

```
PHASE_ticks = φ / (2π) × PGxPER
```

Write PGxPHASE for the secondary bridge PGs. The HS-PWM module automatically shifts the secondary outputs relative to the primary.

### 5.2 CC/CV Outer Loop

The DAB operates in CC (constant current) or CV (constant voltage) mode:

```
CV mode: V_out* → [PI] → Δφ → φ = φ_nom + Δφ → PHASE register update
CC mode: I_out* → [PI] → Δφ → φ = φ_nom + Δφ → PHASE register update
Mode select: same as before (I_out > I_limit → CC; V_out > V_limit → CV)
```

| Parameter | Value |
|-----------|-------|
| Outer loop bandwidth | 500 Hz – 2 kHz |
| Phase-shift range | 0 to π/2 (unidirectional) |
| K_p (voltage loop) | 0.001–0.01 rad/V |
| K_i | 1–10 rad/s |
| Anti-windup | Clamp integrator when φ hits min/max |
| Sample rate for V_out/I_out | 100 kHz (PG4 period event) |

### 5.3 Phase Interleaving (Fixed Frequency)

Unlike LLC (variable frequency interleaving is complex), DAB at fixed frequency has trivially maintained 120° phase offset:

```
PG4 MPHASE = 0                    (Phase 1, 0°)
PG6 MPHASE = PGxPER / 3           (Phase 2, 120°)
PG8 MPHASE = 2 × PGxPER / 3       (Phase 3, 240°)
```

These are set once at initialization and never change (fixed frequency). No atomic multi-register update needed (unlike LLC where all period registers changed on every frequency step).

### 5.4 Light-Load Operation (< 3 kW)

At light load, the DAB phase shift becomes very small, reducing efficiency. Two strategies:

**Phase-shift reduction with ZVS monitoring:**
- Minimum phase shift for ZVS: φ_min ≈ 0.05 rad (depends on Ls, dead-time, Coss)
- Below φ_min: pulse-skipping mode (skip N switching cycles out of M)
- Pulse-skip ratio controlled by outer voltage loop

**Pulse-skipping implementation:**
- Use HS-PWM IOCON register to disable/enable outputs on a cycle-by-cycle basis
- No hardware burst mode controller needed (unlike HRTIM BMC)
- Software manages skip pattern in DAB ISR

---

## 6. Inter-Module CAN Protocol (5-Module Stacking)

### 6.1 Physical Layer

| Parameter | Value |
|-----------|-------|
| Interface | dsPIC33CH CAN-FD peripheral |
| Bit rate | 500 kbps nominal (data phase 2 Mbps for CAN-FD) |
| Topology | Daisy-chain bus, 120 Ω termination |
| Frame format | CAN 2.0B or CAN-FD |

### 6.2 CAN Frame Structure

Same frame structure and current-sharing strategy as before — the CAN protocol is controller-agnostic. See [[05-CAN Master and Module Stacking]] for full details.

### 6.3 Current-Sharing Strategy

Same droop-based active current sharing. Master computes I_avg, broadcasts I_ref/V_ref every 10 ms.

---

## 7. Protection Implementation

### 7.1 Hardware Protection (< 1 µs response)

The dsPIC33CH uses analog comparators and PWM fault inputs instead of HRTIM FLT:

| Protection | Mechanism | Threshold | Response | PWM Fault Input |
|------------|-----------|-----------|----------|-----------------|
| OCP — PFC | Comparator → FLT pin | 1.3× rated (78 A peak) | < 200 ns | PGxFPCI → all PFC PGs idle |
| OCP — DAB | Comparator → FLT pin | 2× rated peak | < 200 ns | PGxFPCI → DAB PGs idle |
| OVP — DC bus | Comparator → FLT pin | 966 V (920 × 1.05) | < 1 µs | All PGs idle |
| OVP — output | Comparator → FLT pin | 1050 V | < 1 µs | DAB PGs idle |
| DESAT — DAB secondary | Gate driver DESAT output → FLT | Shoot-through detect | < 1 µs | DAB PGs idle |

**PWM fault response:**
- **Cycle-by-cycle (CBC):** output forced idle for one period, auto-resets
- **Latch:** output forced idle until firmware clears FLTSTAT bit
- DESAT detection is new for DAB (active secondary switches vs passive diodes in LLC)

### 7.2 Firmware Protection

Same firmware protection structure, replacing HAL_GetTick() with dsPIC timer APIs. Thermal derating, UVP, phase loss, CAN timeout all unchanged in logic.

### 7.3 Soft-Start and Inrush

- Pre-charge: same NTC thermistor circuit
- PFC soft-start: ramp I_d* from 0 over 200 ms (slave core)
- DAB soft-start: ramp φ from 0 to target over 500 ms (NOT frequency ramp — phase-shift ramp)
- Total startup: ≤ 6 s (per project spec)

---

## 8. OCPP 1.6 and ISO 15118 Interface

Same architecture — PDU module does not run OCPP/ISO 15118 directly. Internal CAN messages from SECC/charger controller to PDU modules unchanged. Controller-agnostic.

---

## 9. Firmware Implementation Checklist

- [ ] HS-PWM clock configuration at startup (ACLKCON, MCLKCON registers)
- [ ] ADC calibration (self-calibration on both cores)
- [ ] SRF-PLL pre-lock sequence on slave core
- [ ] DAB soft-start: begin at φ = 0 and ramp up toward φ_target
- [ ] MPHASE registers set for 120° interleaving
- [ ] PWM fault inputs tested in hardware
- [ ] Inter-core mailbox protocol verified (MSI registers)
- [ ] CAN-FD baud rate configuration and node ID read
- [ ] NTC thermistor lookup table
- [ ] State machine fault logging to NVM
- [ ] MPLAB X project with MCC configuration

---

## References

- [[01-Topology Selection]] — Vienna PFC + DAB topology rationale
- [[02-Magnetics Design]] — DAB transformer and series inductance
- [[03-DAB Power Transfer Analysis]] — Power transfer equation and ZVS boundary
- [[04-Thermal Budget]] — Junction temperatures and derating
- [[05-Commercial Reference Designs Survey]] — Microchip MSCSICPFC/REF5, 11kW DAB Demo
- [[10-Microchip Vienna PFC Reference Design]] — MSCSICPFC/REF5 detailed analysis
- [[08-Microchip DAB Reference Design]] — DS70005603 detailed analysis
- [[06-dsPIC33CH Controller Architecture]] — Dual-core architecture, PWM resource map

**Implementation detail sub-documents** (see [[06-Firmware-Design/__init|06-Firmware Design]]):
- [[01-Application State Machine]] — 10-state FSM
- [[02-Power-On Sequence and Ramp Control]] — Init, PLL, PFC/DAB ramps
- [[03-Fault State Machine and Recovery]] — Fault classification, derate, logging
- [[04-DAB Light-Load Mode]] — Phase-shift reduction, pulse-skipping
- [[05-CAN Master and Module Stacking]] — Master FSM, stacking
- [[06-ADC Pipeline and DMA Configuration]] — Dual-core ADC, DMA
- [[07-Neutral Point Balancing]] — P-controller, zero-sequence

**External references:**
- Microchip DS70005320 — dsPIC33CH Family Reference Manual, High-Speed PWM
- Microchip DS70005349 — dsPIC33CH ADC Module
- Microchip AN1078 — Vienna Rectifier Reference Design Application Note
- Microchip DS70005603 — 11 kW DAB DC-DC Demonstration Board Application Note
- Microchip TB3285 — dsPIC33C Inter-Core Communication
- Imperix — SRF-PLL and Vector current control references

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (STM32G474RE) |
| 0.2 | 2026-02-23 | Manas Pradhan | Complete rewrite for dsPIC33CH512MP506 dual-core with DAB DC-DC |
