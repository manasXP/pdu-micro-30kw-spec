---
tags: [PDU, firmware, state-machine, dsPIC33AK, dsPIC33CK, DAB, 3-leg-interleave, implementation]
created: 2026-02-22
updated: 2026-04-22
status: stale — superseded by Rev 1.0 firmware architecture
---

# 01 – Application State Machine

> [!warning] Rev 1.1 — Content Stale
> This document describes the Rev 0.9 single-DC-DC-MCU FSM (6 states on a single dsPIC33CK). Rev 1.0/1.1 moves DC-DC to **supervisor + 3 leg slaves** per DS70005603A × 3 (Rev 1.1 retires the per-leg PIC16F1764 primary-aux; V_BUS via intra-module CAN-FD from PFC). Authoritative architecture is in [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] §3–4. New FSMs to be documented in firmware-repo migration ([[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-PM/Epics/EP-03 Firmware Bring-Up]]):
> - **Supervisor FSM** (~8 states): Init → SelfTest → WaitForPFC → LegBringupA → LegBringupB → LegBringupC → Run → Fault (degraded-aware).
> - **Per-leg FSM** (~6 states per DS70005603A): Init → SelfTest → WaitEnable → SoftStart → Run → Fault. Identical firmware across Leg A/B/C; differentiated by LEG_ID strap + supervisor-assigned PHASE.
> - **Degraded mode** (N-1 leg) is a first-class supervisor state.

> [!note] Scope (historical — Rev 0.9)
> This document defines the top-level application state machines for the 30 kW PDU firmware. The PFC PIM uses a dsPIC33CH512MP506 (dual-core). The DC-DC controller uses a dsPIC33CK256MP506 (single-core). Each runs its own state machine. Inter-controller coordination uses CAN-FD messaging. For HS-PWM resource mapping, ADC allocation, and control loop structures, see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]]. For HW-side power-on sequencing (NTC, relay, contactor), see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/08-Power-On Sequence and Inrush Management]].

> [!tip] PFC PIM + DC-DC Controller Architecture
> The PFC PIM contains a dsPIC33CH512MP506 dual-core DSC with master and slave cores. Intra-PIM communication (master ↔ slave) uses the MSI (Master-Slave Interface) mailbox. The DC-DC controller is a dsPIC33CK256MP506 single-core DSC mounted on the DC-DC board. Inter-controller communication (PFC PIM ↔ DC-DC controller) uses CAN-FD messages. The PFC PIM is the system coordinator — it sequences the DC-DC controller via CAN commands.

---

## 1. State Enumeration

Each controller runs its own top-level state machine in its main loop at 1 kHz. The PFC PIM acts as system coordinator and has the larger state set. The DC-DC controller has a reduced state set and waits for CAN commands from the PFC PIM before progressing.

### 1.1 PFC PIM States (11 states)

```c
typedef enum {
    PFC_POWER_ON        = 0,   // HW init, peripheral config
    PFC_STANDBY         = 1,   // Waiting for enable command (CAN from charger controller)
    PFC_PLL_LOCK        = 2,   // SRF-PLL acquiring grid angle
    PFC_SOFT_START      = 3,   // PFC bus voltage ramp (slave core PWM)
    PFC_WAIT_DCDC_READY = 4,   // Bus stable; CAN enable sent to DC-DC controller; awaiting DCDC ONLINE
    PFC_RUN             = 5,   // Normal CC/CV charging
    PFC_DERATE          = 6,   // Thermal or input derate active
    PFC_FAULT           = 7,   // Fault condition — outputs disabled
    PFC_SHUTDOWN        = 8,   // Controlled ramp-down
    PFC_DISABLED        = 9,   // Outputs permanently off until power cycle
} PfcState_t;
```

### 1.2 DC-DC Controller States (6 states)

```c
typedef enum {
    DCDC_INIT           = 0,   // HW init, peripheral config
    DCDC_FAULT_CHECK    = 1,   // Pre-flight checks, CAN link verify
    DCDC_STANDBY        = 2,   // Waiting for CAN enable from PFC PIM
    DCDC_SOFT_START     = 3,   // DC-DC output voltage ramp (duty-cycle ramp)
    DCDC_ONLINE         = 4,   // Normal power transfer, CC/CV regulation
    DCDC_FAULT          = 5,   // Fault condition — outputs disabled
} DcdcState_t;
```

---

## 2. ASCII State Diagrams

### 2.1 PFC PIM State Machine

