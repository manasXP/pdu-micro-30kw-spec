---
tags: [PDU, firmware, fault-handling, protection, thermal-derate, dsPIC33AK, dsPIC33CK, DAB, 3-leg-interleave, degraded-mode]
created: 2026-02-22
updated: 2026-04-22
status: stale — superseded by Rev 1.0 firmware architecture
---

# 03 – Fault State Machine and Recovery

> [!warning] Rev 1.0 — Content Stale
> Rev 1.0 DAB migration changes fault handling:
> - **OVP threshold 950 V** (was 680 V at V_OUT) per DS70005603A Table 1-1 overvoltage note.
> - **Per-leg OCP** (I_P from primary CT + I_S from secondary CT, 100:1 CST2020-100L). DESAT now both primary and secondary FB (active-secondary switch now).
> - **Degraded-mode operation** is a first-class state: single-leg fault → supervisor re-phases surviving 2 legs to 0°/180° and caps power at 20 kW. Double-leg fault → 10 kW or shutdown per operator policy.
> - Fault aggregation flows **Leg → Supervisor → PFC → System FSM** (4 nodes on intra-module CAN-FD).
> - Creepage/clearance on secondary side upgraded to 900 V class; hipot test limits updated.
>
> Full refresh deferred to [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-PM/Epics/EP-03 Firmware Bring-Up]]. Authoritative architecture: [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] §8.

> [!note] Scope
> This document covers **firmware fault classification, detection, recovery logic, thermal derating, and fault logging**. For hardware protection thresholds and comparator-to-PWM fault routing, see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] §7. For insulation coordination, hipot, surge immunity, and safety compliance, see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/09-Protection and Safety]]. For thermal budget and junction temperature limits, see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]].

> [!important] PFC PIM + DC-DC Controller Fault Architecture
> Each PDU module contains a PFC PIM (dsPIC33CH512MP506 dual-core) and a DC-DC controller (dsPIC33CK256MP506 single-core). Fault propagation works at two levels:
> - **Intra-PIM (MSI):** Within the PFC PIM, the slave core communicates faults to the master core via MSI mailbox.
> - **Inter-Controller (CAN):** Between PFC PIM and DC-DC controller, fault propagation uses the intra-module CAN bus:
>   - PFC PIM fault → CAN broadcast to DC-DC controller → DC-DC controller disables its outputs
>   - DC-DC controller fault → CAN report to PFC PIM → PFC PIM decides system-level response
>
> The **PFC PIM is the system-level fault authority** — it decides whether a DC-DC fault requires full system shutdown or can be handled locally.

---

## 1. Fault Severity Classification

| Level | Name | Response | Recovery | Example |
|-------|------|----------|----------|---------|
| 0 | **Critical** | Immediate HS-PWM idle (HW latch) | No auto-recovery; power cycle or diagnostic clear | DC bus OVP, output OVP, destructive OCP, ground fault, DESAT |
| 1 | **Major** | HS-PWM idle, enter FAULT state | Auto-retry up to 3 times with 10 s cooldown | PLL lock timeout, soft-start timeout, phase loss, CAN bus-off |
| 2 | **Warning** | Reduce output power (derate) | Auto-clear when condition resolves + hysteresis | Over-temperature, CAN 50 ms timeout, input undervoltage |

---

## 2. Fault Source Registry

