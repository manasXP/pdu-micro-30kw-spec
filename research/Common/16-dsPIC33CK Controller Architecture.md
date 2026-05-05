---
tags: [pdu-micro, research, controller, dspic33ck, DAB, 3-leg-interleave, microchip]
created: 2026-03-12
updated: 2026-04-22
---

# dsPIC33CK Controller Architecture

> [!info] Device
> dsPIC33CK256MP506 — Single-core digital signal controller. Used in **5 roles per module** in Rev 1.0: 1× DC-DC supervisor + 3× DC-DC leg slaves + 1 possible future spare/diagnostic.

> [!note] Rev 1.0 Role Partition (2026-04-22)
> Rev 0.8 Polymorphic used 1× dsPIC33CK on the DC-DC board. Rev 1.0 DAB expands DC-DC MCU count as follows:
> - **1× Supervisor dsPIC33CK256MP506** (on Controller board): CC/CV outer loop, 3-leg setpoint arbitration, 120° phase distribution via CAN-FD + GPIO SYNC, intra-module CAN-FD master.
> - **3× Per-leg dsPIC33CK256MP506** (on DCDC-02, one per leg): SPS phase-shift PWM on PG1–PG4, 100 kHz ISR, inner current loop, ZVS monitoring, adaptive F_sw, CAN-FD slave. Identical firmware across legs; differentiated by LEG_ID strap.
> - ~~3× PIC16F1764 (per leg, primary side, on DCDC-02): V_BUS sense via 10 kHz PWM → TLP2770E optocoupler → secondary-side ADC (DS70005603A §4.1).~~ **Retired in Rev 1.1 (2026-04-22):** per-leg primary-side V_BUS sense chain not used — all 3 legs share the same 750 V DC bus; V_BUS distributed on intra-module CAN-FD from PFC.
>
> See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] for firmware task breakdown and [[17-Microchip 11kW DAB Reference Design]] for per-leg reference.

## Overview (historical — Rev 0.8)

The dsPIC33CK256MP506 replaced the dsPIC33CH512MP506 for the DC-DC converter stage. The single-core architecture is sufficient because the asymmetric full-bridge topology requires only 4 PWM channels (vs 12 for 3-phase interleaved DAB) and uses simpler duty-cycle modulation (vs phase-shift with inter-phase synchronization). **Rev 1.0** retains dsPIC33CK256MP506 per leg but now uses 4× HS-PWMs per leg for full DAB SPS control (primary + secondary FB) — still within single-core capability per DS70005603A reference.

## Key Specifications

| Parameter | dsPIC33CK256MP506 | dsPIC33CH512MP506 |
|-----------|-------------------|-------------------|
| Architecture | Single-core | Dual-core (master + slave) |
| Core speed | 100 MIPS | 2× 100 MIPS |
| Flash | 256 KB | 512 KB (split) |
| RAM | 32 KB | 48 KB (split) |
| HS-PWM generators | 4 (PG1–PG4) | 8 (PG1–PG8) |
| PWM resolution | 250 ps | 250 ps |
| ADC | 12-bit, 3.5 Msps, shared | 12-bit, 3.5 Msps, dedicated per core |
| CAN-FD | 1× CAN-FD module | 1× CAN-FD module |
| Package | TQFP-64 (10×10 mm) | TQFP-64 (10×10 mm) |
| Unit cost (@100) | ~$6 | ~$8 |
| Toolchain | MPLAB X + MCC | MPLAB X + MCC |

## Why Single-Core is Sufficient (Rev 1.0 — Per-Leg DAB)

The earlier *single-MCU* 3-phase interleaved DAB attempt would have required dual-core:
- 6 synchronized PWM pairs across 3 phases on one MCU, with precise 120° offsets
- Phase-shift modulation requiring sub-nanosecond timing
- ISR load: 3 phases × 100 kHz = 300k interrupts/s effective
- Inter-core mailbox for fast phase-shift updates

**Rev 1.0 distributes the DAB across 4 MCUs**, so each per-leg slave only sees its own leg:
- 4 PWM outputs per leg (PG1–PG4: primary + active-secondary H-bridges) at 100 kHz nominal
- Single phase-shift (SPS) modulation — one φ setpoint per leg, distributed by the supervisor
- Single 100 kHz ISR per slave for inner current loop + ZVS monitor
- The supervisor handles CC/CV outer loop + 120° inter-leg phase distribution at slower (kHz-class) rate
- All within single-core dsPIC33CK256MP506 capability per DS70005603A reference firmware