```
                          ┌──────────────────────────────────────────────────────┐
                          │                                                      │
                          v                                                      │
                    ┌──────────┐    init_ok      ┌──────────┐                   │
     Power ──────>  │ POWER_ON │ ──────────────> │ STANDBY  │                   │
                    └──────────┘                 └──────────┘                   │
                          │                        │    ^                       │
                          │ init_fail              │    │ stop_cmd              │
                          v                        │    │                       │
                    ┌──────────┐                   │    │                       │
                    │ DISABLED │ <─────────────────┼────┼──────────────────┐    │
                    └──────────┘  unrecoverable    │    │                  │    │
                                                   │ enable_cmd            │    │
                                                   v                       │    │
                                             ┌──────────┐                  │    │
                                             │ PLL_LOCK │                  │    │
                                             └──────────┘                  │    │
                                               │    │                      │    │
                                    pll_locked │    │ timeout               │    │
                                               v    v                      │    │
                                        ┌───────────────┐                  │    │
                                        │ SOFT_START_PFC│                  │    │
                                        └───────────────┘                  │    │
                                               │    │                      │    │
                                    vbus_ok    │    │ fault                 │    │
                                               v    │                      │    │
                                      ┌────────────────────┐               │    │
                                      │  WAIT_DCDC_READY    │               │    │
                                      │(CAN enable→DC-DC)  │               │    │
                                      └────────────────────┘               │    │
                                               │    │                      │    │
                           DCDC reports ONLINE │    │ timeout / fault      │    │
                                               v    │                      │    │
                                         ┌─────────┐                       │    │
                                ┌──────> │   RUN   │ ───────┐              │    │
                                │        └─────────┘        │              │    │
                                │          │    │           │              │    │
                                │  thermal │    │ fault     │              │    │
                                │  clear   │    │           │              │    │
                                │          v    │           │              │    │
                                │       ┌────────┐          │              │    │
                                └────── │ DERATE │          │              │    │
                                        └────────┘          │              │    │
                                           │                │              │    │
                                      fault│                │              │    │
                                           v                v              │    │
                                        ┌─────────────────────┐            │
                                        │       FAULT         │            │
                                        └─────────────────────┘            │
                                           │          │                    │
                                  retry_ok │          │ latch              │
                                           │          v                    │
                                           │     ┌──────────┐              │
                                           │     │ DISABLED │              │
                                           │     └──────────┘              │
                                           v                               │
                                        ┌──────────┐                       │
                              ┌──────── │ SHUTDOWN │ <─────────────────────┘
                              │         └──────────┘   stop_cmd
                              │ done
                              v
                         ┌──────────┐
                         │ STANDBY  │
                         └──────────┘
```

### 2.2 DC-DC Controller State Machine

```
                    ┌──────────┐    init_ok    ┌──────────────┐
     Power ──────>  │   INIT   │ ────────────> │ FAULT_CHECK  │
                    └──────────┘               └──────────────┘
                                                   │
                                                   │ checks_ok
                                                   v
                                              ┌──────────┐
                                              │ STANDBY  │ <──────────────┐
                                              └──────────┘                │
                                                   │                      │
                                                   │ CAN enable from      │
                                                   │ PFC PIM              │
                                                   v                      │
                                          ┌───────────────┐               │
                                          │  SOFT_START   │               │
                                          └───────────────┘               │
                                               │    │                     │
                                    vout_ok    │    │ fault                │
                                               v    │                     │
                                         ┌─────────┐                      │
                                         │ ONLINE  │                      │
                                         └─────────┘                      │
                                           │    │                         │
                              stop_cmd /   │    │ fault                   │
                              CAN disable  │    │                         │
                                           │    v                         │
                                           │  ┌─────────┐                 │
                                           │  │  FAULT  │                 │
                                           │  └─────────┘                 │
                                           │     │                        │
                                           │     │ retry / clear          │
                                           v     v                        │
                                        ┌──────────┐                      │
                                        │ STANDBY  │ ────────────────────┘
                                        └──────────┘   done → STANDBY
```

---

## 3. State Transition Tables

### 3.1 PFC PIM Transitions

