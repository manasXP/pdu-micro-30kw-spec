---
tags: [PDU, firmware, state-machine, dsPIC33CH, implementation, dual-PIM]
created: 2026-02-22
---

# 01 – Application State Machine

> [!note] Scope
> This document defines the top-level application state machines for the 30 kW PDU firmware. The dual-PIM architecture uses two independent dsPIC33CH512MP506 Power Integrated Modules — one for the PFC stage and one for the DAB DC-DC stage. Each PIM has its own master/slave core pair and runs its own state machine. Inter-PIM coordination uses CAN-FD messaging. For HS-PWM resource mapping, ADC allocation, and control loop structures, see [[06-Firmware Architecture]]. For HW-side power-on sequencing (NTC, relay, contactor), see [[08-Power-On Sequence and Inrush Management]].

> [!tip] Dual-PIM Architecture
> Each PIM contains a dsPIC33CH512MP506 dual-core DSC with its own master and slave cores. Intra-PIM communication (master ↔ slave within a single PIM) uses the MSI (Master-Slave Interface) mailbox, same as before. Inter-PIM communication (PFC PIM ↔ DAB PIM) uses CAN-FD messages. The PFC PIM is the system coordinator — it sequences the DAB PIM via CAN commands.

---

## 1. State Enumeration

Each PIM runs its own top-level state machine in its master core main loop at 1 kHz. The PFC PIM acts as system coordinator and has the larger state set. The DAB PIM has a reduced state set and waits for CAN commands from the PFC PIM before progressing.

### 1.1 PFC PIM States (11 states)

```c
typedef enum {
    PFC_POWER_ON        = 0,   // HW init, peripheral config
    PFC_STANDBY         = 1,   // Waiting for enable command (CAN from charger controller)
    PFC_PLL_LOCK        = 2,   // SRF-PLL acquiring grid angle
    PFC_SOFT_START      = 3,   // PFC bus voltage ramp (slave core PWM)
    PFC_WAIT_DAB_READY  = 4,   // Bus stable; CAN enable sent to DAB PIM; awaiting DAB RUN
    PFC_RUN             = 5,   // Normal CC/CV charging
    PFC_DERATE          = 6,   // Thermal or input derate active
    PFC_FAULT           = 7,   // Fault condition — outputs disabled
    PFC_SHUTDOWN        = 8,   // Controlled ramp-down
    PFC_DISABLED        = 9,   // Outputs permanently off until power cycle
} PfcState_t;
```

### 1.2 DAB PIM States (6 states)