| ID | Fault Name | Source PIM | Severity | Detection Latency | PWM Fault Input | Notes |
|----|-----------|------------|----------|-------------------|-----------------|-------|
| 0x01 | PFC_OCP_HW | PFC PIM | Critical | < 200 ns | FLT1 via PGxFPCIL | Cycle-by-cycle in normal, latch if persistent |
| 0x02 | DCDC_OCP_HW | DC-DC controller | Critical | < 200 ns | FLT2 via PGxFPCIL | Primary current exceeds 2× rated peak |
| 0x03 | VBUS_OVP_HW | PFC PIM | Critical | < 1 us | FLT3 via PGxFPCIH | V_bus > 735 V (700 × 1.05) |
| 0x04 | VOUT_OVP_HW | DC-DC controller | Critical | < 1 us | FLT4 via PGxFPCIH | V_out > 680 V |
| 0x05 | GROUND_FAULT | PFC PIM | Critical | 10 ms | — | Residual current > 30 mA |
| 0x06 | PFC_OCP_SW | PFC PIM | Major | 1 PWM period | — | Software current limit exceeded |
| 0x07 | DCDC_OCP_SW | DC-DC controller | Major | 1 sample | — | Output current limit exceeded |
| 0x08 | VBUS_OVP_SW | PFC PIM | Major | 1 ms | — | Below HW threshold but above FW limit |
| 0x09 | VBUS_UVP | PFC PIM | Major | 1 ms | — | Bus collapsed — DC-DC disabled |
| 0x0A | VOUT_UVP | DC-DC controller | Warning | 20 ms | — | Output voltage droop |
| 0x0B | PLL_TIMEOUT | PFC PIM | Major | 2 s | — | Grid absent or distorted |
| 0x0C | PFC_START_TIMEOUT | PFC PIM | Major | 5 s | — | PFC failed to reach V_bus target |
| 0x0D | DCDC_START_TIMEOUT | DC-DC controller | Major | 5 s | — | DC-DC failed to reach V_out target |
| 0x0E | SHUTDOWN_TIMEOUT | PFC PIM | Critical | 3 s | — | Controlled shutdown failed |
| 0x0F | OTP_SIC | PFC PIM or DC-DC controller | Critical | 10 ms | — | SiC junction over-temperature shutdown |
| 0x10 | OTP_MAG | PFC PIM or DC-DC controller | Critical | 10 ms | — | Magnetics over-temperature shutdown |
| 0x11 | OTP_SIC_WARN | PFC PIM or DC-DC controller | Warning | 10 ms | — | Thermal derate begins |
| 0x12 | OTP_MAG_WARN | PFC PIM or DC-DC controller | Warning | 10 ms | — | Thermal derate begins |
| 0x13 | OTP_AMB_WARN | PFC PIM | Warning | 100 ms | — | Ambient thermal derate |
| 0x14 | CAN_TIMEOUT_50 | PFC PIM | Warning | 50 ms | — | Derate to 50% (inter-module CAN) |
| 0x15 | CAN_TIMEOUT_200 | PFC PIM | Major | 200 ms | — | → SHUTDOWN (inter-module CAN) |
| 0x16 | CAN_BUSOFF | PFC PIM or DC-DC controller | Major | Immediate | — | CAN bus-off recovery |
| 0x17 | AUX_12V_UV | PFC PIM | Critical | 100 ms | — | +12V buck output under-voltage — fan/relay supply lost |
| 0x18 | PHASE_LOSS | PFC PIM | Major | 20 ms | — | Grid phase lost |
| 0x19 | DCDC_DESAT | DC-DC controller | Critical | < 1 us | FLT2 via PGxFPCIL | Gate driver desaturation detected on primary full-bridge |
| 0x1A | AUX_3V3_UV | PFC PIM | Critical | 100 ms | — | +3.3V logic rail under-voltage — MCU/ADC integrity lost |
| 0x1B | AUX_3V3_OV | PFC PIM | Critical | 100 ms | — | +3.3V logic rail over-voltage — component damage risk |
| 0x1C | AUX_5V_UV | PFC PIM | Major | 100 ms | — | +5V CAN supply under-voltage — comms degraded |
| 0x1D | AUX_5V_OV | PFC PIM | Major | 100 ms | — | +5V CAN supply over-voltage — transceiver stress |
| 0x1E | AUX_12V_OV | PFC PIM | Major | 100 ms | — | +12V fan supply over-voltage (ADC saturates ~13.5V) |
| 0x1F | AUX_24V_UV | PFC PIM | Critical | 100 ms | — | 24V bus under-voltage — WDR-120-24 output lost |
| 0x20 | AUX_24V_OV | PFC PIM | Major | 100 ms | — | 24V bus over-voltage — PSU regulation fault |
| **0x21** | **INTER_CTRL_CAN_TIMEOUT** | **PFC PIM or DC-DC controller** | **Critical** | **50 ms** | **—** | **CAN timeout between PFC PIM and DC-DC controller within same module. 50 ms → DC-DC shutdown. Distinct from inter-module CAN timeout (0x14/0x15).** |

> [!info] PWM Fault Pin Mapping
> Hardware fault inputs FLT1–FLT4 are mapped to PWM generator fault-combinator inputs via the **PGxFPCIL** (low byte) and **PGxFPCIH** (high byte) registers. Each PG can independently select which FLT pins participate in its fault response. This replaces the HRTIM FLT1–FLT5 mapping used in the previous STM32G474 design.