| # | Source State | Event / Trigger | Guard Condition | Target State | Action |
|---|-------------|----------------|-----------------|--------------|--------|
| 1 | POWER_ON | Peripheral init complete | All self-tests pass | STANDBY | Set status LED green-blink |
| 2 | POWER_ON | Init failure | HS-PWM PG init fail OR ADC self-cal fail | DISABLED | Log fault, set LED red-solid |
| 3 | STANDBY | Enable command (CAN from charger controller) | V_aux_12V within range | PLL_LOCK | Start SRF-PLL, enable ADC scan trigger |
| 4 | STANDBY | Stop command | — | STANDBY | No-op (already idle) |
| 5 | PLL_LOCK | PLL locked | V_q < 5 V for 20 consecutive samples | SOFT_START_PFC | Enable HS-PWM PFC outputs (slave core via MSI) |
| 6 | PLL_LOCK | Timeout | t > 2 s | FAULT | Log PLL_LOCK_TIMEOUT |
| 7 | PLL_LOCK | Grid absent | V_grid_rms < 100 V | FAULT | Log GRID_ABSENT |
| 8 | SOFT_START_PFC | V_bus reached target | V_bus > V_target − 10 V, stable for 50 ms | WAIT_DCDC_READY | Send CAN PFC→DCDC_CMD.enable = 1 to DC-DC controller |
| 9 | SOFT_START_PFC | Timeout | t > 5 s | FAULT | Log PFC_START_TIMEOUT |
| 10 | SOFT_START_PFC | Fault (OVP/OCP) | PGxFPCI fault latch or MSI fault mailbox | FAULT | PWM outputs override-disabled, log fault |
| 11 | WAIT_DCDC_READY | DC-DC controller reports RUN | CAN DCDC→PFC_STATUS.state == DCDC_ONLINE | RUN | Enable CAN status broadcast to charger controller |
| 12 | WAIT_DCDC_READY | Timeout | t > 8 s | FAULT | Log DCDC_READY_TIMEOUT; send CAN disable to DC-DC controller |
| 13 | WAIT_DCDC_READY | Fault (local or DC-DC) | PGxFPCI fault latch, MSI fault, or CAN DC-DC fault report | FAULT | PWM outputs override-disabled; send CAN disable to DC-DC controller |
| 14 | RUN | Thermal warning | T_SiC > 100°C OR T_mag > 120°C OR T_amb > 55°C | DERATE | Reduce I_ref per derate curve; send derate cmd to DC-DC controller via CAN |
| 15 | RUN | Critical fault | PGxFPCI fault input OR SW OVP/OCP | FAULT | Immediate PWM override-disable; send CAN disable to DC-DC controller |
| 16 | RUN | Stop command (CAN from charger controller) | — | SHUTDOWN | Begin controlled ramp-down; send CAN stop to DC-DC controller |
| 17 | RUN | Charger CAN timeout (50 ms) | No charger controller cmd for 50 ms | DERATE | Reduce to 50% rated |
| 18 | RUN | Charger CAN timeout (200 ms) | No charger controller cmd for 200 ms | SHUTDOWN | Controlled shutdown; send CAN stop to DC-DC controller |
| 19 | RUN | DC-DC controller fault report | CAN DCDC→PFC_STATUS.fault != NONE | FAULT | Log DC-DC fault; disable PFC outputs |
| 20 | DERATE | Thermal cleared | All temps below warning − hysteresis | RUN | Restore full I_ref; send CAN restore to DC-DC controller |
| 21 | DERATE | Critical fault | PGxFPCI fault OR temp exceeds shutdown | FAULT | Immediate override-disable; send CAN disable to DC-DC controller |
| 22 | DERATE | Stop command | — | SHUTDOWN | Begin ramp-down; send CAN stop to DC-DC controller |
| 23 | FAULT | Retry OK (major fault) | retry_count < 3, cooldown elapsed | PLL_LOCK | Increment retry, restart sequence |
| 24 | FAULT | Latch (critical fault) | Unrecoverable fault type | DISABLED | Permanent off, log to flash |
| 25 | FAULT | Clear command (diagnostic) | Operator clears via CAN diag | STANDBY | Reset fault flags |
| 26 | SHUTDOWN | Ramp complete | I_out < 0.5 A, contactors open | STANDBY | Disable HS-PWM outputs (OVRCON); send CAN disable to DC-DC controller |
| 27 | SHUTDOWN | Fault during ramp | PGxFPCI fault input | FAULT | Immediate override-disable |
| 28 | DISABLED | Power cycle only | — | POWER_ON | Full HW reset |

### 3.2 DC-DC Controller Transitions

