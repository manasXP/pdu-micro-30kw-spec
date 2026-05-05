---
tags: [PDU, firmware, architecture, dsPIC33AK, dsPIC33CK, PFC, DAB, 3-leg-interleave, CAN-FD, MSCSICPFC-REF5, DS70005603A]
created: 2026-02-22
updated: 2026-04-22
status: approved
---

# 06 — Firmware Architecture: PFC + DC-DC Supervisor + 3 DAB Leg Slaves

> [!summary] Rev 1.1 Architecture
> The 30 kW PDU firmware runs across **five MCUs per module** distributed over three controller domains:
> - **PFC domain:** 1× dsPIC33AK DSC (per MSCSICPFC/REF5, DS50002952B) — Vienna rectifier, 750 V bus regulation, system FSM, inter-module CAN-FD master. Broadcasts V_BUS on intra-module CAN-FD.
> - **DC-DC supervisor domain:** 1× dsPIC33CK256MP506 — CC/CV outer loop, 3-leg setpoint arbitration, 120° PWM phase distribution, intra-module CAN-FD master. Relays V_BUS from PFC to leg slaves.
> - **DC-DC leg domain × 3:** per-leg firmware on 1× dsPIC33CK256MP506 (secondary side) — identical across legs, differentiated by a 2-bit leg-ID strap (A/B/C). Leg firmware is ported from Microchip's DS70005603A reference with the primary-side V_BUS sense chain stripped (V_BUS now consumed from CAN-FD).
>
> Inter-domain comms via **intra-module CAN-FD** (5 nodes: PFC + supervisor + 3 legs). Inter-module comms via **inter-module CAN-FD** (PFC is master; stacks 5 modules to 150 kW).
>
> All MCUs are dsPIC on the same toolchain (MPLAB X + MCC).

> [!warning] Replaces Rev 0.9 Firmware Architecture
> Rev 0.9 had a single dsPIC33CK256MP506 for the Polymorphic DC-DC (4 PWMs, duty-cycle modulation). Rev 1.0 expanded DC-DC to 4× dsPIC33CK for the 3-leg DAB (24 PWMs, SPS modulation with 120° inter-leg phase shift); Rev 1.1 drops the 3× PIC16F1764 per-leg primary-aux V_BUS sense — V_BUS is now distributed via PFC intra-module CAN-FD broadcast (all three legs share the 750 V DC link). Final DC-DC stack: **4 MCUs** (1 supervisor + 3 legs). The PFC dsPIC33AK firmware itself is unchanged from Rev 0.9 aside from the bus setpoint bump (700 → 750 V) + V_BUS CAN-FD broadcast. The dsPIC33CH+MA330049 dual-core legacy language is fully retired.

---

## 1. Controller Domains

### 1.1 Domain Summary

| Domain | MCU | Role | PWM channels | ADC load | Critical timing |
|---|---|---|---|---|---|
| PFC | dsPIC33AK (single-core, DP-FP) | Vienna rectifier control + system FSM + inter-module CAN-FD master | 6 (PG1–PG3, complementary) | dq V/I, V_BUS, T_HS | 140 kHz ISR |
| DC-DC Supervisor | dsPIC33CK256MP506 (single-core) | CC/CV outer loop, leg arbitration, phase distribution, intra-module CAN-FD master | 1 (SYNC pulse only) | V_OUT_agg, I_OUT_agg | 1 kHz outer loop + 100 kHz SYNC |
| DC-DC Leg A | dsPIC33CK256MP506 (single-core) | Per-leg SPS PWM, inner current loop, ZVS monitor, CAN-FD slave (consumes V_BUS from supervisor) | 4 (PG1–PG4, primary+secondary H-bridges) | I_P, I_S, V_OUT, I_OUT, T_HS | 100 kHz ISR |
| DC-DC Leg B | dsPIC33CK256MP506 | (identical to Leg A firmware, differentiated by LEG_ID strap) | 4 | Same | 100 kHz ISR, phase-shifted 120° from Leg A |
| DC-DC Leg C | dsPIC33CK256MP506 | Identical | 4 | Same | Phase-shifted 240° from Leg A |

