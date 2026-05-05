---
tags: [PDU, firmware, soft-start, PLL, ramp-control, dsPIC33AK, dsPIC33CK, DAB, 3-leg-interleave]
created: 2026-02-22
updated: 2026-04-22
status: stale — superseded by Rev 1.0 firmware architecture
---

# 02 – Power-On Sequence and Ramp Control

> [!warning] Rev 1.0 — Content Stale
> Rev 1.0 DAB migration changes this sequence materially:
> - DC-DC power-on is now **sequential per-leg enable** (Leg A → B → C at 100 ms intervals) orchestrated by the DC-DC supervisor MCU (new in Rev 1.0).
> - V_OUT ramp is capped at **1 V/ms slew** per DS70005603A §2 user-note (prevents inrush when connecting to battery).
> - PFC bus setpoint is **750 V** (bumped from 700 V) to match DS70005603A nominal input.
> - Once all 3 legs report Ready, supervisor commands synchronized θ ramp from 0 → setpoint.
> - Shutdown reverses (θ → 0, then legs disabled, then supervisor idle, then PFC contactor open).
>
> Full refresh deferred to firmware-repo migration in [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-PM/Epics/EP-03 Firmware Bring-Up]]. Use [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] §7 as the authoritative sequence until then.

> [!note] Scope
> This document covers **firmware-side sequencing**: peripheral initialization, PLL lock detection, PFC/DAB soft-start ramp profiles, and shutdown sequencing. For **hardware-side inrush management** (NTC pre-charge, bypass relay, contactor sizing, cold-start analysis), see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/08-Power-On Sequence and Inrush Management]]. For HS-PWM and ADC resource allocation, see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]].

> [!important] PFC PIM + DC-DC Controller Architecture
> Each PDU module contains:
> - **PFC PIM:** dsPIC33CH512MP506 (dual-core) — Vienna PFC stage, orchestrates system startup and shutdown
> - **DC-DC controller:** dsPIC33CK256MP506 (single-core) — single-phase full-bridge DC-DC with diode secondary, operates under PFC PIM command via CAN
>
> Within the PFC PIM, the dual-core architecture (master + slave) communicates via MSI mailbox. Between PFC PIM and DC-DC controller, coordination uses the **intra-module CAN bus**.

---

## 1. Initialization Sequence (POWER_ON State)

Each PIM executes its own POWER_ON initialization independently after power-on. The PFC PIM is the system master and orchestrates the overall startup. The DC-DC controller waits for a CAN enable command before proceeding past its POWER_ON state.

### 1.1 PFC PIM Initialization

After reset, the PFC PIM master core initializes peripherals in a deterministic order, then releases the slave core. Any failure transitions to `APP_DISABLED` (see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/01-Application State Machine]]).

| Step | Core | Peripheral | Action | Duration | Failure Mode |
|------|------|-----------|--------|----------|--------------|
| 1 | Master | System clock | Configure PLL: external crystal → 200 MHz Fcy (CLKDIV, PLLFBD, PLLPOST registers) | < 1 ms | Clock fail → OSCFAIL trap |
| 2 | Master | GPIO | Configure TRIS/LAT registers, PPS pin mapping for PWM/ADC/UART/CAN | < 1 ms | — |
| 3 | Master | HS-PWM clock | Configure ACLKCON/MCLKCON for PWM clock source and divider | < 1 ms | — |
| 4 | Master | ADC (master) | Self-calibration of master-core ADC (shared ADC core + dedicated cores) | 2 ms | Retry ×3, then DISABLED |
| 5 | Master | DMA | Configure channels for ADC scan results | < 1 ms | — |
| 6 | Master | HS-PWM generators | Configure PG1–PG3 (PFC), dead-time, fault inputs, output override | < 1 ms | — |
| 7 | Master | ECAN1 | Init 500 kbps, configure Rx FIFO, read node ID DIP | < 1 ms | — |
| 8 | Master | Timer1 | 1 kHz tick for main loop scheduling | < 1 ms | — |
| 9 | Master | Flash/EEPROM | Read fault log pointer, calibration data | 1 ms | Use defaults if corrupt |
| 10 | Master | Slave core release | Set FCLKON bit, wait for MSI handshake from slave | 5 ms | Timeout 20 ms → DISABLED |
| 11 | Slave | System clock | Slave PLL configuration (200 MHz Fcy, independent PLL) | < 1 ms | Reported via MSI → DISABLED |
| 12 | Slave | ADC (slave) | Self-calibration of slave-core dedicated ADC | 2 ms | Reported via MSI → DISABLED |
| 13 | Slave | DSP engine | Initialize DSP accumulator registers for control math | < 1 ms | — |
| 14 | Master | Self-test | Read V_aux_12V, verify in range (11.4–12.6 V) | 5 ms | DISABLED if out of range |