| # | Source State | Event / Trigger | Guard Condition | Target State | Action |
|---|-------------|----------------|-----------------|--------------|--------|
| 1 | INIT | Peripheral init complete | All self-tests pass | FAULT_CHECK | Begin pre-flight checks |
| 2 | FAULT_CHECK | Pre-flight OK | CAN link verified, ADC cal OK | STANDBY | Set status LED green-blink; begin CAN heartbeat |
| 3 | FAULT_CHECK | Pre-flight fail | — | FAULT | Log init fault |
| 4 | STANDBY | CAN enable from PFC PIM | PFC→DCDC_CMD.enable == 1 | SOFT_START | Begin DC-DC duty-cycle ramp |
| 5 | STANDBY | CAN disable / stop | — | STANDBY | No-op (already idle) |
| 6 | SOFT_START | V_out reached target | V_out within ±2% of V_ref for 100 ms | ONLINE | Send CAN DCDC→PFC_STATUS.state = DCDC_ONLINE |
| 7 | SOFT_START | Timeout | t > 5 s | FAULT | Log DCDC_START_TIMEOUT; send CAN fault report to PFC PIM |
| 8 | SOFT_START | Fault (OVP/OCP) | PGxFPCI fault latch | FAULT | PWM override-disable; send CAN fault report to PFC PIM |
| 9 | ONLINE | CAN stop from PFC PIM | PFC→DCDC_CMD.stop == 1 | STANDBY | Ramp duty cycle to 0, disable outputs |
| 10 | ONLINE | CAN derate from PFC PIM | PFC→DCDC_CMD.derate_pct set | ONLINE | Reduce duty cycle per derate percentage (stays in ONLINE) |
| 11 | ONLINE | Critical fault | PGxFPCI fault input OR SW OVP/OCP | FAULT | Immediate PWM override-disable; send CAN fault report to PFC PIM |
| 12 | ONLINE | PFC PIM CAN timeout (200 ms) | No PFC→DCDC cmd for 200 ms | FAULT | Autonomous fault; send CAN fault report |
| 13 | FAULT | CAN clear from PFC PIM | PFC→DCDC_CMD.clear == 1, cooldown elapsed | STANDBY | Reset fault flags |
| 14 | FAULT | Latch (critical) | Unrecoverable fault type | FAULT | Stay latched; only power cycle exits |

---

## 4. Inter-Controller CAN-FD Messages

| Message ID | Direction | Period | Payload | Purpose |
|-----------|-----------|--------|---------|---------|
| 0x100 | PFC → DC-DC | On-event | enable, stop, clear, derate_pct | PFC PIM commands to DC-DC controller |
| 0x101 | DC-DC → PFC | 10 ms | state, fault, V_out, I_out, T_dcdc | DC-DC controller status report to PFC PIM |
| 0x110 | PFC → Charger | 10 ms | state, V_bus, V_out, I_out, fault | Module status to charger controller |
| 0x111 | Charger → PFC | 10 ms | enable, stop, V_ref, I_ref | Charger controller commands |

> [!note] CAN vs. MSI
> CAN-FD is used for inter-controller communication (PFC PIM ↔ DC-DC controller) and charger controller communication. The MSI mailbox is used exclusively for intra-PIM communication (master core ↔ slave core within the PFC PIM). The DC-DC controller (dsPIC33CK, single-core) does not use MSI.

---

## 5. Timeout Table

| PIM | State | Timeout | Action on Timeout |
|-----|-------|---------|-------------------|
| PFC | PLL_LOCK | 2 s | → FAULT (PLL_LOCK_TIMEOUT) |
| PFC | SOFT_START_PFC | 5 s | → FAULT (PFC_START_TIMEOUT) |
| PFC | WAIT_DCDC_READY | 8 s | → FAULT (DCDC_READY_TIMEOUT) |
| DCDC | SOFT_START | 5 s | → FAULT (DCDC_START_TIMEOUT) |
| DCDC | PFC CAN watchdog | 200 ms | → FAULT (autonomous) |
| PFC | SHUTDOWN | 3 s | → FAULT (SHUTDOWN_TIMEOUT) — force idle |
| PFC | FAULT (retry cooldown) | 10 s | Allow retry attempt |
| PFC | DERATE (charger CAN watchdog) | 200 ms from last 50 ms warning | → SHUTDOWN |

**Charger CAN watchdog (PFC PIM, slave mode):**

| Threshold | Action |
|-----------|--------|
| 50 ms without charger controller command | → DERATE (50% rated) |
| 200 ms without charger controller command | → SHUTDOWN |

**PFC PIM CAN watchdog (DC-DC controller):**

| Threshold | Action |
|-----------|--------|
| 200 ms without PFC PIM command | → SHUTDOWN (autonomous) |

---

## 6. Startup Sequence (Cross-PIM)

The full system startup involves coordinated sequencing between both PIMs:

```
Time  PFC PIM                              CAN-FD                     DC-DC controller
─────┬────────────────────────────────────┬──────────────────────────┬──────────────────────
 t0  │ POWER_ON → STANDBY                │                          │ POWER_ON → STANDBY
     │   (waiting for charger enable)     │                          │   (waiting for PFC)
 t1  │ STANDBY → PLL_LOCK                │                          │
     │   (charger sends enable)           │                          │
 t2  │ PLL_LOCK → SOFT_START_PFC         │                          │
     │   (PLL locked, bus voltage ramp)   │                          │
 t3  │ SOFT_START_PFC → WAIT_DCDC_READY   │ ─── PFC→DCDC enable ───> │
     │   (V_bus stable)                   │                          │ STANDBY → SOFT_START
     │                                    │                          │   (phase-shift ramp)
 t4  │                                    │ <── DCDC status: ONLINE ── │ SOFT_START → ONLINE
     │ WAIT_DCDC_READY → RUN              │                          │   (V_out stable)
     │   (system operational)             │                          │
─────┴────────────────────────────────────┴──────────────────────────┴──────────────────────
```