> [!info] Fault Origin by Controller
> **PFC PIM faults:** 0x01, 0x03, 0x05, 0x06, 0x08, 0x09, 0x0B, 0x0C, 0x18 (PFC power stage + grid-side faults), 0x0F–0x13 (all thermal — PFC PIM monitors all NTCs centrally), 0x17, 0x1A–0x20 (aux voltage monitoring).
> **DC-DC controller faults:** 0x02, 0x04, 0x07, 0x0D, 0x19 (DC-DC power stage + output-side faults).
> **Either controller:** 0x16, 0x21 (CAN bus faults).

---

## 3. Fault State Diagram

```
                                ┌───────────────┐
                                │    NORMAL     │ (RUN, DERATE,SOFT_START states)
                                │               │
                                └───────┬───────┘
                                        │
                            fault detected (any severity)
                                        │
                                        v
                          ┌─────────────────────────────────┐
                          │        FAULT_ACTIVE             │
                          │                                 │
                          │  1. HS-PWM outputs → idle       │
                          │     (OVRCON on both cores)      │
                          │  2. Log fault to ring buffer    │
                          │  3. CAN fault to other PIM      │
                          │  4. Broadcast on inter-module   │
                          │     CAN (PFC PIM only)          │
                          │  5. Classify severity           │
                          └─────┬───────────────┬───────────┘
                                │               │
                     severity=0 │               │ severity=1
                     (Critical) │               │ (Major)
                                │               │
                                v               v
                    ┌───────────────┐  ┌─────────────────────┐
                    │ FAULT_LATCHED │  │    FAULT_RETRY      │
                    │               │  │                     │
                    │ Permanent off │  │ Wait 10 s cooldown  │
                    │ LED red-solid │  │ retry_count < 3?    │
                    │               │  │                     │
                    └───────┬───────┘  └──┬──────────┬───────┘
                            │             │          │
                    diag_clear_cmd  retry_ok    retry_count >= 3
                            │             │          │
                            v             v          v
                    ┌───────────┐  ┌───────────┐  ┌───────────────┐
                    │  STANDBY  │  │ PLL_LOCK  │  │ FAULT_LATCHED │
                    │ (cleared) │  │ (restart) │  │ (exhausted)   │
                    └───────────┘  └───────────┘  └───────────────┘


              severity=2 (Warning):
              ┌───────────────────────────────────────────┐
              │ Does NOT enter FAULT state.               │
              │ Transitions RUN → DERATE with reduced     │
              │ I_ref per thermal derate curve.           │
              │ Auto-clears when condition resolves       │
              │ with hysteresis.                          │
              └───────────────────────────────────────────┘
```

---

## 4. Thermal Derate Curves

Thermal derating reduces output power linearly to prevent shutdown. Three independent derate calculations run in parallel; the most restrictive one wins.

### 4.1 SiC Junction Temperature Derate

```
Power (%)
  100 |────────────┐
      |            │
      |             \
      |              \
      |               \
   0  |────────────────\────
      80   90   100  115  °C
                ↑     ↑
          derate  shutdown
          start   threshold
```

| T_SiC (°C) | Output Power (%) |
|------------|-----------------|
| < 100 | 100% |
| 100 – 115 | Linear: 100% → 0% |
| > 115 | 0% (shutdown, fault 0x0F) |

### 4.2 Magnetics Temperature Derate

```
Power (%)
  100 |────────────────┐
      |                │
      |                 \
      |                  \
   0  |──────────────────\────
      100  110  120   140  °C
                 ↑      ↑
           derate  shutdown
```

| T_mag (°C) | Output Power (%) |
|-----------|-----------------|
| < 120 | 100% |
| 120 – 140 | Linear: 100% → 0% |
| > 140 | 0% (shutdown, fault 0x10) |

### 4.3 Ambient Temperature Derate

```
Power (%)
  100 |──────────┐
      |          │
      |           \
      |            \
   50 |             \──────
      |
   0  |────────────────────
      40   50   55    70  °C
              ↑     ↑
        derate  max derate
        start   (50%)
```

| T_amb (°C) | Output Power (%) |
|-----------|-----------------|
| < 55 | 100% |
| 55 – 70 | Linear: 100% → 50% |
| > 70 | 50% (sustained; no shutdown from ambient alone) |

