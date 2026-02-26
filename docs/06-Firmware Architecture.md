---
tags: [PDU, firmware, dsPIC33CH, HS-PWM, Vienna-PFC, DAB, control, dual-PIM]
created: 2026-02-22
---

# 06 – Firmware Architecture: Dual-PIM Control of Vienna PFC + 3-Phase Interleaved DAB

This document covers the complete firmware design for the 30 kW PDU using **two independent dsPIC33CH512MP506 dual-core DSCs** — one per Microchip MA330049 Digital Power PIM — to control a Vienna rectifier PFC front-end followed by a 3-phase interleaved DAB (Dual Active Bridge) DC-DC stage. Inter-stage communication between PFC and DAB is via CAN-FD.

> [!note] Dual-PIM Architecture
> The former single-chip design (Rev 0.2) has been replaced by two independent PIMs, each containing a complete dsPIC33CH512MP506. This eliminates the PWM generator shortage (9 PGs needed vs 8 on one chip), removes long PWM harnesses, and enables independent firmware development. See [[MA330049-PIM-Evaluation]] and [[00-Board Partitioning]] for full rationale.

---

## 1. dsPIC33CH512MP506 HS-PWM Resource Map

### 1.1 HS-PWM Architecture (Per PIM)

- dsPIC33CH512MP506 dual-core: Master (100 MIPS, 200 MHz Fcy) and Slave (100 MIPS)
- High-Speed PWM module: 8 PWM generators (PG1–PG8), each with 2 outputs (PGxH/PGxL)
- Resolution: 250 ps (4 GHz effective clock via PWM clock divider)
- 16 total PWM outputs per chip (32 total across both PIMs)
- Independent or complementary mode per generator
- Dead-time: programmable per generator (PGxDT register)
- ADC triggers: each PG can trigger ADC at configurable compare event
- Fault inputs: up to 4 per PG (FLTx pins mapped in PGxFPCI register)

### 1.2 PFC PIM — Core and PWM Allocation