---

## 7. ISR Priority vs. Main-Loop Transitions

State transitions are **requested** by ISRs via atomic flags but **executed** in the master core main loop to avoid priority inversion and complex critical sections. This applies identically on both PIMs.

> [!warning] Dual-Core Fault Path (Intra-PIM)
> Within the PFC PIM, slave core faults (PFC OCP/OVP) are written to the MSI mailbox by the slave ISR. The master core reads the MSI mailbox at the top of each state machine iteration. Worst-case latency for a slave-originated fault reaching the state machine is one main-loop period (1 ms). The DC-DC controller (single-core) handles faults directly in its ISR.

> [!warning] Inter-PIM Fault Path
> Faults crossing PIM boundaries travel via CAN-FD. The DC-DC controller sends fault reports in its 10 ms status message or immediately on critical fault. The PFC PIM checks the CAN Rx buffer each main-loop iteration. Worst-case inter-PIM fault latency is ~11 ms (10 ms CAN cycle + 1 ms main loop). For critical faults, the DC-DC controller sends an immediate CAN fault frame, reducing latency to ~2 ms.

### 7.1 PFC PIM ISR / Main-Loop Structure

```
PFC PIM Master Core ISR context (cannot change state directly):
  ├── PWM Fault ISR (PGxFPCI)       → sets g_fault_pending = FAULT_OVP / FAULT_OCP
  ├── CAN-FD Rx ISR                  → sets g_can_cmd_pending (charger), g_dcdc_status_pending (DC-DC controller)
  └── Timer ISR (1 kHz background)   → g_tick_ms++

PFC PIM Slave Core ISR context:
  ├── PFC Current ISR (PG1)          → runs PFC current loop; sets PFC fault in MSI mailbox
  └── PFC status flags               → writes g_pfc_vbus_ok to MSI data register

PFC PIM Master Core Main Loop (1 kHz, executes transitions):
  └── PFC_SM_Run()
      ├── Reads MSI mailbox (slave fault flags, PFC status)
      ├── Reads CAN Rx (DC-DC controller status, charger commands)
      ├── Reads master atomic flags
      ├── Evaluates guards
      ├── Executes transition actions
      └── Clears flags
```

### 7.2 DC-DC Controller ISR / Main-Loop Structure

```
DC-DC Controller (dsPIC33CK256MP506, Single Core):

ISR context (cannot change state directly):
  ├── PWM Fault ISR (PGxFPCI)       → sets g_fault_pending = FAULT_OVP / FAULT_OCP
  ├── DC-DC Current Control ISR (PG1) → 140 kHz, sets g_dcdc_vout_ok flag
  ├── CAN-FD Rx ISR                  → sets g_pfc_cmd_pending (commands from PFC PIM)
  └── Timer ISR (1 kHz background)   → g_tick_ms++

Main Loop (1 kHz, executes transitions):
  └── DCDC_SM_Run()
      ├── Reads CAN Rx (PFC PIM commands)
      ├── Reads atomic flags from ISRs
      ├── Evaluates guards
      ├── Executes transition actions
      └── Clears flags
```

### 7.3 Priority Table (same for both PIMs)

**Priority order (highest first) — dsPIC33CH interrupt priority levels:**

| Priority | ISR | dsPIC IPL | Core |
|----------|-----|-----------|------|
| IPL7 (highest) | PWM Fault (PGxFPCI) | 7 | Master |
| IPL6 | Primary Control Loop (PG ISR) | 6 | Slave |
| IPL5 | Secondary Control (PG ISR) | 5 | Master |
| IPL4 | CAN-FD Rx | 4 | Master |
| IPL1 | Timer (1 kHz background) | 1 | Master |
| — | Main loop (state machine) | Thread mode | Master |

---

## 8. Pseudocode: `PFC_SM_Run()` (PFC PIM)

Called from `main()` on the PFC PIM master core at 1 kHz (Timer1 tick).