### 4.4 Derate Hysteresis

To prevent oscillation at the derate boundary, a **5°C hysteresis** is applied:
- Enter derate at T_threshold (e.g., 100°C for SiC)
- Exit derate at T_threshold − 5°C (e.g., 95°C for SiC)

---

## 5. Fault Log Structure

### 5.1 Fault Entry

```c
typedef struct __attribute__((packed)) {
    uint32_t timestamp_ms;   /* System tick at fault time (4 bytes) */
    uint8_t  fault_id;       /* Fault ID from registry (1 byte) */
    uint8_t  severity;       /* 0=Critical, 1=Major, 2=Warning (1 byte) */
    uint8_t  source_ctrl;    /* 0=PFC PIM, 1=DC-DC controller (1 byte) */
    uint16_t v_bus_x10;      /* V_bus × 10 at fault time (2 bytes) */
    uint16_t i_out_x10;      /* I_out × 10 at fault time (2 bytes) */
    uint8_t  t_sic;          /* SiC temperature °C (1 byte) */
    uint8_t  retry_count;    /* Retry attempt number (1 byte) */
} FaultLogEntry_t;           /* Total: 13 bytes (padded to 14) */
```

### 5.2 Ring Buffer in Flash

| Parameter | Value |
|-----------|-------|
| Entry size | 14 bytes (13 + 1 pad) |
| Buffer depth | 256 entries |
| Total flash | 3,584 bytes (~3.5 kB) |
| Flash page | Dedicated NVM page × 2 (double-buffered for wear leveling) |
| Write endurance | ~10,000 cycles per page → 2.56 M fault entries lifetime |
| NVM programming | dsPIC33CH NVM controller — row-erase then word-write sequence |
| Read-out | CAN diagnostic frame (see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/05-CAN Master and Module Stacking]]) |

```c
#define FAULT_LOG_DEPTH       256
#define FAULT_LOG_FLASH_ADDR  0x02A000  /* Reserved NVM region in auxiliary flash */

typedef struct {
    uint8_t  write_idx;                          /* Next write position */
    uint8_t  count;                              /* Total entries (saturates at 256) */
    FaultLogEntry_t entries[FAULT_LOG_DEPTH];    /* Ring buffer */
} FaultLog_t;

static FaultLog_t g_fault_log;  /* RAM shadow; flushed to NVM on write */
```

---

## 6. Pseudocode

### 6.1 `Fault_Enter()` — PFC PIM

Called from `App_SM_Run()` on the PFC PIM when a fault flag is detected. The PFC PIM is the system-level fault authority.

> [!important] PFC PIM + DC-DC Controller Fault Coordination
> Within the PFC PIM, the dual-core MSI fault path works as before (slave core faults communicated to master core via MSI mailbox). Between PFC PIM and DC-DC controller, fault propagation uses CAN:
> - **PFC PIM `Fault_Enter()`:** disables local PFC outputs AND sends CAN fault command to DC-DC controller
> - **DC-DC controller `Fault_Enter()`:** disables local DC-DC outputs AND sends CAN fault report to PFC PIM

```c
/* ===== PFC PIM: Fault_Enter() ===== */
void PFC_Fault_Enter(uint8_t fault_id)
{
    /* 1. Immediate output disable — write OVRCON registers on both cores */
    PWM_DisableAllOutputs();         /* PFC PIM master-side PGs (PG1-PG3) */
    MSI_SendCommand(MSI_CMD_FAULT);  /* Signal PFC PIM slave core to disable its PGs */

    /* 2. Send CAN fault command to DC-DC controller — force DC-DC shutdown */
    CAN_Send_DCDC_FaultCmd(fault_id); /* PFC→DCDC_CMD.fault = fault_id */

    /* 3. Classify severity */
    uint8_t severity = Fault_GetSeverity(fault_id);

    /* 4. Log to ring buffer */
    FaultLogEntry_t entry = {
        .timestamp_ms = TMR_GetSystemTick(),
        .fault_id     = fault_id,
        .severity     = severity,
        .source_ctrl  = CTRL_PFC,
        .v_bus_x10    = (uint16_t)(ADC_Read_VbusFilt() * 10.0f),
        .i_out_x10    = (uint16_t)(ADC_Read_IoutFilt() * 10.0f),
        .t_sic        = (uint8_t)ADC_Read_TSiC(),
        .retry_count  = g_retry_count,
    };
    FaultLog_Write(&entry);

    /* 5. Broadcast fault on inter-module CAN */
    CAN_SendFault(fault_id, severity);

    /* 6. Set state */
    if (severity == 0) {
        /* Critical: latch — no auto-recovery */
        g_fault_latched = true;
        State_Transition(APP_FAULT);
    } else if (severity == 1) {
        /* Major: auto-retry possible */
        g_fault_latched = false;
        g_retry_count++;
        g_fault_cooldown_start = TMR_GetSystemTick();
        State_Transition(APP_FAULT);
    }
    /* severity == 2 (Warning) handled in DERATE, not here */
}
```