**Per-slave CPU utilization estimate:** ~50–60% at 100 MIPS (per-leg DAB)
**Supervisor CPU utilization estimate:** ~30% at 100 MIPS (CC/CV + arbitration, no fast PWM path)

## PWM Resource Allocation

| Generator | Output | Function |
|-----------|--------|----------|
| PG1 | PWM1H/PWM1L | Bridge leg A (high/low side) |
| PG2 | PWM2H/PWM2L | Bridge leg B (high/low side) |
| PG3 | PWM3H | Fan PWM (optional) |
| PG4 | — | Spare |

- Complementary mode with programmable dead-time (50–200 ns)
- Center-aligned PWM at 140 kHz (PTPER = 714 counts at 100 MHz)
- ADC trigger from PG1 at mid-cycle for synchronized sampling

## ADC Allocation

| Channel | Signal | Sample Rate |
|---------|--------|-------------|
| AN0 | Primary current (CT) | 140 kHz (PWM-synced) |
| AN1 | Output current (Hall/shunt) | 140 kHz |
| AN2 | Input voltage (DC bus) | 10 kHz |
| AN3 | Output voltage | 140 kHz (PWM-synced) |
| AN4 | MOSFET temperature (NTC) | 1 kHz |
| AN5 | Transformer temperature (NTC) | 1 kHz |
| AN6 | Heatsink temperature (NTC) | 1 kHz |
| AN7 | Diode temperature (NTC) | 1 kHz |

- DMA transfers ADC results to RAM buffers — zero CPU overhead for sampling
- PWM-triggered conversion ensures noise-free mid-switching-cycle samples

## CAN-FD Configuration

- Intra-module communication with PFC controller (dsPIC33CH)
- Message rate: 1 kHz bidirectional
- Key frames:
  - **DCDC_STATUS** (TX): output voltage, output current, temperature, FSM state, fault flags
  - **PFC_CMD** (RX): bus voltage reference, enable/disable, power limit
  - **DCDC_CMD** (RX from PFC master): target voltage, target current, mode (CC/CV)
- Bit rate: 500 kbps nominal / 2 Mbps data phase
- Uses same `pdu_can_protocol.h` shared header as PFC firmware

## Firmware Structure

```
pdu-dcdc-firmware/
├── src/
│   ├── main.c                 — Init, main loop, CAN processing
│   ├── dcdc_control.c         — PWM duty-cycle control, CC/CV loops
│   ├── dcdc_fsm.c             — 6-state FSM
│   ├── adc_config.c           — ADC + DMA setup
│   ├── can_interface.c        — CAN-FD TX/RX
│   ├── protection.c           — OVP, OCP, OTP handlers
│   └── diagnostics.c          — Thermal derating, health monitoring
├── include/
│   ├── pdu_can_protocol.h     — Shared CAN message definitions
│   ├── dcdc_params.h          — Control loop gains, thresholds
│   └── board_config.h         — Pin assignments, ADC channels
└── mcc_generated/             — MCC Melody generated peripheral drivers
```

## Comparison: PFC vs DC-DC Controller Roles

| Aspect | PFC (dsPIC33CH) | DC-DC (dsPIC33CK) |
|--------|-----------------|-------------------|
| Role | Vienna PFC + system master | Isolated DC-DC converter |
| Core usage | Slave: PFC ISR; Master: FSM + CAN | Single core: all functions |
| PWM channels | 3 (PG1–PG3) | 2 active (PG1–PG2) |
| Switching freq | 140 kHz | 140 kHz |
| Control method | dq-frame current control | Duty-cycle CC/CV |
| CAN role | Inter-module master + intra-module | Intra-module slave |
| Complexity | Higher (dual-core, PLL, dq-frame) | Lower (single-core, duty-cycle) |

## Migration Notes

- The `pdu-dab-firmware` repository will be renamed to `pdu-dcdc-firmware`
- MPLAB X project targets dsPIC33CK256MP506 (different device family — new MCC configuration required)
- Core control loop is simpler: duty-cycle register write vs phase-shift register write
- No inter-core mailbox needed — all processing in single execution context
- Same CAN protocol header (`pdu_can_protocol.h`) maintains compatibility with PFC controller

## References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/06-dsPIC33CH Controller Architecture]] — PFC controller (dual-core, retained)
- [[15-Microchip Polymorphic DC-DC Reference Design]] — Reference design details
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] — System-level firmware architecture
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/09-Microchip DAB Firmware Reference]] — Previous DAB firmware (deprecated)