**Total PFC PIM init time: ~20 ms** (no DLL calibration needed; dominated by ADC cal + slave core startup)

### 1.2 DC-DC Controller Initialization

The DC-DC controller (dsPIC33CK256MP506, single-core) has a simpler initialization — no PLL lock is required (no grid voltages to sync), no slave core to release, and it waits for a CAN enable from the PFC PIM before proceeding.

| Step | Core | Peripheral | Action | Duration | Failure Mode |
|------|------|-----------|--------|----------|--------------|
| 1 | Single | System clock | Configure PLL: external crystal → 200 MHz Fcy | < 1 ms | Clock fail → OSCFAIL trap |
| 2 | Single | GPIO | Configure TRIS/LAT registers, PPS pin mapping for PWM/ADC/CAN | < 1 ms | — |
| 3 | Single | HS-PWM clock | Configure ACLKCON/MCLKCON for PWM clock source and divider | < 1 ms | — |
| 4 | Single | ADC | Self-calibration of ADC | 2 ms | Retry ×3, then DISABLED |
| 5 | Single | DMA | Configure channels for ADC scan results | < 1 ms | — |
| 6 | Single | HS-PWM generators | Configure PG1–PG2 (full-bridge DC-DC), dead-time, fault inputs, output override | < 1 ms | — |
| 7 | Single | ECAN1 | Init 500 kbps, configure Rx FIFO | < 1 ms | — |
| 8 | Single | Timer1 | 1 kHz tick for main loop scheduling | < 1 ms | — |
| 9 | Single | Flash/EEPROM | Read fault log pointer, calibration data | 1 ms | Use defaults if corrupt |
| 10 | Single | Self-test | Verify ADC reference voltage, check fault input pins | 2 ms | DISABLED if out of range |
| 11 | Single | Wait for CAN enable | Wait for `PFC→DCDC_CMD.enable=1` from PFC PIM | Variable | Timeout 10 s → DISABLED |

**Total DC-DC controller init time: ~10 ms** (then waits for CAN enable from PFC PIM)

### 1.3 PFC PIM Master Core Init Code

```c
/* ===== PFC PIM: Master Core Initialization ===== */
bool System_Init_PFC_Master(void)
{
    /* Step 1: Clock configuration (200 MHz Fcy from external crystal) */
    Clock_Init_200MHz();       /* CLKDIV, PLLFBD, PLLPOST, wait for lock */

    /* Step 2: GPIO and PPS */
    GPIO_Init_TRIS_LAT();      /* TRIS/LAT/ANSEL for all ports */
    PPS_Init();                /* Peripheral Pin Select mapping */

    /* Step 3: HS-PWM clock (no DLL calibration required) */
    ACLKCON1bits.FRCSEL = 0;   /* PLL as PWM clock source */
    MCLKCON1bits.MCLKEN = 1;   /* Master clock enable */

    /* Step 4: Master-core ADC calibration */
    if (!ADC_Master_Calibrate()) return false;

    /* Steps 5-9: DMA, PWM generators, CAN, timer, flash */
    DMA_Init();                /* see [[06-ADC Pipeline and DMA Configuration]] */
    HSPWM_PFC_Generators_Init();  /* PG1-PG3 only */
    ECAN1_Init();
    Timer1_Init_1kHz();
    FaultLog_Init();

    /* Step 10: Release slave core */
    _FCLKON = 1;               /* Enable slave core clock */
    MSI1CONbits.SLVEN = 1;     /* Start slave core */
    uint16_t t0 = TMR1;
    while (!MSI1STATbits.S1CMDRD) {  /* Wait for slave ready handshake */
        if ((TMR1 - t0) > 20) return false;  /* 20 ms timeout */
    }

    /* Step 14: Auxiliary rail check */
    return AuxRail_OK();
}

/* ===== PFC PIM: Slave Core Initialization (runs after master releases) ===== */
void System_Init_PFC_Slave(void)
{
    /* Step 11: Slave PLL configuration */
    Slave_Clock_Init_200MHz();

    /* Step 12: Slave-core ADC calibration */
    ADC_Slave_Calibrate();

    /* Step 13: DSP engine init (clear accumulators) */
    CORCON = 0x00E2;           /* Signed fractional mode, saturation on */

    /* Signal ready to master via MSI mailbox */
    MSI1MBX0D = 0xA5A5;       /* Handshake word */
}
```