### 6.2 `Fault_Enter()` — DC-DC Controller

Called from `App_SM_Run()` on the DC-DC controller when a local DC-DC fault is detected.

```c
/* ===== DC-DC Controller: Fault_Enter() ===== */
void DCDC_Fault_Enter(uint8_t fault_id)
{
    /* 1. Immediate output disable — write OVRCON registers (single-core) */
    PWM_DisableAllOutputs();         /* DC-DC PG1-PG2 (full-bridge) */

    /* 2. Send CAN fault report to PFC PIM — PFC PIM decides system response */
    CAN_Send_PFC_FaultReport(fault_id); /* DCDC→PFC_STATUS.fault = fault_id */

    /* 3. Classify severity */
    uint8_t severity = Fault_GetSeverity(fault_id);

    /* 4. Log to local ring buffer */
    FaultLogEntry_t entry = {
        .timestamp_ms = TMR_GetSystemTick(),
        .fault_id     = fault_id,
        .severity     = severity,
        .source_ctrl  = CTRL_DCDC,
        .v_bus_x10    = (uint16_t)(ADC_Read_VbusFilt() * 10.0f),
        .i_out_x10    = (uint16_t)(ADC_Read_IoutFilt() * 10.0f),
        .t_sic        = (uint8_t)ADC_Read_TSiC(),
        .retry_count  = g_retry_count,
    };
    FaultLog_Write(&entry);

    /* 5. Set local state — DAB PIM enters fault state
     *    PFC PIM will decide whether to also shut down PFC stage */
    if (severity == 0) {
        g_fault_latched = true;
        State_Transition(APP_FAULT);
    } else if (severity == 1) {
        g_fault_latched = false;
        g_retry_count++;
        g_fault_cooldown_start = TMR_GetSystemTick();
        State_Transition(APP_FAULT);
    }
}
```

### 6.3 PFC PIM: Handle DC-DC Fault Report

When the PFC PIM receives a fault report from the DC-DC controller via CAN, it decides the system-level response:

```c
/* ===== PFC PIM: Process DC-DC fault report received via CAN ===== */
void PFC_HandleDCDCFault(uint8_t dcdc_fault_id)
{
    uint8_t severity = Fault_GetSeverity(dcdc_fault_id);

    /* Log the remote fault locally with DC-DC controller source tag */
    FaultLogEntry_t entry = {
        .timestamp_ms = TMR_GetSystemTick(),
        .fault_id     = dcdc_fault_id,
        .severity     = severity,
        .source_ctrl  = CTRL_DCDC,
        .v_bus_x10    = (uint16_t)(ADC_Read_VbusFilt() * 10.0f),
        .i_out_x10    = 0,  /* PFC PIM may not have I_out reading */
        .t_sic        = (uint8_t)ADC_Read_TSiC(),
        .retry_count  = g_retry_count,
    };
    FaultLog_Write(&entry);

    /* Broadcast on inter-module CAN */
    CAN_SendFault(dcdc_fault_id, severity);

    /* System-level decision */
    if (severity == 0) {
        /* Critical DC-DC fault → shut down entire module */
        PFC_Fault_Enter(FAULT_SHUTDOWN_TIMEOUT);  /* trigger PFC shutdown too */
    } else if (severity == 1) {
        /* Major DC-DC fault → initiate orderly shutdown sequence */
        State_Transition(APP_SHUTDOWN);
    }
    /* severity == 2: warning only — PFC continues, DC-DC controller handles locally */
}
```

### 6.4 DC-DC Controller: Handle PFC Fault Command