```c
typedef enum {
    DAB_POWER_ON        = 0,   // HW init, peripheral config
    DAB_STANDBY         = 1,   // Waiting for CAN enable from PFC PIM
    DAB_SOFT_START      = 2,   // DAB output voltage ramp (phase-shift ramp)
    DAB_RUN             = 3,   // Normal power transfer, CC/CV regulation
    DAB_FAULT           = 4,   // Fault condition — outputs disabled
    DAB_SHUTDOWN        = 5,   // Controlled ramp-down
} DabState_t;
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
                                      │  WAIT_DAB_READY    │               │    │
                                      │ (CAN enable→DAB)   │               │    │
                                      └────────────────────┘               │    │
                                               │    │                      │    │
                               DAB reports RUN │    │ timeout / fault      │    │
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

### 2.2 DAB PIM State Machine

```
                    ┌──────────┐    init_ok      ┌──────────┐
     Power ──────>  │ POWER_ON │ ──────────────> │ STANDBY  │ <──────────────┐
                    └──────────┘                 └──────────┘                │
                                                   │                         │
                                                   │ CAN enable from         │
                                                   │ PFC PIM                 │
                                                   v                         │
                                          ┌───────────────┐                  │
                                          │ SOFT_START_DAB│                  │
                                          └───────────────┘                  │
                                               │    │                        │
                                    vout_ok    │    │ fault                   │
                                               v    │                        │
                                         ┌─────────┐                         │
                                         │   RUN   │                         │
                                         └─────────┘                         │
                                           │    │                            │
                              stop_cmd /   │    │ fault                      │
                              CAN disable  │    │                            │
                                           │    v                            │
                                           │  ┌─────────┐                    │
                                           │  │  FAULT  │                    │
                                           │  └─────────┘                    │
                                           │     │                           │
                                           │     │ retry / clear             │
                                           v     v                           │
                                        ┌──────────┐                         │
                                        │ SHUTDOWN │ ────────────────────────┘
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
| 8 | SOFT_START_PFC | V_bus reached target | V_bus > V_target − 10 V, stable for 50 ms | WAIT_DAB_READY | Send CAN PFC→DAB_CMD.enable = 1 to DAB PIM |
| 9 | SOFT_START_PFC | Timeout | t > 5 s | FAULT | Log PFC_START_TIMEOUT |
| 10 | SOFT_START_PFC | Fault (OVP/OCP) | PGxFPCI fault latch or MSI fault mailbox | FAULT | PWM outputs override-disabled, log fault |
| 11 | WAIT_DAB_READY | DAB PIM reports RUN | CAN DAB→PFC_STATUS.state == DAB_RUN | RUN | Enable CAN status broadcast to charger controller |
| 12 | WAIT_DAB_READY | Timeout | t > 8 s | FAULT | Log DAB_READY_TIMEOUT; send CAN disable to DAB PIM |
| 13 | WAIT_DAB_READY | Fault (local or DAB) | PGxFPCI fault latch, MSI fault, or CAN DAB fault report | FAULT | PWM outputs override-disabled; send CAN disable to DAB PIM |
| 14 | RUN | Thermal warning | T_SiC > 100°C OR T_mag > 120°C OR T_amb > 55°C | DERATE | Reduce I_ref per derate curve; send derate cmd to DAB PIM via CAN |
| 15 | RUN | Critical fault | PGxFPCI fault input OR SW OVP/OCP | FAULT | Immediate PWM override-disable; send CAN disable to DAB PIM |
| 16 | RUN | Stop command (CAN from charger controller) | — | SHUTDOWN | Begin controlled ramp-down; send CAN stop to DAB PIM |
| 17 | RUN | Charger CAN timeout (50 ms) | No charger controller cmd for 50 ms | DERATE | Reduce to 50% rated |
| 18 | RUN | Charger CAN timeout (200 ms) | No charger controller cmd for 200 ms | SHUTDOWN | Controlled shutdown; send CAN stop to DAB PIM |
| 19 | RUN | DAB PIM fault report | CAN DAB→PFC_STATUS.fault != NONE | FAULT | Log DAB fault; disable PFC outputs |
| 20 | DERATE | Thermal cleared | All temps below warning − hysteresis | RUN | Restore full I_ref; send CAN restore to DAB PIM |
| 21 | DERATE | Critical fault | PGxFPCI fault OR temp exceeds shutdown | FAULT | Immediate override-disable; send CAN disable to DAB PIM |
| 22 | DERATE | Stop command | — | SHUTDOWN | Begin ramp-down; send CAN stop to DAB PIM |
| 23 | FAULT | Retry OK (major fault) | retry_count < 3, cooldown elapsed | PLL_LOCK | Increment retry, restart sequence |
| 24 | FAULT | Latch (critical fault) | Unrecoverable fault type | DISABLED | Permanent off, log to flash |
| 25 | FAULT | Clear command (diagnostic) | Operator clears via CAN diag | STANDBY | Reset fault flags |
| 26 | SHUTDOWN | Ramp complete | I_out < 0.5 A, contactors open | STANDBY | Disable HS-PWM outputs (OVRCON); send CAN disable to DAB PIM |
| 27 | SHUTDOWN | Fault during ramp | PGxFPCI fault input | FAULT | Immediate override-disable |
| 28 | DISABLED | Power cycle only | — | POWER_ON | Full HW reset |

### 3.2 DAB PIM Transitions