### 1.4 DC-DC Controller Init Code

```c
/* ===== DC-DC Controller: dsPIC33CK256MP506 (single-core) Initialization ===== */
bool System_Init_DCDC(void)
{
    /* Step 1: Clock configuration (200 MHz Fcy from external crystal) */
    Clock_Init_200MHz();

    /* Step 2: GPIO and PPS */
    GPIO_Init_TRIS_LAT();
    PPS_Init();

    /* Step 3: HS-PWM clock */
    ACLKCON1bits.FRCSEL = 0;
    MCLKCON1bits.MCLKEN = 1;

    /* Step 4: ADC calibration */
    if (!ADC_Calibrate()) return false;

    /* Steps 5-9: DMA, PWM generators, CAN, timer, flash */
    DMA_Init();
    HSPWM_DCDC_Generators_Init();  /* PG1-PG2 (full-bridge) */
    ECAN1_Init();
    Timer1_Init_1kHz();
    FaultLog_Init();

    /* Step 10: Self-test */
    if (!SelfTest_ADCRef_FaultPins()) return false;

    /* Step 11: Wait for CAN enable from PFC PIM (no aux rail check — PFC PIM owns that) */
    return true;  /* Ready, but waits in WAIT_PFC_ENABLE state */
}
```

---

## 2. SRF-PLL Pre-Lock (PLL_LOCK State) — PFC PIM Only

The PLL must lock to the grid angle `theta` before enabling PFC current control. Running the current loop with an incorrect angle produces large transient currents. The SRF-PLL runs entirely on the **PFC PIM slave core** at 140 kHz ISR rate, with lock status communicated to the PFC PIM master via MSI mailbox.

> [!info] DC-DC controller does not run PLL
> The DC-DC controller has no grid voltage sensing and does not need PLL lock. It remains in `WAIT_PFC_ENABLE` state during this phase.

### 2.1 Lock Sequence

1. **Enable slave-core ADC channels** for grid voltages (V_A, V_B, V_C) and bus voltage
2. **Start SRF-PLL** with omega-hat initialized to 0 (not nominal — prevents lock to wrong harmonic)
3. **Ramp omega-hat** from 0 toward expected grid frequency using a rate-limited integrator:
   - Rate limit: 500 rad/s² (reaches 314 rad/s in ~630 ms for 50 Hz grid)
   - This prevents the PLL from locking to a harmonic or aliased frequency
4. **Monitor V_q convergence**: PLL is locked when |V_q| < V_q_threshold for N consecutive samples
5. **Signal lock to master** via MSI mailbox write (master polls mailbox in 1 kHz main loop)

### 2.2 Lock Detection (PFC PIM Slave Core)

```c
#define PLL_VQ_THRESHOLD    5.0f     /* Volts — V_q close to zero */
#define PLL_LOCK_COUNT      20       /* 20 consecutive samples at 140 kHz */
#define PLL_LOCK_TIMEOUT_MS 2000     /* 2 second timeout */

typedef struct {
    float omega_hat;        /* estimated grid angular frequency (rad/s) */
    float theta_hat;        /* estimated grid angle (rad) */
    float vq_filtered;      /* filtered V_q for lock detection */
    uint16_t lock_counter;  /* consecutive samples within threshold */
    bool locked;
} PLL_State_t;

bool PLL_CheckLock(PLL_State_t *pll, float vq_meas)
{
    /* EMA filter on |V_q| for noise rejection */
    pll->vq_filtered = 0.95f * pll->vq_filtered + 0.05f * fabsf(vq_meas);

    if (pll->vq_filtered < PLL_VQ_THRESHOLD) {
        pll->lock_counter++;
        if (pll->lock_counter >= PLL_LOCK_COUNT) {
            pll->locked = true;
            /* Signal lock to master core via MSI mailbox */
            MSI1MBX1D = PLL_LOCKED_FLAG;
            return true;
        }
    } else {
        pll->lock_counter = 0;
    }
    return false;
}
```

### 2.3 Omega-Hat Ramp (PFC PIM Slave Core)