### 1.2 Physical Location

- **dsPIC33AK (PFC)**: on PFC-02 board, directly on PCB (no PIM).
- **DC-DC Supervisor dsPIC33CK**: on Controller board (formerly shared with old DC-DC on-board MCU).
- **3× Leg dsPIC33CK (secondary side)**: on DCDC-02 board, one per leg pocket. Use MPLAB DP-PIM socket per Microchip DS70005603A or direct on-PCB placement (prod optimization).
- **Isolation**: 4 kV reinforced per leg between primary (V_BUS-referenced) and secondary (battery-ref floating) sides. Primary-side passives only (gate drivers + UCC28600 12 V bias); no MCU on primary side.

---

## 2. PFC Firmware (dsPIC33AK, per MSCSICPFC/REF5 DS50002952B)

Ported almost verbatim from the Microchip reference firmware. Rev 1.0 changes:
- **Bus setpoint bumped 700 V → 750 V** (matches DS70005603A nominal input).
- **Inter-module CAN-FD master role retained** — 5-module stacking unchanged.
- **Intra-module CAN-FD role**: PFC is *intra-module master* for the overall system FSM but *slave* to the supervisor for DC-DC coordination (the supervisor arbitrates DC-DC setpoints; PFC maintains bus V independently).

Tasks on single dsPIC33AK core (DP-FP):
1. **140 kHz ISR** — dq current control (PG1–PG3), SRF-PLL, neutral-point balance
2. **1 kHz outer loop** — bus voltage regulation (750 V), power limit, thermal derate
3. **100 Hz system FSM** — 11 states: Reset → SelfTest → BusPrecharge → GridConnect → Run → Fault → Shutdown + 4 diagnostic
4. **CAN-FD stacks**: inter-module master (to 4 peer modules), intra-module slave (to supervisor)
5. **I/O**: relay/contactor drive, fan PWM, status LEDs

See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/PFC/10-Microchip Vienna PFC Reference Design]] for register-level detail (reference-aligned — defer to the PFC firmware repo for final truth).

---

## 3. DC-DC Supervisor Firmware (dsPIC33CK256MP506)

### 3.1 Role

Not in the PWM fast path. Supervisor is a "traffic cop" — accepts a charging command (V_OUT setpoint, I_OUT limit, mode = CV | CC | standby) from the PFC (over CAN-FD) and distributes per-leg setpoints while ensuring 120° phase offset and current share equalization.

### 3.2 Task Partition

| Task | Priority | Period | Function |
|---|---|---|---|
| SYNC pulse generator | Highest | 100 kHz | Generates phase-reference rising edge on SPI CS / GPIO; each leg uses this as PWM base phase |
| CC/CV outer loop | High | 1 kHz | Reads aggregate V_OUT, I_OUT (via CAN-FD from legs); PI-computes common setpoint θ_cmd → broadcasts to 3 legs with 0°/120°/240° phase offset |
| Leg-share equalizer | Medium | 100 Hz | Trims per-leg setpoint offsets to equalize leg currents (target imbalance ≤ 5%) |
| Fault aggregator | Medium | 100 Hz | Collects per-leg fault messages, promotes worst-case to system FSM; commands leg isolate/shutdown |
| Phase-shedding controller | Low | 10 Hz | Monitors total load; sheds legs below 33% / 66% thresholds with hysteresis |
| CAN-FD Master | Event-driven | — | Sends setpoints / heartbeats; receives telemetry + faults from 3 legs |
| CAN-FD Slave | Event-driven | — | Receives charge command from PFC; sends aggregate DC-DC status |
| Diagnostic / telemetry | Low | 10 Hz | Collates leg metrics for UART / IDE visibility |

### 3.3 Setpoint Distribution Protocol (CAN-FD, intra-module)