| # | Source State | Event / Trigger | Guard Condition | Target State | Action |
|---|-------------|----------------|-----------------|--------------|--------|
| 1 | POWER_ON | Peripheral init complete | All self-tests pass | STANDBY | Set status LED green-blink; begin CAN heartbeat |
| 2 | STANDBY | CAN enable from PFC PIM | PFC→DAB_CMD.enable == 1 | SOFT_START_DAB | Begin DAB phase-shift ramp (slave core PWM) |
| 3 | STANDBY | CAN disable / stop | — | STANDBY | No-op (already idle) |
| 4 | SOFT_START_DAB | V_out reached target | V_out within ±2% of V_ref for 100 ms | RUN | Send CAN DAB→PFC_STATUS.state = DAB_RUN |
| 5 | SOFT_START_DAB | Timeout | t > 5 s | FAULT | Log DAB_START_TIMEOUT; send CAN fault report to PFC PIM |
| 6 | SOFT_START_DAB | Fault (OVP/OCP) | PGxFPCI fault latch or MSI fault mailbox | FAULT | PWM override-disable; send CAN fault report to PFC PIM |
| 7 | RUN | CAN stop from PFC PIM | PFC→DAB_CMD.stop == 1 | SHUTDOWN | Begin controlled ramp-down |
| 8 | RUN | CAN derate from PFC PIM | PFC→DAB_CMD.derate_pct set | RUN | Reduce phase-shift per derate percentage (stays in RUN) |
| 9 | RUN | Critical fault | PGxFPCI fault input OR SW OVP/OCP | FAULT | Immediate PWM override-disable; send CAN fault report to PFC PIM |
| 10 | RUN | PFC PIM CAN timeout (200 ms) | No PFC→DAB cmd for 200 ms | SHUTDOWN | Autonomous shutdown; send CAN fault report |
| 11 | FAULT | CAN clear from PFC PIM | PFC→DAB_CMD.clear == 1, cooldown elapsed | STANDBY | Reset fault flags |
| 12 | FAULT | Latch (critical) | Unrecoverable fault type | FAULT | Stay latched; only power cycle exits |
| 13 | SHUTDOWN | Ramp complete | I_out < 0.5 A | STANDBY | Disable HS-PWM outputs; send CAN DAB→PFC_STATUS.state = DAB_STANDBY |
| 14 | SHUTDOWN | Fault during ramp | PGxFPCI fault input | FAULT | Immediate override-disable; send CAN fault report |

---

## 4. Inter-PIM CAN-FD Messages

| Message ID | Direction | Period | Payload | Purpose |
|-----------|-----------|--------|---------|---------|
| 0x100 | PFC → DAB | On-event | enable, stop, clear, derate_pct | PFC PIM commands to DAB PIM |
| 0x101 | DAB → PFC | 10 ms | state, fault, V_out, I_out, T_dab | DAB PIM status report to PFC PIM |
| 0x110 | PFC → Charger | 10 ms | state, V_bus, V_out, I_out, fault | Module status to charger controller |
| 0x111 | Charger → PFC | 10 ms | enable, stop, V_ref, I_ref | Charger controller commands |

> [!note] CAN vs. MSI
> CAN-FD is used exclusively for inter-PIM communication (PFC PIM ↔ DAB PIM) and charger controller communication. The MSI mailbox is used exclusively for intra-PIM communication (master core ↔ slave core within each PIM). These are separate, independent channels.

---

## 5. Timeout Table