```c
#define OMEGA_RAMP_RATE   500.0f   /* rad/s^2 */
#define OMEGA_50HZ        314.16f  /* 2*pi*50 */
#define OMEGA_60HZ        376.99f  /* 2*pi*60 */

void PLL_OmegaRamp(PLL_State_t *pll, float dt)
{
    /* Before lock, ramp omega_hat toward expected range */
    if (!pll->locked) {
        float omega_target = OMEGA_50HZ;  /* or OMEGA_60HZ per config */
        if (pll->omega_hat < omega_target) {
            pll->omega_hat += OMEGA_RAMP_RATE * dt;
            if (pll->omega_hat > omega_target)
                pll->omega_hat = omega_target;
        }
    }
    /* After lock, PLL PI controller drives omega_hat directly */
}
```

> [!info] Faster convergence
> At 140 kHz sample rate (vs. 48–65 kHz on STM32 HRTIM-triggered ADC), the PLL converges faster due to higher bandwidth. Typical lock time is ~400 ms vs. ~500 ms previously.

---

## 3. PFC Soft-Start (SOFT_START_PFC State) — PFC PIM

The PFC soft-start runs on the **PFC PIM slave core** (control ISR) with status communicated to the PFC PIM master via MSI.

### 3.1 Ramp Profile

The PFC soft-start ramps the d-axis current reference `I_d*` linearly from 0 to rated value over 200 ms while the bus voltage rises to target.

```
I_d* (A)
  |
  |rated ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ /────────
  |                                                /
  |                                             /
  |                                          /
  |                                       /
  |                                    /
  |                                 /
  |──────────────────────────────/
  0                              |              |
  t=0                          +200 ms        +250 ms (V_bus stable)
```

### 3.2 Anti-Windup Pre-Load

Before enabling the current loop, pre-load the voltage PI integrator to prevent a large transient:

```c
/* Pre-load: set integrator output to approximately the duty cycle
 * needed to maintain current bus voltage (from pre-charge) */
float vbus_initial = ADC_Read_VbusFilt();
float d_preload = vbus_initial / V_GRID_PEAK;  /* approximate duty */
Vbus_PI.integrator = d_preload * Vbus_PI.Ki_inv;
```

### 3.3 Bypass Relay Engagement

The NTC bypass relay closes once V_bus > 80% of target, removing the NTC from the inrush path. This is coordinated with the FW ramp:

```
Event timeline:
  t=0:       PFC HS-PWM outputs enabled (PG1/PG2/PG3), I_d* = 0
  t+10ms:    I_d* begins linear ramp (rate = I_rated / 200 ms)
  t+100ms:   V_bus reaches ~80% target → close NTC bypass relay
  t+200ms:   I_d* = I_rated; V_bus approaching target
  t+250ms:   V_bus stable within ±10 V of target for 50 ms → ready for DC-DC
```

### 3.4 PFC Soft-Start Pseudocode (PFC PIM Master Core)

```c
typedef struct {
    float id_ref;          /* current d-axis reference (A) */
    float id_target;       /* final I_d* at full load */
    float ramp_rate;       /* A/ms */
    bool  bypass_closed;   /* NTC bypass relay state */
    bool  complete;
} PFC_SoftStart_t;

void PFC_SoftStart_Begin(void)
{
    g_pfc_ss.id_ref = 0.0f;
    g_pfc_ss.id_target = I_RATED_D;
    g_pfc_ss.ramp_rate = I_RATED_D / 200.0f;  /* A/ms */
    g_pfc_ss.bypass_closed = false;
    g_pfc_ss.complete = false;

    /* Pre-load voltage PI integrator */
    float vbus = ADC_Read_VbusFilt();
    Vbus_PI_Preload(vbus);

    /* Enable HS-PWM PFC outputs (PG1, PG2, PG3) via IOCON register */
    PG1IOCONLbits.OVRENH = 0;  /* Release output override → enable high-side */
    PG1IOCONLbits.OVRENL = 0;  /* Release output override → enable low-side */
    PG2IOCONLbits.OVRENH = 0;
    PG2IOCONLbits.OVRENL = 0;
    PG3IOCONLbits.OVRENH = 0;
    PG3IOCONLbits.OVRENL = 0;
}

void PFC_SoftStart_Tick(void)  /* called at 1 kHz from PFC PIM main loop */
{
    if (g_pfc_ss.complete) return;

    /* Linear ramp of I_d* */
    if (g_pfc_ss.id_ref < g_pfc_ss.id_target) {
        g_pfc_ss.id_ref += g_pfc_ss.ramp_rate;
        if (g_pfc_ss.id_ref > g_pfc_ss.id_target)
            g_pfc_ss.id_ref = g_pfc_ss.id_target;
    }

    /* NTC bypass relay engagement */
    float vbus = ADC_Read_VbusFilt();
    if (!g_pfc_ss.bypass_closed && vbus > 0.80f * VBUS_TARGET) {
        LATBbits.LATB_NTC_BYPASS = 1;  /* Close NTC bypass relay */
        g_pfc_ss.bypass_closed = true;
    }

    /* Update current reference for slave-core ISR via MSI mailbox */
    MSI1MBX2D = float_to_q15(g_pfc_ss.id_ref);

    /* Check V_bus status from slave core MSI mailbox */
    if (MSI1MBX3D == VBUS_STABLE_FLAG) {
        g_pfc_ss.complete = true;
        /* Send CAN enable to DC-DC controller */
        CAN_Send_DCDC_Enable(true);  /* PFC→DCDC_CMD.enable = 1 */
    }
}
```