```c
void PFC_SM_Run(void)
{
    uint32_t now = g_tick_ms;  /* incremented by Timer1 ISR */

    /* ── Intra-PIM: Read slave core fault/status via MSI mailbox ── */
    MSI_ReadMailbox(&g_slave_status);
    if (g_slave_status.fault != FAULT_NONE) {
        __atomic_exchange_n(&g_fault_pending, g_slave_status.fault, __ATOMIC_SEQ_CST);
    }
    g_pfc_vbus_ok = g_slave_status.pfc_vbus_ok;

    /* ── Inter-PIM: Read DC-DC controller status via CAN-FD Rx buffer ── */
    if (g_dcdc_status_pending) {
        CAN_ReadDabStatus(&g_dcdc_pim_status);  /* DCDC→PFC_STATUS (0x101) */
        g_dcdc_status_pending = 0;
    }

    /* Check for pending fault flag from ISR (highest priority) */
    uint32_t fault = __atomic_exchange_n(&g_fault_pending, 0, __ATOMIC_SEQ_CST);
    if (fault != FAULT_NONE && g_pfc_state != PFC_FAULT && g_pfc_state != PFC_DISABLED) {
        CAN_SendDabCmd(DCDC_CMD_DISABLE);  /* tell DC-DC controller to stop */
        Fault_Enter(fault);
        return;
    }

    /* Check for DC-DC controller fault report via CAN */
    if (g_dcdc_pim_status.fault != FAULT_NONE
        && g_pfc_state != PFC_FAULT && g_pfc_state != PFC_DISABLED) {
        Fault_Enter(FAULT_DCDC_REMOTE | g_dcdc_pim_status.fault);
        return;
    }

    switch (g_pfc_state) {

    case PFC_POWER_ON:
        if (g_init_ok) {
            State_Transition(PFC_STANDBY);
        } else {
            State_Transition(PFC_DISABLED);
        }
        break;

    case PFC_STANDBY:
        /* Waiting for enable command via CAN from charger controller */
        if (g_can_cmd_pending & CMD_ENABLE) {
            g_can_cmd_pending &= ~CMD_ENABLE;
            if (AuxRail_OK()) {
                g_state_timer = now;
                PLL_Start();
                State_Transition(PFC_PLL_LOCK);
            }
        }
        break;

    case PFC_PLL_LOCK:
        if (PLL_IsLocked()) {
            g_state_timer = now;
            PFC_SoftStart_Begin();  /* sends start command to slave core via MSI */
            State_Transition(PFC_SOFT_START);
        } else if ((now - g_state_timer) > PLL_LOCK_TIMEOUT_MS) {
            Fault_Enter(FAULT_PLL_TIMEOUT);
        }
        break;

    case PFC_SOFT_START:
        PFC_SoftStart_Tick();  /* see [[02-Power-On Sequence and Ramp Control]] */
        if (g_pfc_vbus_ok && (now - g_vbus_stable_since) > 50) {
            g_state_timer = now;
            CAN_SendDabCmd(DCDC_CMD_ENABLE);  /* PFC→DCDC: enable via CAN-FD (0x100) */
            State_Transition(PFC_WAIT_DCDC_READY);
        } else if ((now - g_state_timer) > SOFT_START_TIMEOUT_MS) {
            Fault_Enter(FAULT_PFC_START_TIMEOUT);
        }
        break;

    case PFC_WAIT_DCDC_READY:
        /* Bus voltage is stable; DC-DC controller is performing its soft-start.
         * Wait for DC-DC controller to report RUN via CAN status message.       */
        if (g_dcdc_pim_status.state == DCDC_ONLINE) {
            CAN_EnableStatusBroadcast();  /* begin charger controller broadcasts */
            State_Transition(PFC_RUN);
        } else if ((now - g_state_timer) > DCDC_READY_TIMEOUT_MS) {
            CAN_SendDabCmd(DCDC_CMD_DISABLE);
            Fault_Enter(FAULT_DCDC_READY_TIMEOUT);
        }
        break;

    case PFC_RUN:
        NP_Balance_Update();   /* see [[07-Neutral Point Balancing]] */

        if (Thermal_Derate_Required()) {
            Thermal_Derate_Apply();
            CAN_SendDabCmd(DCDC_CMD_DERATE);  /* tell DC-DC controller to derate */
            State_Transition(PFC_DERATE);
        }
        if (g_can_cmd_pending & CMD_STOP) {
            g_can_cmd_pending &= ~CMD_STOP;
            CAN_SendDabCmd(DCDC_CMD_STOP);
            Shutdown_Begin();
            State_Transition(PFC_SHUTDOWN);
        }
        if (CAN_ChargerWatchdog_Expired(50)) {
            Thermal_Derate_Apply();  /* 50% reduction */
            CAN_SendDabCmd(DCDC_CMD_DERATE);
            State_Transition(PFC_DERATE);
        }
        break;

    case PFC_DERATE:
        Thermal_Derate_Calc();  /* see [[03-Fault State Machine and Recovery]] */
        if (Thermal_Derate_Cleared()) {
            CAN_SendDabCmd(DCDC_CMD_RESTORE);
            State_Transition(PFC_RUN);
        }
        if (CAN_ChargerWatchdog_Expired(200)) {
            CAN_SendDabCmd(DCDC_CMD_STOP);
            Shutdown_Begin();
            State_Transition(PFC_SHUTDOWN);
        }
        if (g_can_cmd_pending & CMD_STOP) {
            CAN_SendDabCmd(DCDC_CMD_STOP);
            Shutdown_Begin();
            State_Transition(PFC_SHUTDOWN);
        }
        break;

    case PFC_FAULT:
        Fault_Recovery_Check();  /* see [[03-Fault State Machine and Recovery]] */
        break;

    case PFC_SHUTDOWN:
        Shutdown_Tick();
        if (Shutdown_Complete()) {
            PWM_DisableAllOutputs();
            Contactor_Open();
            CAN_SendDabCmd(DCDC_CMD_DISABLE);
            State_Transition(PFC_STANDBY);
        } else if ((now - g_state_timer) > SHUTDOWN_TIMEOUT_MS) {
            Fault_Enter(FAULT_SHUTDOWN_TIMEOUT);
        }
        break;

    case PFC_DISABLED:
        Idle();
        break;
    }
}
```