| PIM | State | Timeout | Action on Timeout |
|-----|-------|---------|-------------------|
| PFC | PLL_LOCK | 2 s | → FAULT (PLL_LOCK_TIMEOUT) |
| PFC | SOFT_START_PFC | 5 s | → FAULT (PFC_START_TIMEOUT) |
| PFC | WAIT_DAB_READY | 8 s | → FAULT (DAB_READY_TIMEOUT) |
| PFC | SHUTDOWN | 3 s | → FAULT (SHUTDOWN_TIMEOUT) — force idle |
| PFC | FAULT (retry cooldown) | 10 s | Allow retry attempt |
| PFC | DERATE (charger CAN watchdog) | 200 ms from last 50 ms warning | → SHUTDOWN |
| DAB | SOFT_START_DAB | 5 s | → FAULT (DAB_START_TIMEOUT) |
| DAB | SHUTDOWN | 3 s | → FAULT (SHUTDOWN_TIMEOUT) |
| DAB | PFC CAN watchdog | 200 ms | → SHUTDOWN (autonomous) |

**Charger CAN watchdog (PFC PIM, slave mode):**

| Threshold | Action |
|-----------|--------|
| 50 ms without charger controller command | → DERATE (50% rated) |
| 200 ms without charger controller command | → SHUTDOWN |

**PFC PIM CAN watchdog (DAB PIM):**

| Threshold | Action |
|-----------|--------|
| 200 ms without PFC PIM command | → SHUTDOWN (autonomous) |

---

## 6. Startup Sequence (Cross-PIM)

The full system startup involves coordinated sequencing between both PIMs:

```
Time  PFC PIM                              CAN-FD                     DAB PIM
─────┬────────────────────────────────────┬──────────────────────────┬──────────────────────
 t0  │ POWER_ON → STANDBY                │                          │ POWER_ON → STANDBY
     │   (waiting for charger enable)     │                          │   (waiting for PFC)
 t1  │ STANDBY → PLL_LOCK                │                          │
     │   (charger sends enable)           │                          │
 t2  │ PLL_LOCK → SOFT_START_PFC         │                          │
     │   (PLL locked, bus voltage ramp)   │                          │
 t3  │ SOFT_START_PFC → WAIT_DAB_READY   │ ─── PFC→DAB enable ───> │
     │   (V_bus stable)                   │                          │ STANDBY → SOFT_START
     │                                    │                          │   (phase-shift ramp)
 t4  │                                    │ <── DAB status: RUN ─── │ SOFT_START → RUN
     │ WAIT_DAB_READY → RUN              │                          │   (V_out stable)
     │   (system operational)             │                          │
─────┴────────────────────────────────────┴──────────────────────────┴──────────────────────
```

---

## 7. ISR Priority vs. Main-Loop Transitions

State transitions are **requested** by ISRs via atomic flags but **executed** in the master core main loop to avoid priority inversion and complex critical sections. This applies identically on both PIMs.

> [!warning] Dual-Core Fault Path (Intra-PIM)
> Within each PIM, slave core faults (PFC OCP/OVP on PFC PIM; DAB secondary OCP on DAB PIM) are written to the MSI mailbox by the slave ISR. The master core reads the MSI mailbox at the top of each state machine iteration. Worst-case latency for a slave-originated fault reaching the state machine is one main-loop period (1 ms).

> [!warning] Inter-PIM Fault Path
> Faults crossing PIM boundaries travel via CAN-FD. The DAB PIM sends fault reports in its 10 ms status message or immediately on critical fault. The PFC PIM checks the CAN Rx buffer each main-loop iteration. Worst-case inter-PIM fault latency is ~11 ms (10 ms CAN cycle + 1 ms main loop). For critical faults, the DAB PIM sends an immediate CAN fault frame, reducing latency to ~2 ms.

### 7.1 PFC PIM ISR / Main-Loop Structure

```
PFC PIM Master Core ISR context (cannot change state directly):
  ├── PWM Fault ISR (PGxFPCI)       → sets g_fault_pending = FAULT_OVP / FAULT_OCP
  ├── CAN-FD Rx ISR                  → sets g_can_cmd_pending (charger), g_dab_status_pending (DAB PIM)
  └── Timer ISR (1 kHz background)   → g_tick_ms++

PFC PIM Slave Core ISR context:
  ├── PFC Current ISR (PG1)          → runs PFC current loop; sets PFC fault in MSI mailbox
  └── PFC status flags               → writes g_pfc_vbus_ok to MSI data register

PFC PIM Master Core Main Loop (1 kHz, executes transitions):
  └── PFC_SM_Run()
      ├── Reads MSI mailbox (slave fault flags, PFC status)
      ├── Reads CAN Rx (DAB PIM status, charger commands)
      ├── Reads master atomic flags
      ├── Evaluates guards
      ├── Executes transition actions
      └── Clears flags
```