---

## 4. DC-DC Soft-Start (SOFT_START State) — DC-DC Controller

The DC-DC soft-start runs on the **DC-DC controller (dsPIC33CK256MP506, single-core)** after receiving a CAN enable command (`PFC→DCDC_CMD.enable=1`) from the PFC PIM.

### 4.1 Duty-Cycle Ramp

The single-phase full-bridge DC-DC starts at **zero duty cycle** (D = 0), which transfers zero power. The duty cycle is then ramped linearly toward the operating point. This approach is inherently safe — PWM enable at zero duty cycle produces no power transfer.

```
D (%)
  40  |─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ── D_operating (regulated by CV loop)
      |                         /────
      |                      /
      |                   /
      |                /
      |             /
  0   |────────────/
      0     50   100   150   200  300 ms
           └─PWM enable at D=0%
                └─D ramp begins
                     └─V_out rising
                          └─contactor close (via CAN to PFC PIM)
                               └─CV loop takes over
```

### 4.2 PWM Enable Sequence

| Time | Action | Controller |
|------|--------|------------|
| t+0 ms | Enable HS-PWM PG1–PG2 (full-bridge) at D = 0% | DC-DC controller |
| t+20 ms | Begin linear duty-cycle ramp: 0% → D_target over 300 ms | DC-DC controller |
| t+200 ms | V_out rising, approaching target | DC-DC controller |
| t+250 ms | Send CAN contactor close request to PFC PIM (V_out within ±5%) | DC-DC controller → PFC PIM |
| t+250 ms | PFC PIM closes output contactor (contactor is on PFC board) | PFC PIM |
| t+300 ms | Transfer control to CV/CC outer loop (V_out within ±2%) | DC-DC controller |
| t+300 ms | DC-DC controller reports `DCDC→PFC_STATUS.state=ONLINE` via CAN | DC-DC controller → PFC PIM |

### 4.3 DC-DC Soft-Start Pseudocode (DC-DC Controller)