```
Supervisor → Leg A:    CmdID 0x101   payload = [θ_A, F_sw_A, EN_A, PHASE_A=0x00]
Supervisor → Leg B:    CmdID 0x102   payload = [θ_B, F_sw_B, EN_B, PHASE_B=0x55]  // 120°
Supervisor → Leg C:    CmdID 0x103   payload = [θ_C, F_sw_C, EN_C, PHASE_C=0xAA]  // 240°

Leg A → Supervisor:    MsgID 0x201   payload = [V_BUS, I_P, I_S, V_OUT, I_OUT, T_HS, faults]
Leg B → Supervisor:    MsgID 0x202   payload = ...
Leg C → Supervisor:    MsgID 0x203   payload = ...
```

Frame rate: 1 kHz (setpoint + telemetry), 10 kHz permissible for faster-response scenarios.

### 3.4 SYNC Mechanism

Per DS70005603A implicit design (not documented in ref since it's single-leg), we need inter-leg phase sync. Chosen approach: supervisor generates a **100 kHz square wave on dedicated GPIO** that is routed to each leg's dsPIC33CK via the Controller↔DCDC backplane connector. Each leg's PWM Start-of-Cycle (SOC) is re-synced to this edge + its local PHASE offset. If SYNC lost, legs free-run at local oscillator within ~100 ppm — beat pattern emerges but module remains functional at derated power.

---

## 4. DC-DC Leg Firmware (dsPIC33CK256MP506 per leg)

### 4.1 Ported from DS70005603A

Leg firmware is a direct port of Microchip's 11 kW DAB Demonstration Application code. Per-leg scope:

| Block | Details |
|---|---|
| PWM (PG1–PG4) | 4 generators → 8 outputs driving primary + secondary H-bridges. 100 kHz nominal (65–230 kHz adaptive). SPS modulation (phase shift θ between primary and secondary). |
| Inner current loop | Maps supervisor θ_cmd to local PWM phase; closes inner current loop on I_P / I_S telemetry |
| ZVS monitor | Tracks gate-drive dv/dt + I_L at switching instant; flags hard-switching events |
| Adaptive F_sw | Raises F_sw from 100 → 230 kHz at light load to preserve ZVS |
| Trapezoidal modulation | Implicit in SPS — magnetizing current control via duty-cycle offset |
| Fault watchdog | Per-leg OCP (I_P / I_S over-current), OVP (V_OUT > 950 V), OTP (T_HS > 110 °C), DESAT from gate drivers |
| CAN-FD slave | Receives setpoint from supervisor, reports telemetry |

### 4.2 LEG_ID Strap

Each leg's PCB has a 2-bit jumper / strap encoding A = 00, B = 01, C = 10. Firmware reads the strap at boot and registers the appropriate CAN-FD ID pair (0x10X / 0x20X). PHASE offset is programmed by the supervisor over CAN-FD (LEG_ID is only used for addressing).

### 4.3 Primary-Side V_BUS Source (Rev 1.1)

No MCU on the primary side. V_BUS is measured by the PFC (its own bus regulation target, SELV-referenced sense) and broadcast on intra-module CAN-FD at 1 kHz; the supervisor relays it to each leg slave at the per-leg control-loop rate (typically 1 kHz mirror, with the leg running its inner SPS loop at 100 kHz using the latched CAN value). All three DAB legs share the same 750 V DC link, so one measurement suffices.

This diverges from the Microchip DS70005603A reference, which places a PIC16F1764 on each leg's primary side and couples V_BUS across the isolation barrier via 10 kHz PWM + TLP2770E opto + RC LPF + MCP6V91 → secondary ADC (see [[17-Microchip 11kW DAB Reference Design]] §4.1). The reference chain has no purpose here since the PFC already measures the shared bus; removing it retires 3× PIC16F1764 + 3× opto chain and the XC8 toolchain.

Primary-side UV fault interlock (if retained) runs as a simple opto-GPIO from a resistor-divider comparator on primary, latched into the leg dsPIC33CK IRQ pin. No PWM-modulated sense.

---

## 5. HS-PWM Resource Map

### 5.1 Per-Leg PWM (dsPIC33CK256MP506)

| Generator | Signals | Function | F_sw |
|---|---|---|---|
| PG1 | PG1H / PG1L | Primary H-bridge high/low of leg A (Dp1 / Dp1') | 100 kHz |
| PG2 | PG2H / PG2L | Primary H-bridge high/low of leg A (Dp2 / Dp2') | 100 kHz |
| PG3 | PG3H / PG3L | Secondary H-bridge high/low (Ds1 / Ds1') | 100 kHz, θ-phase-shifted vs PG1 |
| PG4 | PG4H / PG4L | Secondary H-bridge high/low (Ds2 / Ds2') | 100 kHz, θ-phase-shifted vs PG2 |

Dead time: ~100 ns programmable per PGxDT.

### 5.2 Inter-Leg Phase Base

Leg A base phase = 0°; Leg B = 120°; Leg C = 240°. Enforced by supervisor SYNC pulse. Each leg's PG1 base is aligned to SYNC + PHASE; PG3 base adds θ (SPS phase shift).

### 5.3 Supervisor PWM

PG1 on supervisor dsPIC33CK emits the 100 kHz SYNC pulse only. No power PWM needed. Resource available for future DPS/TPS extension.

### 5.4 PFC PWM (dsPIC33AK)

Unchanged Rev 0.9 — PG1–PG3 × 6 outputs drive Vienna switch cells at 140 kHz. Fault inputs FLT1–FLT3 wired to gate-driver DESAT outputs.

---

## 6. CAN-FD Bus Topology

### 6.1 Intra-Module CAN-FD (1 Mbps nominal, 5 Mbps data)

5 nodes on a single bus inside the module:

```
PFC (dsPIC33AK) ← → Supervisor (dsPIC33CK) ← → Leg A (dsPIC33CK) ← → Leg B ← → Leg C
                                           ↑
                            Bus runs along Controller↔DCDC connector + PFC→Controller connector.
```

Messages:
- `0x001` PFC→Supervisor: V_BUS, phase currents, grid status (1 kHz)
- `0x010` Supervisor→PFC: bus setpoint command (rare; mostly reactive)
- `0x101–103` Supervisor→Legs: phase-shift setpoints (1 kHz)
- `0x201–203` Legs→Supervisor: telemetry (1 kHz) + fault alerts (event-driven)
- `0x300` Supervisor→All: global heartbeat + shutdown (10 Hz)

### 6.2 Inter-Module CAN-FD (5 Mbps)

Unchanged from Rev 0.9. PFC dsPIC33AK is master; 4 peer modules are slaves. Stacking protocol = 5 modules × 30 kW = 150 kW.

---

## 7. Startup and Shutdown Choreography

Simplified — see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/02-Power-On Sequence and Ramp Control]] for full sequence.

1. PFC dsPIC33AK boots (aux supply UCC28600 + MIC2176 provides 24 V + 5 V). Runs SelfTest → BusPrecharge → GridConnect. Bus reaches 750 V in ~1 s.
2. Supervisor dsPIC33CK boots. Waits for PFC to report "Bus Ready" (V_BUS > 700 V) over CAN-FD.
3. Supervisor initiates leg bring-up sequentially: Leg A → Leg B → Leg C at 100 ms intervals. Each leg's primary-side aux supply (UCC28600 flyback off V_BUS) starts once bus is stable (powers gate drivers); the leg dsPIC33CK boots on its own secondary-side bias and receives V_BUS via CAN-FD before enabling PWM.
4. Once all 3 legs report "Ready", supervisor commands a synchronized soft-start: θ ramps from 0 → setpoint at 1 V/ms slew on V_OUT (DS70005603A §2 limit).
5. At steady state, supervisor CC/CV loop regulates V_OUT or I_OUT per external command.

Shutdown: reverse — supervisor commands θ → 0 (1 V/ms), disables legs, PFC disconnects contactor.

---

## 8. Fault Coordination

Per-leg OCP / OVP / OTP / DESAT → leg dsPIC33CK disables local PWM within 1 µs (hardware fault logic) + sends CAN-FD fault alert. Supervisor:
- Receives fault → promotes leg to "Faulted" state → aggregates in system FSM.
- If 1 leg faulted: system continues at 20 kW (2/3 mode); supervisor re-phases surviving 2 legs to 0° / 180°.
- If 2 legs faulted: system continues at 10 kW (1/3 mode) or shuts down if operator policy forbids.
- All 3 faulted → shut down; relay contactor open; report.

See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/03-Fault State Machine and Recovery]] for full state machine.

---

## 9. Firmware Repositories

| Repo | MCUs | Framework |
|---|---|---|
| `pdu-pfc-firmware` | 1× dsPIC33AK (PFC) | MPLAB X + MCC + Microchip MSCSICPFC/REF5 reference code |
| `pdu-dcdc-firmware` | 1× dsPIC33CK (supervisor) + 3× dsPIC33CK (legs) | MPLAB X + MCC. Legs run Microchip DS70005603A reference firmware with the primary-side V_BUS sense chain stripped (V_BUS consumed from intra-module CAN-FD) |

Shared header: `pdu_can_protocol.h` (CAN-FD message IDs + payload structs) — version-locked across PFC, supervisor, and leg code.

**Migration status**: `pdu-dcdc-firmware` repo migration from Rev 0.9 single-MCU Polymorphic to Rev 1.1 4-MCU DAB (1 supervisor + 3 legs, no primary-aux) is out-of-scope for this spec update. To be tracked as a follow-on task in [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-PM/Epics/EP-03 Firmware Bring-Up]].