---

## 9. Pseudocode: `DCDC_SM_Run()` (DC-DC controller)

Called from `main()` on the DC-DC controller master core at 1 kHz (Timer1 tick).

```c
void DCDC_SM_Run(void)
{
    uint32_t now = g_tick_ms;

    /* ── Intra-PIM: Read slave core fault/status via MSI mailbox ── */
    MSI_ReadMailbox(&g_slave_status);
    if (g_slave_status.fault != FAULT_NONE) {
        __atomic_exchange_n(&g_fault_pending, g_slave_status.fault, __ATOMIC_SEQ_CST);
    }

    /* ── Inter-PIM: Read PFC PIM commands via CAN-FD Rx buffer ── */
    if (g_pfc_cmd_pending) {
        CAN_ReadPfcCmd(&g_pfc_cmd);  /* PFC→DCDC_CMD (0x100) */
        g_pfc_cmd_pending = 0;
    }

    /* Check for pending fault flag from ISR (highest priority) */
    uint32_t fault = __atomic_exchange_n(&g_fault_pending, 0, __ATOMIC_SEQ_CST);
    if (fault != FAULT_NONE && g_dcdc_state != DCDC_FAULT) {
        CAN_SendPfcFaultReport(fault);  /* notify PFC PIM immediately */
        DCDC_Fault_Enter(fault);
        return;
    }

    /* Send periodic status to PFC PIM (10 ms cycle) */
    if ((now % 10) == 0) {
        CAN_SendDabStatus(g_dcdc_state, g_dcdc_vout, g_dcdc_iout, g_dcdc_temp);
    }

    switch (g_dcdc_state) {

    case DCDC_INIT:
        if (g_init_ok) {
            DCDC_State_Transition(DCDC_STANDBY);
        }
        /* Note: no DISABLED state in DC-DC controller — init failure stays in FAULT */
        break;

    case DCDC_STANDBY:
        /* Idle — waiting for CAN enable from PFC PIM */
        if (g_pfc_cmd.enable) {
            g_pfc_cmd.enable = 0;
            g_state_timer = now;
            DCDC_SoftStart_Begin();  /* sends start to slave core via MSI */
            DCDC_State_Transition(DCDC_SOFT_START);
        }
        break;

    case DCDC_SOFT_START:
        DCDC_SoftStart_Tick();  /* phase-shift ramp, see [[02-Power-On Sequence and Ramp Control]] */
        if (g_dcdc_vout_ok && (now - g_vout_stable_since) > 100) {
            DCDC_State_Transition(DCDC_ONLINE);
            /* Status broadcast (DCDC_ONLINE) will be picked up by PFC PIM */
        } else if ((now - g_state_timer) > SOFT_START_TIMEOUT_MS) {
            CAN_SendPfcFaultReport(FAULT_DCDC_START_TIMEOUT);
            DCDC_Fault_Enter(FAULT_DCDC_START_TIMEOUT);
        }
        if (g_pfc_cmd.stop || g_pfc_cmd.disable) {
            /* PFC PIM aborted — stop soft-start */
            PWM_DisableAllOutputs();
            DCDC_State_Transition(DCDC_STANDBY);
        }
        break;

    case DCDC_ONLINE:
        DCDC_LightLoad_Tick();  /* see [[04-DC-DC Light-Load Mode]] */

        /* Apply derate if PFC PIM commands it */
        if (g_pfc_cmd.derate_pct > 0) {
            DCDC_Derate_Apply(g_pfc_cmd.derate_pct);
            g_pfc_cmd.derate_pct = 0;
        }
        if (g_pfc_cmd.restore) {
            DCDC_Derate_Clear();
            g_pfc_cmd.restore = 0;
        }

        if (g_pfc_cmd.stop) {
            g_pfc_cmd.stop = 0;
            DCDC_Shutdown_Begin();
            DCDC_State_Transition(DCDC_STANDBY);
        }

        /* Autonomous shutdown if PFC PIM CAN is lost */
        if (CAN_PfcWatchdog_Expired(200)) {
            CAN_SendPfcFaultReport(FAULT_PFC_CAN_LOST);
            DCDC_Shutdown_Begin();
            DCDC_State_Transition(DCDC_STANDBY);
        }
        break;

    case DCDC_FAULT:
        /* Wait for PFC PIM to send clear command, or power cycle */
        if (g_pfc_cmd.clear && g_retry_cooldown_elapsed) {
            g_pfc_cmd.clear = 0;
            DCDC_Fault_Clear();
            DCDC_State_Transition(DCDC_STANDBY);
        }
        break;

    case DCDC_STANDBY:
        DCDC_Shutdown_Tick();
        if (DCDC_Shutdown_Complete()) {
            PWM_DisableAllOutputs();
            DCDC_State_Transition(DCDC_STANDBY);
        } else if ((now - g_state_timer) > SHUTDOWN_TIMEOUT_MS) {
            CAN_SendPfcFaultReport(FAULT_SHUTDOWN_TIMEOUT);
            DCDC_Fault_Enter(FAULT_SHUTDOWN_TIMEOUT);
        }
        break;
    }
}
```