```c
typedef struct {
    float    duty;               /* current duty cycle (0.0–1.0) */
    float    duty_target;        /* target duty cycle from CV loop initial calc */
    float    ramp_rate;          /* duty/ms */
    uint32_t ramp_start_time;    /* timestamp when ramp begins */
    bool     contactor_requested; /* contactor close sent to PFC PIM */
    bool     complete;
} DCDC_SoftStart_t;

void DCDC_SoftStart_Begin(void)
{
    g_dcdc_ss.duty = 0.0f;                          /* zero power */
    g_dcdc_ss.duty_target = DUTY_INITIAL_TARGET;    /* ~0.3–0.4 depending on V_bus/V_out */
    g_dcdc_ss.ramp_rate = g_dcdc_ss.duty_target / 300.0f;  /* reach target in 300 ms */
    g_dcdc_ss.contactor_requested = false;
    g_dcdc_ss.complete = false;

    /* Enable full-bridge HS-PWM outputs at D = 0% (zero power) */
    PG1IOCONLbits.OVRENH = 0;  PG1IOCONLbits.OVRENL = 0;  /* Full-bridge leg A */
    PG2IOCONLbits.OVRENH = 0;  PG2IOCONLbits.OVRENL = 0;  /* Full-bridge leg B */

    /* Set initial duty cycle = 0 in both PWM generators */
    PG1DC = 0;
    PG2DC = 0;

    g_dcdc_ss.ramp_start_time = TMR1_Count_ms();
}

void DCDC_SoftStart_Tick(void)  /* called at 1 kHz from DC-DC controller main loop */
{
    if (g_dcdc_ss.complete) return;

    uint32_t now = TMR1_Count_ms();
    uint32_t elapsed = now - g_dcdc_ss.ramp_start_time;

    /* Linear duty-cycle ramp */
    if (g_dcdc_ss.duty < g_dcdc_ss.duty_target) {
        g_dcdc_ss.duty += g_dcdc_ss.ramp_rate;
        if (g_dcdc_ss.duty > g_dcdc_ss.duty_target)
            g_dcdc_ss.duty = g_dcdc_ss.duty_target;

        /* Update duty cycle registers for both full-bridge legs */
        uint16_t dc_counts = (uint16_t)(g_dcdc_ss.duty * PG1PER);
        PG1DC = dc_counts;
        PG2DC = dc_counts;
    }

    /* Request contactor close from PFC PIM once V_out within ±5% */
    float vout = ADC_Read_VoutFilt();
    if (!g_dcdc_ss.contactor_requested
        && fabsf(vout - g_vout_target) < 0.05f * g_vout_target) {
        CAN_Send_Contactor_Request(true);  /* DCDC→PFC: close contactor */
        g_dcdc_ss.contactor_requested = true;
    }

    /* Complete: hand off to CV/CC loop once V_out within ±2% */
    if (g_dcdc_ss.contactor_requested
        && fabsf(vout - g_vout_target) < 0.02f * g_vout_target) {
        DCDC_CV_Loop_Enable();
        g_dcdc_ss.complete = true;
        /* Report ONLINE state to PFC PIM */
        CAN_Send_DCDC_Status(DCDC_STATE_ONLINE);  /* DCDC→PFC_STATUS.state = ONLINE */
    }
}
```

### 4.4 PFC PIM Contactor Handler

The output contactor is physically on the PFC board. The DC-DC controller requests contactor operations via CAN, and the PFC PIM executes them:

```c
/* Runs on PFC PIM master core — processes CAN commands from DC-DC controller */
void PFC_CAN_ProcessDCDCRequest(uint8_t cmd)
{
    switch (cmd) {
    case DCDC_CMD_CONTACTOR_CLOSE:
        if (g_pfc_state == APP_WAIT_DCDC_READY) {
            Contactor_Close();
            CAN_Send_Contactor_Ack(true);
        }
        break;

    case DCDC_CMD_CONTACTOR_OPEN:
        Contactor_Open();
        CAN_Send_Contactor_Ack(false);
        break;
    }
}
```

---

## 5. Combined Startup Timing Diagram

```
Time (s)  0      0.02    0.4     0.6     0.65   0.8     0.95    1.0     1.1     3.0   6.0
          |      |       |       |       |      |       |       |       |       |     |
 PFC PIM  ├─INIT─┤       │       │       │      │       │       │       │       │     │
          │20ms  ├──PLL──┤       │       │      │       │       │       │       │     │
          │      │lock   │       │       │      │       │       │       │       │     │
          │      │~400ms │       │       │      │       │       │       │       │     │
          │      │(slave)│       │       │      │       │       │       │       │     │
          │      │       ├──PFC──┤       │      │       │       │       │       │     │
          │      │       │ramp   │       │      │       │       │       │       │     │
          │      │       │200ms  │       │      │       │       │       │       │     │
          │      │       │(slave)│       │      │       │       │       │       │     │
          │      │       │NTC    │       │      │       │       │       │       │     │
          │      │       │bypass │       │      │       │       │       │       │     │
          │      │       │@80%   │       │      │       │       │       │       │     │
          │      │       │       │V_bus  │      │       │       │       │       │     │
          │      │       │       │stable │      │       │       │       │       │     │
          │      │       │       │CAN────┼─────►│       │       │       │       │     │
          │      │       │       │enable │      │       │       │       │       │     │
          │      │       │       │to DCDC│      │       │       │       │       │     │
          │      │       │       │       │      │       │CAN    │WAIT   │       │     │
          │      │       │       │       │      │       │cont.  │DCDC   │       │     │
          │      │       │       │       │      │       │close◄─┤ready  │       │     │
          │      │       │       │       │      │       │       │CAN────┤       │     │
          │      │       │       │       │      │       │       │ONLINE─┤  RUN  │     │
          │      │       │       │       │      │       │       │       │       │     │
 DC-DC    ├─INIT─┤       │       │       │      │       │       │       │       │     │
 controller│10ms ├────── WAIT_PFC_ENABLE ┤      │       │       │       │       │     │
          │      │       │       │       │      │       │       │       │       │     │
          │      │       │       │       ├─DCDC─┤       │       │       │       │     │
          │      │       │       │       │PWM@  │       │       │       │       │     │
          │      │       │       │       │D=0%  │       │       │       │       │     │
          │      │       │       │       │D ramp│       │contactor      │       │     │
          │      │       │       │       │up    │       │req────►       │       │     │
          │      │       │       │       │300ms │       │       │CV loop│       │     │
          │      │       │       │       │      │       │       │active │ONLINE │     │
          │      │       │       │       │      │       │       │report─┼──────►│     │
          │      │       │       │       │      │       │       │       │       │     │
          ├──────┴───────┴───────┴───────┴──────┴───────┴───────┴───────┴───────┤     │
          │                    Total startup budget: ≤ 6 s                      │     │
          └────────────────────────────────────────────────────────────────────┘     │
                                                                         Worst case─┘

          ─────►  = CAN message between controllers
```