---

## 10. Related Documents

- [[17-Microchip 11kW DAB Reference Design]] — DS70005603A per-leg reference
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/PFC/10-Microchip Vienna PFC Reference Design]] — MSCSICPFC/REF5 PFC reference
- [[16-dsPIC33CK Controller Architecture]] — Controller selection + partitioning
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/01-Application State Machine]] — Supervisor FSM + leg FSM
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/02-Power-On Sequence and Ramp Control]]
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/03-Fault State Machine and Recovery]]
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/04-DAB Light-Load Mode]]
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/05-CAN Master and Module Stacking]]
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/06-ADC Pipeline and DMA Configuration]]
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/07-Neutral Point Balancing]] — PFC-only, unchanged

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial — dsPIC33CH dual-core for PFC + dsPIC33CK for 3-phase DAB |
| 0.8 | 2026-03-12 | Manas Pradhan | Polymorphic DC-DC: single dsPIC33CK, 4 PWMs, duty-cycle |
| 0.9 | 2026-04-21 | Manas Pradhan | PFC migrated to dsPIC33AK (single-core DP-FP, integrated CAN-FD) per MSCSICPFC/REF5 DS50002952B. Legacy dsPIC33CH content flagged for sub-doc cleanup. |
| **1.0** | **2026-04-22** | **Manas Pradhan** | **3-leg DAB DC-DC per DS70005603A × 3**. DC-DC controller domain expands from 1 MCU to **7 MCUs** (1 supervisor dsPIC33CK + 3 leg dsPIC33CK + 3 PIC16F1764 primary-aux). Per-leg firmware ported from Microchip 11 kW DAB demo unchanged. Supervisor is new code: CC/CV outer loop, setpoint arbitration, 120° phase distribution via CAN-FD + GPIO SYNC. Inter-module CAN-FD master (PFC) and inter-module stacking protocol unchanged. PFC bus setpoint 700 → 750 V. |
| **1.1** | **2026-04-22** | **Manas Pradhan** | **Removed 3× PIC16F1764 primary-side auxiliary MCUs + associated V_BUS sense chain (TLP2770E opto, MCP6V91, RC LPF).** All three DAB legs share the same 750 V DC bus; V_BUS now sourced from the PFC's intra-module CAN-FD broadcast. DC-DC MCU count 7 → **4** (1 supervisor + 3 leg slaves). Module MCU count 8 → **5**. BOM savings ≈ $12–15/module @ 100 qty. Retires XC8 toolchain requirement. UCC28600D primary-side 12 V bias retained (gate-driver bias). §4.3 rewritten; leg-domain ADC load drops V_BUS. PFC firmware gains a 1 kHz V_BUS CAN broadcast (small addition to Rev 0.9 baseline). Firmware-repo and KiCad updates tracked as follow-on in [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-PM/Epics/EP-03 Firmware Bring-Up]]. |