---

## 10. `State_Transition()` Helpers

Each PIM has its own state transition helper. Both log to a local ring buffer and broadcast via CAN.

```c
/* PFC PIM */
static inline void State_Transition(PfcState_t new_state)
{
    PfcState_t old = g_pfc_state;
    g_pfc_state = new_state;
    g_state_timer = g_tick_ms;

    StateLog_Append(old, new_state, g_state_timer);
    CAN_SendStateChange(PIM_PFC, new_state);  /* broadcast to charger controller */
}

/* DC-DC controller */
static inline void DCDC_State_Transition(DabState_t new_state)
{
    DabState_t old = g_dcdc_state;
    g_dcdc_state = new_state;
    g_state_timer = g_tick_ms;

    StateLog_Append(old, new_state, g_state_timer);
    /* DC-DC state is included in periodic CAN status to PFC PIM (0x101) */
}
```

---

## References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] — HS-PWM resource map, ISR timing budget (section 3.2), protection implementation (section 7)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/08-Power-On Sequence and Inrush Management]] — HW-side startup sequence
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/02-Power-On Sequence and Ramp Control]] — FW-side ramp profiles (this sub-folder)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/03-Fault State Machine and Recovery]] — Fault classification and recovery logic (this sub-folder)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/DAB/03-DAB Power Transfer Analysis]] — DC-DC power transfer analysis
- [[04-DC-DC Light-Load Mode]] — Light-load efficiency sub-states within ONLINE (this sub-folder)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/07-Neutral Point Balancing]] — NP balance within RUN (this sub-folder)

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft — 10 states, 27 transitions |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrate from STM32G474RE/HRTIM to dsPIC33CH512MP506 dual-core; LLC → DAB topology; HRTIM → HS-PWM PG outputs; add MSI mailbox fault path for slave core; update ISR priorities to dsPIC IPL levels |
| 0.3 | 2026-02-26 | Manas Pradhan | Dual-PIM architecture: split into PFC PIM FSM (11 states) and DAB PIM FSM (6 states); add WAIT_DAB_READY state; inter-PIM CAN-FD messaging; separate PFC_SM_Run() and DAB_SM_Run() pseudocode; add cross-PIM startup sequence diagram; add CAN message table |
| 0.4 | 2026-03-12 | Manas Pradhan | DC-DC topology change: DAB PIM (dsPIC33CH) → DC-DC controller (dsPIC33CK256MP506 single-core). DC-DC FSM simplified to 6 states: INIT→FAULT_CHECK→STANDBY→SOFT_START→ONLINE→FAULT. Duty-cycle ramp replaces phase-shift ramp. |
| **1.0** | **2026-04-22** | **Manas Pradhan** | **Rev 1.0 architecture banner added (DAB multi-MCU migration).** Content below is stale; see parent firmware architecture doc for new supervisor + 3-leg slave + 3-primary-aux FSM model. Full sub-doc refresh deferred to EP-03 firmware-repo migration. |
| **1.1** | **2026-04-22** | **Manas Pradhan** | Rev 1.1 banner updated: DC-DC FSM model is now **supervisor + 3 leg slaves** (primary-aux MCUs retired; V_BUS via intra-module CAN-FD). Sub-doc content remains stale pending EP-03 refresh. |