When the DC-DC controller receives a fault command from the PFC PIM via CAN:

```c
/* ===== DC-DC Controller: Process PFC fault command received via CAN ===== */
void DCDC_HandlePFCFaultCmd(uint8_t pfc_fault_id)
{
    /* PFC PIM has authority — immediately disable all DC-DC outputs */
    PWM_DisableAllOutputs();

    /* Log and enter fault state */
    DCDC_Fault_Enter(pfc_fault_id);
}
```

### 6.5 `Fault_Recovery_Check()`

Called every 1 kHz tick while in `APP_FAULT` state. On the PFC PIM, recovery restarts from PLL_LOCK. On the DC-DC controller, recovery waits for PFC PIM CAN enable.

```c
#define FAULT_RETRY_MAX      3
#define FAULT_COOLDOWN_MS    10000   /* 10 seconds */

void Fault_Recovery_Check(void)
{
    /* Latched fault: wait for diagnostic clear command */
    if (g_fault_latched) {
        if (g_can_cmd_pending & CMD_DIAG_CLEAR) {
            g_can_cmd_pending &= ~CMD_DIAG_CLEAR;
            g_fault_latched = false;
            g_retry_count = 0;
            State_Transition(APP_STANDBY);
        }
        return;
    }

    /* Major fault: auto-retry with cooldown */
    uint32_t elapsed = TMR_GetSystemTick() - g_fault_cooldown_start;
    if (elapsed >= FAULT_COOLDOWN_MS) {
        if (g_retry_count <= FAULT_RETRY_MAX) {
            /* PFC PIM: restart from PLL_LOCK
             * DC-DC controller: restart to WAIT_PFC_ENABLE (waits for CAN enable) */
            #if defined(CTRL_IS_PFC)
                PLL_Start();
                State_Transition(APP_PLL_LOCK);
            #elif defined(CTRL_IS_DCDC)
                State_Transition(APP_WAIT_PFC_ENABLE);
            #endif
        } else {
            /* Exhausted retries: latch */
            g_fault_latched = true;
            State_Transition(APP_DISABLED);
        }
    }
}
```

### 6.6 `Thermal_Derate_Calc()`

Called every 1 kHz tick while in `APP_DERATE` (or `APP_RUN` to check entry condition).

```c
#define DERATE_HYSTERESIS  5.0f   /* °C hysteresis for exit */

typedef struct {
    float power_limit_pct;     /* 0.0 to 1.0 */
    bool  active;
} DerateState_t;

static DerateState_t g_derate;

float Thermal_Derate_Calc(void)
{
    float t_sic = ADC_Read_TSiC();
    float t_mag = ADC_Read_TMag();
    float t_amb = ADC_Read_TAmb();

    /* SiC derate: 100% at 100°C, 0% at 115°C */
    float pwr_sic = 1.0f;
    if (t_sic > 100.0f) {
        pwr_sic = 1.0f - (t_sic - 100.0f) / 15.0f;
        if (pwr_sic < 0.0f) pwr_sic = 0.0f;
    }

    /* Magnetics derate: 100% at 120°C, 0% at 140°C */
    float pwr_mag = 1.0f;
    if (t_mag > 120.0f) {
        pwr_mag = 1.0f - (t_mag - 120.0f) / 20.0f;
        if (pwr_mag < 0.0f) pwr_mag = 0.0f;
    }

    /* Ambient derate: 100% at 55°C, 50% at 70°C */
    float pwr_amb = 1.0f;
    if (t_amb > 55.0f) {
        pwr_amb = 1.0f - 0.5f * (t_amb - 55.0f) / 15.0f;
        if (pwr_amb < 0.5f) pwr_amb = 0.5f;
    }

    /* Most restrictive wins */
    float power_limit = fminf(pwr_sic, fminf(pwr_mag, pwr_amb));

    /* Check for shutdown conditions */
    if (t_sic > 115.0f) Fault_Enter(FAULT_OTP_SIC);
    if (t_mag > 140.0f) Fault_Enter(FAULT_OTP_MAG);

    g_derate.power_limit_pct = power_limit;
    return power_limit;
}

bool Thermal_Derate_Required(void)
{
    float limit = Thermal_Derate_Calc();
    return (limit < 1.0f);
}

bool Thermal_Derate_Cleared(void)
{
    /* All temperatures below threshold minus hysteresis */
    float t_sic = ADC_Read_TSiC();
    float t_mag = ADC_Read_TMag();
    float t_amb = ADC_Read_TAmb();
    return (t_sic < (100.0f - DERATE_HYSTERESIS)) &&
           (t_mag < (120.0f - DERATE_HYSTERESIS)) &&
           (t_amb < (55.0f  - DERATE_HYSTERESIS));
}

void Thermal_Derate_Apply(void)
{
    float limit = g_derate.power_limit_pct;
    /* Scale current references */
    float i_derated = I_RATED_D * limit;
    __atomic_store_float(&g_id_ref, i_derated);

    float iout_derated = I_OUT_RATED * limit;
    __atomic_store_float(&g_iout_ref, iout_derated);
}
```