**Typical startup: ~1.1 s.** The 6 s budget (per [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] spec) provides generous margin for slow PLL lock on distorted grids. Key improvements over the previous STM32/LLC design:

- No HRTIM DLL calibration → saves ~14 ms
- Faster PLL convergence at 140 kHz → saves ~100 ms
- Duty-cycle ramp starts at D = 0% (zero power) → inherently safe, no staggered phase enable
- Shorter duty-cycle ramp (300 ms vs 500 ms phase-shift ramp) → faster startup
- **PFC PIM ↔ DC-DC controller CAN handshake** adds ~5 ms overhead (negligible)
- **Worst case: ~3 s** (slow PLL lock + conservative ramps)

---

## 6. Shutdown Sequence (SHUTDOWN State)

Shutdown is orchestrated by the **PFC PIM** and is the reverse of startup. The PFC PIM sends a CAN disable to the DC-DC controller first, waits for DC-DC shutdown confirmation, then shuts down the PFC stage.

### 6.1 Shutdown Sequence Table

| Step | PIM | Action | Duration |
|------|-----|--------|----------|
| 1 | PFC PIM | Send CAN disable to DC-DC controller (`PFC→DCDC_CMD.enable=0`) | < 1 ms |
| 2 | DC-DC controller | Ramp duty cycle D to 0% (rate = -D_operating / 300 ms) | 100–300 ms |
| 3 | DC-DC controller | Disable DC-DC HS-PWM outputs (PG1–PG2 via IOCON override) | immediate |
| 4 | DC-DC controller | Send CAN shutdown confirmation to PFC PIM (`DCDC→PFC_STATUS.state=STANDBY`) | < 1 ms |
| 5 | PFC PIM | Receive DC-DC shutdown confirmation | < 1 ms |
| 6 | PFC PIM | Ramp I_d* to 0 (PFC current reference) | 200 ms |
| 7 | PFC PIM | Disable PFC HS-PWM outputs (PG1–PG3 via IOCON override) | immediate |
| 8 | PFC PIM | Open output contactor | 10 ms relay delay |
| 9 | PFC PIM | Open NTC bypass relay (reconnect NTC for next startup) | 10 ms |
| 10 | PFC PIM | Transition to STANDBY | — |

**Total shutdown: ~500 ms nominal, 3 s timeout.**

### 6.2 PFC PIM Shutdown Pseudocode