The PFC PIM (MA330049 #1) plugs into the PFC board (PFC-02). Its dual cores are allocated as follows:

**Slave Core → PFC Current Control (PG1–PG3):**

| PWM Gen | Output Pair | Function | Switching Freq |
|---------|-------------|----------|----------------|
| PG1 | PG1H / PG1L | Vienna Phase A (S_A+, S_A−) | 140 kHz |
| PG2 | PG2H / PG2L | Vienna Phase B (S_B+, S_B−) | 140 kHz |
| PG3 | PG3H / PG3L | Vienna Phase C (S_C+, S_C−) | 140 kHz |
| PG4–PG8 | — | **Unused** (available for future use) | — |

- Dead-time: ~200 ns (SiC MOSFET in MSCSM120VR1M16CTPAG module)
- Phase interleaving: PG1/PG2/PG3 synchronized with 120° offset via MPHASE register
- Duty cycle updated each PWM period by slave core current-loop ISR

**Master Core → System Management:**

The PFC PIM master core does **not** run any PWM control. It handles:

- Application state machine (10-state FSM)
- Bus voltage outer loop (1 kHz, generates I_d* reference for slave core)
- Relay and contactor drive (GPIO)
- Fan PWM control (GPIO or spare PG)
- CAN-FD communication (intra-module to DAB PIM + inter-module stacking)
- Thermal management and aux voltage monitoring
- OCPP/ISO 15118 interface (via CAN to external SECC)

### 1.3 DAB PIM — Core and PWM Allocation

The DAB PIM (MA330049 #2) plugs into the DAB board (DAB-02). Each DAB phase has a primary and secondary full bridge. Since DAB uses 50% duty cycle with phase-shift between primary and secondary, each phase needs 2 PGs (one primary, one secondary):

**Master Core → DAB Phase-Shift Control (PG1–PG6):**

| PWM Gen | Function | Switching Freq |
|---------|----------|----------------|
| PG1 | DAB Ph1 Primary H-bridge | 100 kHz (fixed) |
| PG2 | DAB Ph1 Secondary H-bridge | 100 kHz (phase-shifted) |
| PG3 | DAB Ph2 Primary | 100 kHz |
| PG4 | DAB Ph2 Secondary | 100 kHz |
| PG5 | DAB Ph3 Primary | 100 kHz |
| PG6 | DAB Ph3 Secondary | 100 kHz |
| PG7–PG8 | **Unused** (available for future use) | — |

- Dead-time: 100–200 ns per leg
- Phase-shift control: PHASE register on secondary PGs (PG2/PG4/PG6) controls φ (power transfer angle)
- Fixed frequency (100 kHz) — power controlled by phase shift, not frequency
- 120° interleaving between phases via MPHASE registers

**Slave Core → Unused (available):**

The DAB PIM slave core is currently **unallocated**. Potential future uses include:
- High-bandwidth inner current loop for DAB (if needed)
- Advanced modulation (DPS, TPS) requiring cycle-by-cycle computation
- Secondary-side ZVS monitoring

> [!tip] PWM resource surplus
> With two independent dsPIC33CH chips, the system has **16 PWM generators total** (8 per PIM). Only 9 are used (3 for PFC, 6 for DAB), leaving 7 PGs spare. The PG8 output swapping hack from the single-chip design (Rev 0.2) is eliminated.

### 1.4 Inter-Core Communication

Two distinct communication paths exist:

**Intra-PIM (MSI mailbox, within each chip):**

Each dsPIC33CH has its own Master-Slave Interface (MSI) with 16 mailbox registers for communication between its master and slave cores:

- **PFC PIM:** Slave→Master: PFC status (V_bus, I_phase_rms, PFC_state, fault_flags). Master→Slave: V_bus setpoint (I_d*), enable/disable, fault commands.
- **DAB PIM:** Not used in current architecture (slave core unallocated). Available for future inner-loop offloading.
- Mailbox protocol at 1 kHz update rate
- FIFO interrupt on data ready

**Inter-Stage PFC↔DAB (CAN-FD, between PIMs):**

PFC and DAB PIMs communicate over the shared CAN-FD bus at 1 kHz. See [[#6. CAN Protocol]] §6.2 for intra-module frame definitions.

| Direction | Data | Rate | Latency |
|-----------|------|------|---------|
| PFC→DAB | V_bus, PFC state, fault flags, thermal data | 1 kHz | ~0.5 ms typical |
| DAB→PFC | I_out, V_out, DAB state, CC/CV mode, power demand | 1 kHz | ~0.5 ms typical |

> [!note] MSI vs CAN latency
> The former single-chip design used MSI mailbox for PFC↔DAB communication (zero jitter, ~1 µs latency). The dual-PIM architecture uses CAN-FD (~0.5 ms latency). This is acceptable because only **outer loops** cross the PFC↔DAB boundary — the bus voltage loop (20–50 Hz bandwidth) and DAB CC/CV loop (500 Hz–2 kHz) both have response times >>0.5 ms. Inner current loops (140 kHz PFC, 100 kHz DAB) are fully local to each PIM.

---

## 2. ADC Requirements

### 2.1 dsPIC33CH ADC Architecture (Per PIM)

- Each core has its own dedicated ADC module
- Slave core: 12-bit SAR ADC, up to 3.5 Msps, multiple S&H channels
- Master core: 12-bit SAR ADC, up to 3.5 Msps
- PWM-triggered conversions: each PG can trigger ADC via ADTRG event
- Shared ADC channels can be assigned to either core

### 2.2 PFC PIM — ADC Signal List

**Slave Core (PFC current control):**

| Signal | ADC Channel | Description | Sample Rate | Trigger |
|--------|-------------|-------------|-------------|---------|
| I_A | AN0 | Phase A current | 140 kHz | PG1 center-of-PWM |
| I_B | AN1 | Phase B current | 140 kHz | PG2 center-of-PWM |
| I_C | AN2 | Phase C current | 140 kHz | PG3 center-of-PWM |
| V_DC_bus | AN6 | PFC bus voltage | 140 kHz | PG1 trigger |
| V_A, V_B, V_C | AN3–AN5 | Grid voltages | 140 kHz | PG1 trigger |
| V_cap_top, V_cap_bot | AN7–AN8 | DC-link cap voltages | 1 kHz | Timer |

**Master Core (background / system monitoring):**

| Signal | ADC Channel | Description | Rate |
|--------|-------------|-------------|------|
| V_aux_12V | AN9 | 12V rail monitor (68k/22k divider) | 100 Hz |
| V_aux_3V3 | AN10 | 3.3V rail monitor (10k/100k divider) | 100 Hz |
| V_aux_5V | AN11 | 5V rail monitor (27k/22k divider) | 100 Hz |
| V_24V_bus | AN12 | 24V bus monitor (150k/22k divider) | 100 Hz |
| T_SiC_PFC | AN13 (or AN shared) | PFC module NTC | 100 Hz |
| T_ambient | AN14 (or AN shared) | Inlet air NTC | 10 Hz |

### 2.3 DAB PIM — ADC Signal List

**Master Core (DAB phase-shift control):**

| Signal | ADC Channel | Description | Sample Rate | Trigger |
|--------|-------------|-------------|-------------|---------|
| V_out | AN0 | Output voltage | 100 kHz | PG1 trigger |
| I_out | AN1 | Output current | 100 kHz | PG1 trigger |
| I_DAB_ph1 | AN2 | DAB phase 1 current | 100 kHz | PG1 trigger |
| I_DAB_ph2 | AN3 | DAB phase 2 current | 100 kHz | PG3 trigger |
| I_DAB_ph3 | AN4 | DAB phase 3 current | 100 kHz | PG5 trigger |

**Background (master core, slow scan):**

| Signal | ADC Channel | Description | Rate |
|--------|-------------|-------------|------|
| T_SiC_DAB | AN5 (or shared) | DAB heatsink NTC | 100 Hz |
| T_magnetics | AN6 (or shared) | Transformer NTC | 100 Hz |

> [!note] ADC channel independence
> Each PIM has its own complete set of 16 ADC channels. Channel numbers (AN0, AN1, etc.) are **local to each chip** — there is no conflict between PFC PIM AN0 (Phase A current) and DAB PIM AN0 (V_out).

### 2.4 ADC Triggering

- PWM generators have dedicated ADC trigger outputs (ADTRGx)
- PFC PIM: center-of-PWM sampling for average current sensing (PG1/PG2/PG3 triggers)
- DAB PIM: trigger at start of switching period for voltage/current sampling (PG1/PG3/PG5 triggers)
- Background: timer-triggered scan mode on each PIM's master core

---

## 3. Microchip Reference Firmware Architecture

### 3.1 Software Layer Structure — PFC PIM

Based on Microchip MSCSICPFC/REF5 (PFC) reference design:

```
PFC PIM — Slave Core (PFC Current Control)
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

PFC PIM — Master Core (System Management)
├── Application State Machine  [1 kHz main loop]
│   ├── 10-state FSM (see [[01-Application State Machine]])
│   ├── Relay control (bypass NTC relay, 3-phase)
│   ├── Contactor control (DC output)
│   └── Fan PWM control
│
├── Bus Voltage Outer Loop  [1 kHz]
│   └── Generates I_d* → MSI mailbox → slave core
│
├── CAN-FD Communication
│   ├── Intra-module: PFC↔DAB status exchange (1 kHz)
│   ├── Inter-module: master stacking FSM (100 Hz broadcast)
│   └── SECC interface (OCPP/ISO 15118 via external CAN)
│
├── Thermal Management  [100 Hz]
│   ├── NTC readback, thermal derating
│   └── Aux voltage monitoring (AN9–AN12)
│
└── Fault Coordination
    ├── HW fault ISR (FLT1 = FAULT_PFC from LM393)
    └── SW fault checks, fault logging to NVM
```

### 3.2 Software Layer Structure — DAB PIM

Based on Microchip 11kW DAB demo (DS70005603):

```
DAB PIM — Master Core (DAB Control + CC/CV)
├── DAB Phase-Shift Control ISR  [100 kHz]
│   ├── ADC readback (V_out, I_out, I_phase × 3)
│   ├── CC/CV outer loop → phase-shift command φ*
│   ├── Phase-shift update (PGx PHASE register)
│   └── Current balancing across 3 phases
│
├── DAB State Machine  [1 kHz]
│   ├── STANDBY → SOFT_START → RUN → DERATE → FAULT
│   ├── Soft-start: φ ramp from 0 to target over 500 ms
│   └── Light-load: phase-shift reduction / pulse-skipping
│
├── CAN-FD Communication
│   ├── Intra-module: receive V_bus/PFC status, send V_out/I_out/DAB status (1 kHz)
│   └── Inter-module: respond to master stacking commands
│
└── Fault Coordination
    ├── HW fault ISR (FLT1 = FAULT_DAB from LM393, OR'd 3 phases)
    └── SW fault checks

DAB PIM — Slave Core
└── (Unallocated — available for future use)
```

### 3.3 ISR Timing Budget

**PFC PIM:**

| ISR | Core | Trigger | Period | Est. Execution |
|-----|------|---------|--------|----------------|
| PFC_CurrentControl | Slave | PG1 period | 7.14 µs (140 kHz) | 2.0–2.5 µs |
| BusVoltage_Loop | Slave | Timer | 1 ms | 0.5 µs |
| CAN_Rx_ISR | Master | CAN-FD Rx | On demand | 0.3 µs |
| Fault_ISR | Both | PWM FLT | On demand | 0.1 µs (HW) |

Slave core: 140 kHz ISR with 2.5 µs execution = 35% CPU. Master core: CAN + FSM + thermal = <10% CPU.

**DAB PIM:**

| ISR | Core | Trigger | Period | Est. Execution |
|-----|------|---------|--------|----------------|
| DAB_PhaseShift_ISR | Master | PG1 period | 10 µs (100 kHz) | 1.5–2.0 µs |
| CAN_Rx_ISR | Master | CAN-FD Rx | On demand | 0.3 µs |
| Fault_ISR | Master | PWM FLT | On demand | 0.1 µs (HW) |

Master core: 100 kHz ISR with 2 µs = 20% CPU. Slave core: idle (0%).

---

## 4. Vienna PFC Digital Control

### 4.1 dq-Frame Current Control

Runs entirely on the **PFC PIM slave core**:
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

Same SRF-PLL structure; runs on PFC PIM slave core at 140 kHz sample rate.

### 4.3 Bus Voltage Loop

- Target: 700–920 VDC (variable per output demand, see [[01-Topology Selection]])
- PFC PIM master core computes the outer voltage loop, sends I_d* reference to slave core via MSI mailbox
- PFC PIM master core also sends V_bus measurement to DAB PIM via CAN-FD (1 kHz)
- Neutral point balance: same P-controller algorithm, runs on PFC PIM slave core

---

## 5. DAB Phase-Shift Control

### 5.1 Phase-Shift Modulation via HS-PWM PHASE Register

The DAB is controlled by **phase-shift modulation (PSM)**, running entirely on the **DAB PIM master core**. Power transfer is set by the phase angle φ between primary and secondary H-bridges. In the dsPIC33CH, this maps directly to the PHASE register of the secondary bridge PWM generators (PG2/PG4/PG6).

**Phase-shift to power relationship:**

```
P = (n · V1 · V2 · φ · (π − |φ|)) / (2π² · fs · Ls)

Where:
  n = transformer turns ratio
  V1 = primary voltage (V_bus, received from PFC PIM via CAN)
  V2 = secondary voltage (V_out, measured locally)
  φ = phase shift angle (radians, −π to +π)
  fs = switching frequency (100 kHz, fixed)
  Ls = series inductance (power transfer element)
```

**PHASE register update:**

```
PHASE_ticks = φ / (2π) × PGxPER
```

Write PGxPHASE for the secondary bridge PGs (PG2, PG4, PG6). The HS-PWM module automatically shifts the secondary outputs relative to the primary.

### 5.2 CC/CV Outer Loop

The DAB operates in CC (constant current) or CV (constant voltage) mode, controlled entirely by the DAB PIM master core:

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
| Sample rate for V_out/I_out | 100 kHz (PG1 period event) |

### 5.3 Phase Interleaving (Fixed Frequency)

Unlike LLC (variable frequency interleaving is complex), DAB at fixed frequency has trivially maintained 120° phase offset:

```
PG1 MPHASE = 0                    (Phase 1, 0°)
PG3 MPHASE = PGxPER / 3           (Phase 2, 120°)
PG5 MPHASE = 2 × PGxPER / 3       (Phase 3, 240°)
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

## 6. CAN Protocol

### 6.1 Physical Layer

| Parameter | Value |
|-----------|-------|
| Interface | dsPIC33CH CAN-FD peripheral (one per PIM) |
| Transceiver | MCP2562FD (one per power board) |
| Bit rate | 500 kbps nominal (data phase 2 Mbps for CAN-FD) |
| Topology | Single shared bus: PFC board ↔ DAB board (internal ~200 mm wire) + external daisy-chain |
| Termination | Solder-jumper selectable 120 Ω on each board (end nodes only) |
| Nodes per module | **2** (PFC PIM + DAB PIM) |
| Total nodes (5-module stack) | **10** |

### 6.2 Intra-Module Frames (PFC PIM ↔ DAB PIM)

These frames carry real-time data between the two PIMs within a single module at 1 kHz. They replace the former MSI mailbox communication of the single-chip design.

| Message ID | Name | Direction | DLC | Rate | Payload |
|-----------|------|-----------|-----|------|---------|
| 0x100 + ModID×2 | PFC_STATUS | PFC PIM → DAB PIM | 8 | 1 kHz | V_bus (16b), I_rms (16b), PFC_state (8b), fault_flags (8b), T_SiC_PFC (8b), reserved (8b) |
| 0x101 + ModID×2 | DAB_STATUS | DAB PIM → PFC PIM | 8 | 1 kHz | V_out (16b), I_out (16b), DAB_state (8b), CC_CV_mode (8b), P_out (16b) |

**PFC_STATUS payload detail:**

| Byte | Field | Range | Resolution |
|------|-------|-------|------------|
| 0–1 | V_bus | 0–1023 V | 0.0625 V/bit (16-bit) |
| 2–3 | I_rms | 0–100 A | 0.01 A/bit (16-bit) |
| 4 | PFC_state | enum (0–9) | Per [[01-Application State Machine]] |
| 5 | fault_flags | bitfield | bit0=OCP, bit1=OVP, bit2=UVP, bit3=OTP, bit4=phase_loss |
| 6 | T_SiC_PFC | 0–200 °C | 1 °C/bit |
| 7 | reserved | — | — |

**DAB_STATUS payload detail:**

| Byte | Field | Range | Resolution |
|------|-------|-------|------------|
| 0–1 | V_out | 0–1023 V | 0.0625 V/bit (16-bit) |
| 2–3 | I_out | 0–100 A | 0.01 A/bit (16-bit) |
| 4 | DAB_state | enum | STANDBY, SOFT_START, RUN, DERATE, FAULT |
| 5 | CC_CV_mode | 0=CC, 1=CV | — |
| 6–7 | P_out | 0–30000 W | 1 W/bit (16-bit) |

### 6.3 Inter-Module Frames (5-Module Stacking)

Same frame structure and current-sharing strategy as before — the CAN protocol is controller-agnostic. See [[05-CAN Master and Module Stacking]] for full details.

| Message ID | Name | Direction | DLC | Rate |
|-----------|------|-----------|-----|------|
| 0x200 + NodeID | MODULE_STATUS | Each PFC PIM → Master | 8 | 100 Hz |
| 0x300 | MASTER_CMD | Master PFC PIM → All | 8 | 100 Hz |
| 0x400 + NodeID | MASTER_ANNOUNCE | Master → All | 8 | On startup |

> [!note] CAN master role
> The **PFC PIM of Module 0** (lowest node ID) is the CAN bus master for inter-module stacking. It runs the master FSM (discovery, enable sequencing, current redistribution). The DAB PIMs are CAN slaves that respond to commands and report status. See [[05-CAN Master and Module Stacking]] for the master FSM.

### 6.4 Node Addressing (2 Nodes per Module)

| Module ID (DIP switch) | PFC PIM CAN Node | DAB PIM CAN Node |
|------------------------|------------------|------------------|
| 0 | 0x00 | 0x01 |
| 1 | 0x02 | 0x03 |
| 2 | 0x04 | 0x05 |
| 3 | 0x06 | 0x07 |
| 4 | 0x08 | 0x09 |

Module ID set by 3-bit DIP switch on the PFC board. Each PIM reads this and derives its CAN address: PFC = ID×2, DAB = ID×2+1.

### 6.5 Bus Load Analysis

| Traffic Type | Nodes | Frame Size | Rate | Throughput |
|-------------|-------|-----------|------|------------|
| Intra-module PFC↔DAB | 5 modules × 2 frames × 8B | 8 bytes | 1 kHz | ~640 kbps |
| Inter-module status | 10 nodes × 8B | 8 bytes | 100 Hz | ~64 kbps |
| **Total** | | | | **~704 kbps** |

At CAN-FD 2 Mbps data phase: **35% utilization** — acceptable with headroom.

### 6.6 Current-Sharing Strategy

Same droop-based active current sharing. Master (PFC PIM of Module 0) computes I_avg, broadcasts I_ref/V_ref every 10 ms.

---

## 7. Protection Implementation

### 7.1 Hardware Protection (< 1 µs response)

Each PIM receives hardware fault signals from its local power board:

**PFC PIM (FLT1 = FAULT_PFC):**

| Protection | Mechanism | Threshold | Response | PWM Fault Input |
|------------|-----------|-----------|----------|-----------------|
| OCP — PFC | Comparator → FLT pin | 1.3× rated (78 A peak) | < 200 ns | PGxFPCI → all PFC PGs idle |
| OVP — DC bus | Comparator → FLT pin | 966 V (920 × 1.05) | < 1 µs | All PGs idle |
| Gate drive UV | LM393 on PFC board → FAULT_PFC | ~13V threshold on +18V rail | < 1 µs | All PGs idle |

**DAB PIM (FLT1 = FAULT_DAB):**

| Protection | Mechanism | Threshold | Response | PWM Fault Input |
|------------|-----------|-----------|----------|-----------------|
| OCP — DAB | Comparator → FLT pin | 2× rated peak | < 200 ns | PGxFPCI → DAB PGs idle |
| OVP — output | Comparator → FLT pin | 1050 V | < 1 µs | DAB PGs idle |
| DESAT — DAB | Gate driver DESAT output → FLT | Shoot-through detect | < 1 µs | DAB PGs idle |
| Gate drive UV | LM393 on DAB board (OR'd 3 phases) → FAULT_DAB | ~13V threshold on +18V rail | < 1 µs | All PGs idle |

**PWM fault response:**
- **Cycle-by-cycle (CBC):** output forced idle for one period, auto-resets
- **Latch:** output forced idle until firmware clears FLTSTAT bit
- DESAT detection is critical for DAB (active secondary switches vs passive diodes in LLC)

### 7.2 Firmware Protection

Same firmware protection structure, replacing HAL_GetTick() with dsPIC timer APIs. Thermal derating, UVP, phase loss, CAN timeout all unchanged in logic.

**Cross-PIM fault coordination:** When one PIM detects a critical fault, it broadcasts a FAULT frame on CAN-FD. The other PIM receives this and initiates its own shutdown sequence. Typical cross-PIM fault propagation latency: <1 ms.

### 7.3 Soft-Start and Inrush

- Pre-charge: same NTC thermistor circuit (controlled by PFC PIM via relay GPIOs)
- PFC soft-start: ramp I_d* from 0 over 200 ms (PFC PIM slave core)
- DAB soft-start: ramp φ from 0 to target over 500 ms (DAB PIM master core, NOT frequency ramp — phase-shift ramp)
- Sequencing: PFC PIM enters RUN first, then sends CAN enable to DAB PIM
- Total startup: ≤ 6 s (per project spec)

---

## 8. OCPP 1.6 and ISO 15118 Interface

Same architecture — PDU module does not run OCPP/ISO 15118 directly. An **external SECC (Supply Equipment Communication Controller)** handles all EV-side and cloud-side protocols. Internal CAN frames from the SECC/charger controller to PDU modules are routed via the shared CAN-FD bus to the PFC PIM master core (which acts as the module's CAN master).

> [!note] No on-board Ethernet or PLC
> The W5500 Ethernet (OCPP) and QCA7000 PLC (ISO 15118) that were formerly on the custom Controller board have been eliminated. All charger-to-cloud and charger-to-vehicle communication is handled externally by the SECC, which communicates with PDU modules via CAN-FD.

---

## 9. Firmware Projects

### 9.1 Project Structure

The dual-PIM architecture requires **two independent MPLAB X projects**:

| Project | Target PIM | Repository | Description |
|---------|-----------|------------|-------------|
| `pdu-pfc-firmware` | PFC PIM (MA330049 #1) | Separate repo or branch | PFC control, system FSM, CAN master, relay/contactor/fan |
| `pdu-dab-firmware` | DAB PIM (MA330049 #2) | Separate repo or branch | DAB phase-shift control, CC/CV loop, DAB FSM |

Each project:
- Has its own MCC (MPLAB Code Configurator) configuration
- Configures only its own HS-PWM generators, ADC channels, and peripherals
- Contains its own CAN message definitions (shared header for frame IDs/payloads)
- Can be built, flashed, and debugged independently via ICSP on each PIM

### 9.2 Shared Interface Definition

A common header file (`pdu_can_protocol.h`) defines CAN frame IDs, payload structures, and state enums used by both projects. This ensures interoperability:

```c
/* pdu_can_protocol.h — shared between pdu-pfc-firmware and pdu-dab-firmware */

/* Intra-module frame IDs (offset by ModID×2) */
#define CAN_ID_PFC_STATUS_BASE  0x100
#define CAN_ID_DAB_STATUS_BASE  0x101

/* Inter-module frame IDs */
#define CAN_ID_MODULE_STATUS    0x200
#define CAN_ID_MASTER_CMD       0x300
#define CAN_ID_MASTER_ANNOUNCE  0x400

typedef struct __attribute__((packed)) {
    uint16_t v_bus;         /* 0.0625 V/bit */
    uint16_t i_rms;         /* 0.01 A/bit */
    uint8_t  pfc_state;
    uint8_t  fault_flags;
    uint8_t  t_sic_pfc;     /* °C */
    uint8_t  reserved;
} PfcStatus_t;

typedef struct __attribute__((packed)) {
    uint16_t v_out;         /* 0.0625 V/bit */
    uint16_t i_out;         /* 0.01 A/bit */
    uint8_t  dab_state;
    uint8_t  cc_cv_mode;    /* 0=CC, 1=CV */
    uint16_t p_out;         /* 1 W/bit */
} DabStatus_t;
```

---

## 10. Firmware Implementation Checklist

**PFC PIM (`pdu-pfc-firmware`):**

- [ ] MPLAB X project with MCC configuration for PFC PIM
- [ ] HS-PWM clock configuration at startup (ACLKCON, MCLKCON registers)
- [ ] PG1–PG3 configured for Vienna PFC (complementary, 140 kHz, 200 ns dead-time)
- [ ] ADC calibration (self-calibration on both cores)
- [ ] SRF-PLL pre-lock sequence on slave core
- [ ] MPHASE registers set for 120° interleaving (PG1/PG2/PG3)
- [ ] MSI mailbox protocol: master↔slave (I_d* reference, V_bus feedback)
- [ ] PWM fault inputs tested in hardware (FLT1 = FAULT_PFC)
- [ ] CAN-FD baud rate configuration and node ID read (DIP switch)
- [ ] Intra-module CAN: PFC_STATUS frame at 1 kHz
- [ ] Inter-module CAN: master stacking FSM (if Module 0)
- [ ] Relay and contactor GPIO drive
- [ ] Fan PWM control
- [ ] NTC thermistor lookup table (PFC module + ambient)
- [ ] Aux voltage monitoring (AN9–AN12)
- [ ] Application state machine (10-state FSM)
- [ ] State machine fault logging to NVM

**DAB PIM (`pdu-dab-firmware`):**

- [ ] MPLAB X project with MCC configuration for DAB PIM
- [ ] HS-PWM clock configuration at startup
- [ ] PG1–PG6 configured for DAB (complementary pairs, 100 kHz, 100–200 ns dead-time)
- [ ] PG2/PG4/PG6 PHASE registers for phase-shift control
- [ ] MPHASE registers set for 120° interleaving (PG1/PG3/PG5)
- [ ] ADC calibration (master core)
- [ ] CC/CV outer loop → phase-shift command
- [ ] DAB soft-start: begin at φ = 0 and ramp up toward φ_target
- [ ] PWM fault inputs tested in hardware (FLT1 = FAULT_DAB)
- [ ] CAN-FD baud rate configuration and node ID read (DIP switch, DAB = ID×2+1)
- [ ] Intra-module CAN: DAB_STATUS frame at 1 kHz, receive PFC_STATUS
- [ ] NTC thermistor lookup table (DAB heatsink + transformer)
- [ ] DAB state machine with light-load pulse-skipping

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
- [[MA330049-PIM-Evaluation]] — PIM evaluation, pinout analysis, go/no-go criteria
- [[00-Board Partitioning]] — Updated board architecture with dual PIMs

**Implementation detail sub-documents** (see [[06-Firmware-Design/__init|06-Firmware Design]]):
- [[01-Application State Machine]] — 10-state FSM
- [[02-Power-On Sequence and Ramp Control]] — Init, PLL, PFC/DAB ramps
- [[03-Fault State Machine and Recovery]] — Fault classification, derate, logging
- [[04-DAB Light-Load Mode]] — Phase-shift reduction, pulse-skipping
- [[05-CAN Master and Module Stacking]] — Master FSM, stacking (2 nodes per module)
- [[06-ADC Pipeline and DMA Configuration]] — Dual-core ADC, DMA (per PIM)
- [[07-Neutral Point Balancing]] — P-controller, zero-sequence

**External references:**
- Microchip DS70005320 — dsPIC33CH Family Reference Manual, High-Speed PWM
- Microchip DS70005349 — dsPIC33CH ADC Module
- Microchip AN1078 — Vienna Rectifier Reference Design Application Note
- Microchip DS70005603 — 11 kW DAB DC-DC Demonstration Board Application Note
- Microchip TB3285 — dsPIC33C Inter-Core Communication
- Microchip DS50002853A — dsPIC33CH512MP506 Digital Power PIM User Guide
- Imperix — SRF-PLL and Vector current control references

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (STM32G474RE) |
| 0.2 | 2026-02-23 | Manas Pradhan | Complete rewrite for dsPIC33CH512MP506 dual-core with DAB DC-DC |
| 0.3 | 2026-02-26 | Manas Pradhan | Rewrite for dual-PIM architecture: 2× dsPIC33CH512MP506 (one per PIM). PFC PIM uses PG1–PG3 (slave=PFC control, master=system FSM/CAN). DAB PIM uses PG1–PG6 (master=DAB control/CC-CV, slave=unused). Inter-stage PFC↔DAB via CAN-FD (1 kHz) replaces MSI mailbox. Added intra-module CAN frame definitions (PFC_STATUS, DAB_STATUS). Eliminated PG8 output swapping hack. Two independent firmware projects (pdu-pfc-firmware, pdu-dab-firmware). Removed W5500/QCA7000 references. |