---

## 7. Fault Severity Lookup

```c
static const uint8_t fault_severity_table[] = {
    [FAULT_NONE]             = 0xFF,  /* invalid */
    [FAULT_PFC_OCP_HW]       = 0,     /* Critical */
    [FAULT_DCDC_OCP_HW]      = 0,
    [FAULT_VBUS_OVP_HW]      = 0,
    [FAULT_VOUT_OVP_HW]      = 0,
    [FAULT_GROUND_FAULT]      = 0,
    [FAULT_PFC_OCP_SW]        = 1,     /* Major */
    [FAULT_DCDC_OCP_SW]       = 1,
    [FAULT_VBUS_OVP_SW]       = 1,
    [FAULT_VBUS_UVP]          = 1,
    [FAULT_VOUT_UVP]          = 2,     /* Warning */
    [FAULT_PLL_TIMEOUT]       = 1,
    [FAULT_PFC_START_TIMEOUT] = 1,
    [FAULT_DCDC_START_TIMEOUT] = 1,
    [FAULT_SHUTDOWN_TIMEOUT]  = 0,
    [FAULT_OTP_SIC]           = 0,
    [FAULT_OTP_MAG]           = 0,
    [FAULT_OTP_SIC_WARN]      = 2,
    [FAULT_OTP_MAG_WARN]      = 2,
    [FAULT_OTP_AMB_WARN]      = 2,
    [FAULT_CAN_TIMEOUT_50]    = 2,
    [FAULT_CAN_TIMEOUT_200]   = 1,
    [FAULT_CAN_BUSOFF]        = 1,
    [FAULT_AUX_12V_UV]        = 0,
    [FAULT_PHASE_LOSS]        = 1,
    [FAULT_DCDC_DESAT]        = 0,     /* Critical — gate driver desaturation (primary) */
    [FAULT_AUX_3V3_UV]        = 0,     /* Critical — MCU supply lost */
    [FAULT_AUX_3V3_OV]        = 0,     /* Critical — MCU supply overvoltage */
    [FAULT_AUX_5V_UV]         = 1,     /* Major — CAN supply UV, recoverable */
    [FAULT_AUX_5V_OV]         = 1,     /* Major — CAN supply OV, recoverable */
    [FAULT_AUX_12V_OV]        = 1,     /* Major — fan supply OV, recoverable */
    [FAULT_AUX_24V_UV]        = 0,     /* Critical — 24V bus lost, all aux power compromised */
    [FAULT_AUX_24V_OV]        = 1,     /* Major — 24V bus OV, PSU regulation fault */
    [FAULT_INTER_CTRL_CAN_TIMEOUT] = 0, /* Critical — intra-module PFC-to-DCDC CAN lost */
};

uint8_t Fault_GetSeverity(uint8_t fault_id)
{
    if (fault_id >= sizeof(fault_severity_table)) return 0;  /* default: Critical */
    return fault_severity_table[fault_id];
}
```

---

## 8. Inter-Controller CAN Timeout Detection

The intra-module CAN link between PFC PIM and DC-DC controller is monitored with a 50 ms heartbeat. If either controller fails to receive a heartbeat from the other within 50 ms, fault 0x21 (`INTER_CTRL_CAN_TIMEOUT`) is raised.