```c
void PFC_Shutdown_Tick(void)  /* PFC PIM master core, called at 1 kHz */
{
    switch (g_shutdown_step) {
    case 0:  /* Send disable to DC-DC controller */
        CAN_Send_DCDC_Enable(false);  /* PFC→DCDC_CMD.enable = 0 */
        g_shutdown_step = 1;
        g_shutdown_timer = TMR_GetSystemTick();
        break;

    case 1:  /* Wait for DC-DC controller shutdown confirmation */
        if (g_dcdc_status.state == DCDC_STATE_STANDBY) {
            g_shutdown_step = 2;
        } else if ((TMR_GetSystemTick() - g_shutdown_timer) > 2000) {
            /* DC-DC controller did not confirm within 2 s — force continue */
            g_shutdown_step = 2;
        }
        break;

    case 2:  /* Ramp PFC I_d* to zero */
        g_id_ref -= I_RATED_D / 200.0f;  /* same rate as soft-start */
        if (g_id_ref <= 0.1f) {
            g_id_ref = 0.0f;

            /* Disable PFC outputs via IOCON override (PG1-PG3) */
            PG1IOCONLbits.OVRENH = 1;  PG1IOCONLbits.OVRENL = 1;
            PG2IOCONLbits.OVRENH = 1;  PG2IOCONLbits.OVRENL = 1;
            PG3IOCONLbits.OVRENH = 1;  PG3IOCONLbits.OVRENL = 1;
            g_shutdown_step = 3;
        }
        break;

    case 3:  /* Open contactors and relays */
        Contactor_Open();
        LATBbits.LATB_NTC_BYPASS = 0;  /* Reopen NTC bypass relay */
        g_shutdown_step = 4;
        break;

    case 4:  /* Done */
        g_shutdown_complete = true;
        break;
    }
}
```

### 6.3 DC-DC Controller Shutdown Pseudocode

```c
void DCDC_Shutdown_Tick(void)  /* DC-DC controller, called at 1 kHz */
{
    switch (g_shutdown_step) {
    case 0:  /* Ramp duty cycle to zero */
        g_dcdc_duty -= g_dcdc_duty_operating / 300.0f;  /* ramp to 0 over 300 ms */
        if (g_dcdc_duty <= 0.005f) {
            g_dcdc_duty = 0.0f;
            PG1DC = 0;
            PG2DC = 0;

            /* Disable DC-DC outputs via IOCON override (PG1-PG2) */
            PG1IOCONLbits.OVRENH = 1;  PG1IOCONLbits.OVRENL = 1;
            PG2IOCONLbits.OVRENH = 1;  PG2IOCONLbits.OVRENL = 1;
            g_shutdown_step = 1;
        }
        break;

    case 1:  /* Report shutdown complete to PFC PIM */
        CAN_Send_DCDC_Status(DCDC_STATE_STANDBY);
        g_shutdown_complete = true;
        break;
    }
}
```

---

## References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] — HS-PWM clock setup (§1.1), ADC triggering (§2.3), SRF-PLL structure (§4.2), bus voltage loop soft-start (§4.3), DC-DC duty-cycle control (§5), dual-core MSI protocol (§6)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/08-Power-On Sequence and Inrush Management]] — HW inrush circuit, NTC sizing, bypass relay, contactor specifications, cold-start analysis
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/01-Application State Machine]] — State definitions and transition table (this sub-folder)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/03-Fault State Machine and Recovery]] — Timeout fault handling (this sub-folder)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/05-CAN Master and Module Stacking]] — Inter-module CAN protocol and intra-module PFC-to-DCDC CAN messages

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (STM32G474RE / HRTIM / LLC) |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to dsPIC33CH512MP506 / HS-PWM / DAB: dual-core init sequence, slave-core PLL at 140 kHz, DAB phase-shift ramp replaces LLC frequency ramp, simplified simultaneous phase enable, updated all peripheral calls to dsPIC equivalents |
| 0.3 | 2026-02-26 | Manas Pradhan | Dual-PIM architecture: split init into PFC PIM (full sequence + PLL) and DC-DC controller (simpler, no PLL, waits for CAN enable). Startup orchestrated by PFC PIM — sends CAN enable to DC-DC controller after V_bus stable. DC-DC controller requests contactor close via CAN (contactor on PFC board). Shutdown reversed: PFC PIM sends CAN disable first, waits for confirmation. Updated timing diagram to show inter-PIM CAN handshakes. |
| 0.4 | 2026-03-12 | Manas Pradhan | DC-DC topology change: DAB PIM → DC-DC controller dsPIC33CK single-core. Phase-shift → duty-cycle ramp. |
| **1.0** | **2026-04-22** | **Manas Pradhan** | **Rev 1.0 stale banner added.** 3-leg DAB per DS70005603A × 3 introduces supervisor-orchestrated sequential per-leg enable + 1 V/ms V_OUT slew cap + 750 V PFC bus setpoint. Full refresh in EP-03 firmware-repo migration. |