### 7.2 DAB PIM ISR / Main-Loop Structure

```
DAB PIM Master Core ISR context (cannot change state directly):
  ├── PWM Fault ISR (PGxFPCI)       → sets g_fault_pending = FAULT_OVP / FAULT_OCP
  ├── DAB Phase-Shift ISR (PG4)     → sets g_dab_vout_ok flag
  ├── CAN-FD Rx ISR                  → sets g_pfc_cmd_pending (commands from PFC PIM)
  └── Timer ISR (1 kHz background)   → g_tick_ms++

DAB PIM Slave Core ISR context:
  ├── DAB Secondary ISR              → runs secondary-side control; sets fault in MSI mailbox
  └── DAB status flags               → writes measurements to MSI data register

DAB PIM Master Core Main Loop (1 kHz, executes transitions):
  └── DAB_SM_Run()
      ├── Reads MSI mailbox (slave fault flags, DAB status)
      ├── Reads CAN Rx (PFC PIM commands)
      ├── Reads master atomic flags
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

    /* ── Inter-PIM: Read DAB PIM status via CAN-FD Rx buffer ── */
    if (g_dab_status_pending) {
        CAN_ReadDabStatus(&g_dab_pim_status);  /* DAB→PFC_STATUS (0x101) */
        g_dab_status_pending = 0;
    }

    /* Check for pending fault flag from ISR (highest priority) */
    uint32_t fault = __atomic_exchange_n(&g_fault_pending, 0, __ATOMIC_SEQ_CST);
    if (fault != FAULT_NONE && g_pfc_state != PFC_FAULT && g_pfc_state != PFC_DISABLED) {
        CAN_SendDabCmd(DAB_CMD_DISABLE);  /* tell DAB PIM to stop */
        Fault_Enter(fault);
        return;
    }

    /* Check for DAB PIM fault report via CAN */
    if (g_dab_pim_status.fault != FAULT_NONE
        && g_pfc_state != PFC_FAULT && g_pfc_state != PFC_DISABLED) {
        Fault_Enter(FAULT_DAB_REMOTE | g_dab_pim_status.fault);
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
            CAN_SendDabCmd(DAB_CMD_ENABLE);  /* PFC→DAB: enable via CAN-FD (0x100) */
            State_Transition(PFC_WAIT_DAB_READY);
        } else if ((now - g_state_timer) > SOFT_START_TIMEOUT_MS) {
            Fault_Enter(FAULT_PFC_START_TIMEOUT);
        }
        break;

    case PFC_WAIT_DAB_READY:
        /* Bus voltage is stable; DAB PIM is performing its soft-start.
         * Wait for DAB PIM to report RUN via CAN status message.       */
        if (g_dab_pim_status.state == DAB_RUN) {
            CAN_EnableStatusBroadcast();  /* begin charger controller broadcasts */
            State_Transition(PFC_RUN);
        } else if ((now - g_state_timer) > DAB_READY_TIMEOUT_MS) {
            CAN_SendDabCmd(DAB_CMD_DISABLE);
            Fault_Enter(FAULT_DAB_READY_TIMEOUT);
        }
        break;

    case PFC_RUN:
        NP_Balance_Update();   /* see [[07-Neutral Point Balancing]] */

        if (Thermal_Derate_Required()) {
            Thermal_Derate_Apply();
            CAN_SendDabCmd(DAB_CMD_DERATE);  /* tell DAB PIM to derate */
            State_Transition(PFC_DERATE);
        }
        if (g_can_cmd_pending & CMD_STOP) {
            g_can_cmd_pending &= ~CMD_STOP;
            CAN_SendDabCmd(DAB_CMD_STOP);
            Shutdown_Begin();
            State_Transition(PFC_SHUTDOWN);
        }
        if (CAN_ChargerWatchdog_Expired(50)) {
            Thermal_Derate_Apply();  /* 50% reduction */
            CAN_SendDabCmd(DAB_CMD_DERATE);
            State_Transition(PFC_DERATE);
        }
        break;

    case PFC_DERATE:
        Thermal_Derate_Calc();  /* see [[03-Fault State Machine and Recovery]] */
        if (Thermal_Derate_Cleared()) {
            CAN_SendDabCmd(DAB_CMD_RESTORE);
            State_Transition(PFC_RUN);
        }
        if (CAN_ChargerWatchdog_Expired(200)) {
            CAN_SendDabCmd(DAB_CMD_STOP);
            Shutdown_Begin();
            State_Transition(PFC_SHUTDOWN);
        }
        if (g_can_cmd_pending & CMD_STOP) {
            CAN_SendDabCmd(DAB_CMD_STOP);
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
            CAN_SendDabCmd(DAB_CMD_DISABLE);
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

## 9. Pseudocode: `DAB_SM_Run()` (DAB PIM)

Called from `main()` on the DAB PIM master core at 1 kHz (Timer1 tick).

```c
void DAB_SM_Run(void)
{
    uint32_t now = g_tick_ms;

    /* ── Intra-PIM: Read slave core fault/status via MSI mailbox ── */
    MSI_ReadMailbox(&g_slave_status);
    if (g_slave_status.fault != FAULT_NONE) {
        __atomic_exchange_n(&g_fault_pending, g_slave_status.fault, __ATOMIC_SEQ_CST);
    }

    /* ── Inter-PIM: Read PFC PIM commands via CAN-FD Rx buffer ── */
    if (g_pfc_cmd_pending) {
        CAN_ReadPfcCmd(&g_pfc_cmd);  /* PFC→DAB_CMD (0x100) */
        g_pfc_cmd_pending = 0;
    }

    /* Check for pending fault flag from ISR (highest priority) */
    uint32_t fault = __atomic_exchange_n(&g_fault_pending, 0, __ATOMIC_SEQ_CST);
    if (fault != FAULT_NONE && g_dab_state != DAB_FAULT) {
        CAN_SendPfcFaultReport(fault);  /* notify PFC PIM immediately */
        DAB_Fault_Enter(fault);
        return;
    }

    /* Send periodic status to PFC PIM (10 ms cycle) */
    if ((now % 10) == 0) {
        CAN_SendDabStatus(g_dab_state, g_dab_vout, g_dab_iout, g_dab_temp);
    }

    switch (g_dab_state) {

    case DAB_POWER_ON:
        if (g_init_ok) {
            DAB_State_Transition(DAB_STANDBY);
        }
        /* Note: no DISABLED state in DAB PIM — init failure stays in FAULT */
        break;

    case DAB_STANDBY:
        /* Idle — waiting for CAN enable from PFC PIM */
        if (g_pfc_cmd.enable) {
            g_pfc_cmd.enable = 0;
            g_state_timer = now;
            DAB_SoftStart_Begin();  /* sends start to slave core via MSI */
            DAB_State_Transition(DAB_SOFT_START);
        }
        break;

    case DAB_SOFT_START:
        DAB_SoftStart_Tick();  /* phase-shift ramp, see [[02-Power-On Sequence and Ramp Control]] */
        if (g_dab_vout_ok && (now - g_vout_stable_since) > 100) {
            DAB_State_Transition(DAB_RUN);
            /* Status broadcast (DAB_RUN) will be picked up by PFC PIM */
        } else if ((now - g_state_timer) > SOFT_START_TIMEOUT_MS) {
            CAN_SendPfcFaultReport(FAULT_DAB_START_TIMEOUT);
            DAB_Fault_Enter(FAULT_DAB_START_TIMEOUT);
        }
        if (g_pfc_cmd.stop || g_pfc_cmd.disable) {
            /* PFC PIM aborted — stop soft-start */
            PWM_DisableAllOutputs();
            DAB_State_Transition(DAB_STANDBY);
        }
        break;

    case DAB_RUN:
        DAB_LightLoad_Tick();  /* see [[04-DAB Light-Load Mode]] */

        /* Apply derate if PFC PIM commands it */
        if (g_pfc_cmd.derate_pct > 0) {
            DAB_Derate_Apply(g_pfc_cmd.derate_pct);
            g_pfc_cmd.derate_pct = 0;
        }
        if (g_pfc_cmd.restore) {
            DAB_Derate_Clear();
            g_pfc_cmd.restore = 0;
        }

        if (g_pfc_cmd.stop) {
            g_pfc_cmd.stop = 0;
            DAB_Shutdown_Begin();
            DAB_State_Transition(DAB_SHUTDOWN);
        }

        /* Autonomous shutdown if PFC PIM CAN is lost */
        if (CAN_PfcWatchdog_Expired(200)) {
            CAN_SendPfcFaultReport(FAULT_PFC_CAN_LOST);
            DAB_Shutdown_Begin();
            DAB_State_Transition(DAB_SHUTDOWN);
        }
        break;

    case DAB_FAULT:
        /* Wait for PFC PIM to send clear command, or power cycle */
        if (g_pfc_cmd.clear && g_retry_cooldown_elapsed) {
            g_pfc_cmd.clear = 0;
            DAB_Fault_Clear();
            DAB_State_Transition(DAB_STANDBY);
        }
        break;

    case DAB_SHUTDOWN:
        DAB_Shutdown_Tick();
        if (DAB_Shutdown_Complete()) {
            PWM_DisableAllOutputs();
            DAB_State_Transition(DAB_STANDBY);
        } else if ((now - g_state_timer) > SHUTDOWN_TIMEOUT_MS) {
            CAN_SendPfcFaultReport(FAULT_SHUTDOWN_TIMEOUT);
            DAB_Fault_Enter(FAULT_SHUTDOWN_TIMEOUT);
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

/* DAB PIM */
static inline void DAB_State_Transition(DabState_t new_state)
{
    DabState_t old = g_dab_state;
    g_dab_state = new_state;
    g_state_timer = g_tick_ms;

    StateLog_Append(old, new_state, g_state_timer);
    /* DAB state is included in periodic CAN status to PFC PIM (0x101) */
}
```

---

## References

- [[06-Firmware Architecture]] — HS-PWM resource map, ISR timing budget (section 3.2), protection implementation (section 7)
- [[08-Power-On Sequence and Inrush Management]] — HW-side startup sequence
- [[02-Power-On Sequence and Ramp Control]] — FW-side ramp profiles (this sub-folder)
- [[03-Fault State Machine and Recovery]] — Fault classification and recovery logic (this sub-folder)
- [[03-DAB Power Transfer Analysis]] — DAB steady-state and transient power transfer analysis
- [[04-DAB Light-Load Mode]] — Light-load efficiency sub-states within RUN (this sub-folder)
- [[07-Neutral Point Balancing]] — NP balance within RUN (this sub-folder)

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft — 10 states, 27 transitions |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrate from STM32G474RE/HRTIM to dsPIC33CH512MP506 dual-core; LLC → DAB topology; HRTIM → HS-PWM PG outputs; add MSI mailbox fault path for slave core; update ISR priorities to dsPIC IPL levels |
| 0.3 | 2026-02-26 | Manas Pradhan | Dual-PIM architecture: split into PFC PIM FSM (11 states) and DAB PIM FSM (6 states); add WAIT_DAB_READY state; inter-PIM CAN-FD messaging (MSI remains intra-PIM only); separate PFC_SM_Run() and DAB_SM_Run() pseudocode; add cross-PIM startup sequence diagram; add CAN message table |