```c
#define INTER_CTRL_HEARTBEAT_PERIOD_MS  10   /* Send heartbeat every 10 ms */
#define INTER_CTRL_CAN_TIMEOUT_MS       50   /* Fault if no heartbeat for 50 ms */

void InterPIM_CAN_Monitor(void)  /* called at 1 kHz from main loop */
{
    static uint32_t last_heartbeat_rx = 0;
    static uint32_t last_heartbeat_tx = 0;
    uint32_t now = TMR_GetSystemTick();

    /* Send heartbeat */
    if ((now - last_heartbeat_tx) >= INTER_CTRL_HEARTBEAT_PERIOD_MS) {
        CAN_Send_PIM_Heartbeat();
        last_heartbeat_tx = now;
    }

    /* Check for received heartbeat (updated in CAN Rx ISR) */
    if (g_inter_pim_heartbeat_received) {
        last_heartbeat_rx = now;
        g_inter_pim_heartbeat_received = false;
    }

    /* Timeout check */
    if ((now - last_heartbeat_rx) > INTER_CTRL_CAN_TIMEOUT_MS) {
        #if defined(CTRL_IS_DCDC)
            /* DC-DC controller: immediate shutdown — cannot operate without PFC PIM */
            DCDC_Fault_Enter(FAULT_INTER_CTRL_CAN_TIMEOUT);
        #elif defined(CTRL_IS_PFC)
            /* PFC PIM: initiate orderly shutdown (DC-DC controller may be dead) */
            PFC_Fault_Enter(FAULT_INTER_CTRL_CAN_TIMEOUT);
        #endif
    }
}
```

---

## 9. CAN Fault Diagnostic Read-Out

The fault log can be read out over CAN using diagnostic frames. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/05-CAN Master and Module Stacking]] §6 for the full diagnostic frame specification.

**Summary:**
- Request: Master sends `DIAG_READ_FAULT_LOG` with start index
- Response: Module sends 4 entries per frame (56 bytes with source_pim field) until buffer exhausted
- Clear: Master sends `DIAG_CLEAR_FAULTS` to reset the fault log write index
- Both controllers maintain independent fault logs; the PFC PIM consolidates DC-DC controller faults via CAN for unified read-out

---

## References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] — Hardware protection (§7.1), firmware protection (§7.2), ISR timing budget (§3.2)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/09-Protection and Safety]] — OVP/OCP/OTP thresholds, insulation coordination, safety compliance
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] — SiC junction temperatures, magnetics temperatures, cooling system design
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/01-Application State Machine]] — FAULT and DERATE state transitions (this sub-folder)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/05-CAN Master and Module Stacking]] — Diagnostic CAN frames, inter-module and intra-module PFC-to-DCDC CAN protocol (this sub-folder)

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft — 18 faults, 3 derate curves |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrate from STM32G474/HRTIM/LLC to dsPIC33CH/HS-PWM/DAB: rename LLC faults to DAB, add DAB_DESAT (0x19), replace HRTIM FLT1-5 with PWM FLT1-4 via PGxFPCIL/H, dual-core fault coordination via MSI, NVM flash log, update cross-references |
| 0.3 | 2026-02-24 | Manas Pradhan | Added per-rail aux voltage fault codes: AUX_3V3_UV (0x1A), AUX_3V3_OV (0x1B), AUX_5V_UV (0x1C), AUX_5V_OV (0x1D), AUX_12V_OV (0x1E); updated severity lookup table |
| 0.4 | 2026-02-24 | Manas Pradhan | Aux PSU eliminated: renamed 0x17 to AUX_12V_UV, added 24V bus fault codes 0x1F/0x20. Gate drive faults now detected by on-board LM393 UV comparators. |
| 0.5 | 2026-02-26 | Manas Pradhan | Dual-PIM architecture: fault propagation via CAN between PIMs. Split Fault_Enter() into PFC PIM and DAB PIM variants. PFC PIM is system-level fault authority. Added fault 0x21 INTER_PIM_CAN_TIMEOUT. |
| 0.6 | 2026-03-12 | Manas Pradhan | Polymorphic migration: single-core DC-DC. OVP V_bus 735 V, V_out 680 V. DESAT primary-only (diode secondary). |
| **1.0** | **2026-04-22** | **Manas Pradhan** | **Rev 1.0 stale banner added.** OVP V_out raised to **950 V** per DS70005603A. Secondary DESAT reinstated (active-secondary FETs). Per-leg OCP via 100:1 CTs. Degraded-mode (2/3 or 1/3 leg) becomes a first-class system state. Full refresh in EP-03. |
