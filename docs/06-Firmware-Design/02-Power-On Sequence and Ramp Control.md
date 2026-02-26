---
tags: [PDU, firmware, soft-start, PLL, ramp-control, dsPIC33CH, dual-PIM]
created: 2026-02-22
---

# 02 – Power-On Sequence and Ramp Control

> [!note] Scope
> This document covers **firmware-side sequencing**: peripheral initialization, PLL lock detection, PFC/DAB soft-start ramp profiles, and shutdown sequencing. For **hardware-side inrush management** (NTC pre-charge, bypass relay, contactor sizing, cold-start analysis), see [[08-Power-On Sequence and Inrush Management]]. For HS-PWM and ADC resource allocation, see [[06-Firmware Architecture]].

> [!important] Dual-PIM Architecture
> Each PDU module contains **two independent PIMs** (Plug-In Modules), each with its own dsPIC33CH512MP506 dual-core DSC:
> - **PFC PIM:** Vienna PFC stage — orchestrates system startup and shutdown
> - **DAB PIM:** 3-phase interleaved DAB DC-DC stage — operates under PFC PIM command via CAN
>
> Within each PIM, the dual-core architecture (master + slave) communicates via MSI mailbox. Between PIMs, coordination uses the **intra-module CAN bus**.

---

## 1. Initialization Sequence (POWER_ON State)

Each PIM executes its own POWER_ON initialization independently after power-on. The PFC PIM is the system master and orchestrates the overall startup. The DAB PIM waits for a CAN enable command before proceeding past its POWER_ON state.

### 1.1 PFC PIM Initialization

After reset, the PFC PIM master core initializes peripherals in a deterministic order, then releases the slave core. Any failure transitions to `APP_DISABLED` (see [[01-Application State Machine]]).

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

### 1.2 DAB PIM Initialization

The DAB PIM has a simpler initialization — no PLL lock is required (no grid voltages to sync), and it waits for a CAN enable from the PFC PIM before proceeding.

| Step | Core | Peripheral | Action | Duration | Failure Mode |
|------|------|-----------|--------|----------|--------------|
| 1 | Master | System clock | Configure PLL: external crystal → 200 MHz Fcy | < 1 ms | Clock fail → OSCFAIL trap |
| 2 | Master | GPIO | Configure TRIS/LAT registers, PPS pin mapping for PWM/ADC/CAN | < 1 ms | — |
| 3 | Master | HS-PWM clock | Configure ACLKCON/MCLKCON for PWM clock source and divider | < 1 ms | — |
| 4 | Master | ADC (master) | Self-calibration of master-core ADC | 2 ms | Retry ×3, then DISABLED |
| 5 | Master | DMA | Configure channels for ADC scan results | < 1 ms | — |
| 6 | Master | HS-PWM generators | Configure PG4–PG8 (DAB), dead-time, fault inputs, output override | < 1 ms | — |
| 7 | Master | ECAN1 | Init 500 kbps, configure Rx FIFO | < 1 ms | — |
| 8 | Master | Timer1 | 1 kHz tick for main loop scheduling | < 1 ms | — |
| 9 | Master | Flash/EEPROM | Read fault log pointer, calibration data | 1 ms | Use defaults if corrupt |
| 10 | Master | Slave core release | Set FCLKON bit, wait for MSI handshake from slave | 5 ms | Timeout 20 ms → DISABLED |
| 11 | Slave | System clock | Slave PLL configuration (200 MHz Fcy, independent PLL) | < 1 ms | Reported via MSI → DISABLED |
| 12 | Slave | ADC (slave) | Self-calibration of slave-core dedicated ADC | 2 ms | Reported via MSI → DISABLED |
| 13 | Slave | DSP engine | Initialize DSP accumulator registers for control math | < 1 ms | — |
| 14 | Master | Wait for CAN enable | Wait for `PFC→DAB_CMD.enable=1` from PFC PIM | Variable | Timeout 10 s → DISABLED |

**Total DAB PIM init time: ~15 ms** (then waits for CAN enable from PFC PIM)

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

### 1.4 DAB PIM Master Core Init Code

```c
/* ===== DAB PIM: Master Core Initialization ===== */
bool System_Init_DAB_Master(void)
{
    /* Step 1: Clock configuration (200 MHz Fcy from external crystal) */
    Clock_Init_200MHz();

    /* Step 2: GPIO and PPS */
    GPIO_Init_TRIS_LAT();
    PPS_Init();

    /* Step 3: HS-PWM clock */
    ACLKCON1bits.FRCSEL = 0;
    MCLKCON1bits.MCLKEN = 1;

    /* Step 4: Master-core ADC calibration */
    if (!ADC_Master_Calibrate()) return false;

    /* Steps 5-9: DMA, PWM generators, CAN, timer, flash */
    DMA_Init();
    HSPWM_DAB_Generators_Init();  /* PG4-PG8 only */
    ECAN1_Init();
    Timer1_Init_1kHz();
    FaultLog_Init();

    /* Step 10: Release slave core */
    _FCLKON = 1;
    MSI1CONbits.SLVEN = 1;
    uint16_t t0 = TMR1;
    while (!MSI1STATbits.S1CMDRD) {
        if ((TMR1 - t0) > 20) return false;  /* 20 ms timeout */
    }

    /* Step 14: Wait for CAN enable from PFC PIM (no aux rail check — PFC PIM owns that) */
    return true;  /* Ready, but waits in WAIT_PFC_ENABLE state */
}

/* ===== DAB PIM: Slave Core Initialization ===== */
void System_Init_DAB_Slave(void)
{
    Slave_Clock_Init_200MHz();
    ADC_Slave_Calibrate();
    CORCON = 0x00E2;
    MSI1MBX0D = 0xA5A5;       /* Handshake word */
}
```

---

## 2. SRF-PLL Pre-Lock (PLL_LOCK State) — PFC PIM Only

The PLL must lock to the grid angle `theta` before enabling PFC current control. Running the current loop with an incorrect angle produces large transient currents. The SRF-PLL runs entirely on the **PFC PIM slave core** at 140 kHz ISR rate, with lock status communicated to the PFC PIM master via MSI mailbox.

> [!info] DAB PIM does not run PLL
> The DAB PIM has no grid voltage sensing and does not need PLL lock. It remains in `WAIT_PFC_ENABLE` state during this phase.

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
  t+250ms:   V_bus stable within ±10 V of target for 50 ms → ready for DAB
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
        /* Send CAN enable to DAB PIM */
        CAN_Send_DAB_Enable(true);  /* PFC→DAB_CMD.enable = 1 */
    }
}
```

---

## 4. DAB Soft-Start (SOFT_START_DAB State) — DAB PIM

The DAB soft-start runs on the **DAB PIM master core** after receiving a CAN enable command (`PFC→DAB_CMD.enable=1`) from the PFC PIM.

### 4.1 Phase-Shift Ramp

Unlike an LLC converter (which starts at maximum frequency and ramps down), the **Dual Active Bridge (DAB)** starts at **zero phase shift** (phi = 0), which transfers zero power. The phase shift is then ramped linearly toward the operating point. This approach is inherently safe — no staggered phase enable is needed because all three DAB phases can be enabled simultaneously at phi = 0 with no power transfer.

```
φ (rad)
  π/4 |─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ── φ_operating (regulated by CV loop)
      |                            /────
      |                         /
      |                      /
      |                   /
      |                /
      |             /
  0   |────────────/
      0     100   200   300   400  500 ms
           └─all 3 DAB phases enabled at φ=0
                └─φ ramp begins
                     └─V_out rising
                          └─contactor close (via CAN to PFC PIM)
                               └─CV loop takes over
```

### 4.2 All Phases Enabled Simultaneously

Since phi = 0 means zero power transfer, all three DAB phases are enabled at once — no staggered timing is required:

| Time | Action | PIM |
|------|--------|-----|
| t+0 ms | Enable HS-PWM PG4–PG8 (all DAB phases) at phi = 0 | DAB PIM |
| t+50 ms | Begin linear phi ramp: 0 → phi_target over 500 ms | DAB PIM |
| t+300 ms | V_out rising, approaching target | DAB PIM |
| t+400 ms | Send CAN contactor close request to PFC PIM (V_out within ±5%) | DAB PIM → PFC PIM |
| t+400 ms | PFC PIM closes output contactor (contactor is on PFC board) | PFC PIM |
| t+500 ms | Transfer control to CV/CC outer loop (V_out within ±2%) | DAB PIM |
| t+500 ms | DAB PIM reports `DAB→PFC_STATUS.state=RUN` via CAN | DAB PIM → PFC PIM |

### 4.3 DAB Soft-Start Pseudocode (DAB PIM Master Core)

```c
typedef struct {
    float    phi;                /* current phase shift (rad) */
    float    phi_target;         /* target phase shift from CV loop initial calc */
    float    ramp_rate;          /* rad/ms */
    uint32_t ramp_start_time;    /* timestamp when ramp begins */
    bool     contactor_requested; /* contactor close sent to PFC PIM */
    bool     complete;
} DAB_SoftStart_t;

void DAB_SoftStart_Begin(void)
{
    g_dab_ss.phi = 0.0f;                       /* zero power */
    g_dab_ss.phi_target = PHI_INITIAL_TARGET;   /* ~π/8 to π/4 depending on load */
    g_dab_ss.ramp_rate = g_dab_ss.phi_target / 500.0f;  /* reach target in 500 ms */
    g_dab_ss.contactor_requested = false;
    g_dab_ss.complete = false;

    /* Enable all DAB HS-PWM outputs simultaneously at φ = 0 (zero power) */
    PG4IOCONLbits.OVRENH = 0;  PG4IOCONLbits.OVRENL = 0;  /* DAB phase 1 pri */
    PG5IOCONLbits.OVRENH = 0;  PG5IOCONLbits.OVRENL = 0;  /* DAB phase 1 sec */
    PG6IOCONLbits.OVRENH = 0;  PG6IOCONLbits.OVRENL = 0;  /* DAB phase 2 */
    PG7IOCONLbits.OVRENH = 0;  PG7IOCONLbits.OVRENL = 0;  /* DAB phase 3 pri */
    PG8IOCONLbits.OVRENH = 0;  PG8IOCONLbits.OVRENL = 0;  /* DAB phase 3 sec */

    /* Set initial phase shift = 0 in all PWM generators */
    HSPWM_SetPhaseShift_AllDAB(0);

    g_dab_ss.ramp_start_time = TMR1_Count_ms();
}

void DAB_SoftStart_Tick(void)  /* called at 1 kHz from DAB PIM main loop */
{
    if (g_dab_ss.complete) return;

    uint32_t now = TMR1_Count_ms();
    uint32_t elapsed = now - g_dab_ss.ramp_start_time;

    /* Linear phase-shift ramp */
    if (g_dab_ss.phi < g_dab_ss.phi_target) {
        g_dab_ss.phi += g_dab_ss.ramp_rate;
        if (g_dab_ss.phi > g_dab_ss.phi_target)
            g_dab_ss.phi = g_dab_ss.phi_target;

        /* Update all three DAB phase shifts atomically */
        HSPWM_SetPhaseShift_AllDAB(g_dab_ss.phi);
    }

    /* Request contactor close from PFC PIM once V_out within ±5% */
    float vout = ADC_Read_VoutFilt();
    if (!g_dab_ss.contactor_requested
        && fabsf(vout - g_vout_target) < 0.05f * g_vout_target) {
        CAN_Send_Contactor_Request(true);  /* DAB→PFC: close contactor */
        g_dab_ss.contactor_requested = true;
    }

    /* Complete: hand off to CV/CC loop once V_out within ±2% */
    if (g_dab_ss.contactor_requested
        && fabsf(vout - g_vout_target) < 0.02f * g_vout_target) {
        DAB_CV_Loop_Enable();
        g_dab_ss.complete = true;
        /* Report RUN state to PFC PIM */
        CAN_Send_DAB_Status(DAB_STATE_RUN);  /* DAB→PFC_STATUS.state = RUN */
    }
}
```

### 4.4 PFC PIM Contactor Handler

The output contactor is physically on the PFC board. The DAB PIM requests contactor operations via CAN, and the PFC PIM executes them:

```c
/* Runs on PFC PIM master core — processes CAN commands from DAB PIM */
void PFC_CAN_ProcessDABRequest(uint8_t cmd)
{
    switch (cmd) {
    case DAB_CMD_CONTACTOR_CLOSE:
        if (g_pfc_state == APP_WAIT_DAB_READY) {
            Contactor_Close();
            CAN_Send_Contactor_Ack(true);
        }
        break;

    case DAB_CMD_CONTACTOR_OPEN:
        Contactor_Open();
        CAN_Send_Contactor_Ack(false);
        break;
    }
}
```

---

## 5. Combined Startup Timing Diagram

```
Time (s)  0      0.02    0.4     0.6     0.65   0.8     1.0     1.1     1.2     3.0   6.0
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
          │      │       │       │to DAB │      │       │       │       │       │     │
          │      │       │       │       │      │       │CAN    │WAIT   │       │     │
          │      │       │       │       │      │       │cont.  │DAB    │       │     │
          │      │       │       │       │      │       │close◄─┤ready  │       │     │
          │      │       │       │       │      │       │       │CAN────┤       │     │
          │      │       │       │       │      │       │       │RUN◄───┤  RUN  │     │
          │      │       │       │       │      │       │       │       │       │     │
 DAB PIM  ├─INIT─┤       │       │       │      │       │       │       │       │     │
          │15ms  ├────── WAIT_PFC_ENABLE ┤      │       │       │       │       │     │
          │      │       │       │       │      │       │       │       │       │     │
          │      │       │       │       ├──DAB─┤       │       │       │       │     │
          │      │       │       │       │all 3 │       │       │       │       │     │
          │      │       │       │       │at φ=0│       │       │       │       │     │
          │      │       │       │       │φ ramp│       │contactor      │       │     │
          │      │       │       │       │up    │       │req────►       │       │     │
          │      │       │       │       │500ms │       │       │CV loop│       │     │
          │      │       │       │       │      │       │       │active │  RUN  │     │
          │      │       │       │       │      │       │       │report─┼──────►│     │
          │      │       │       │       │      │       │       │       │       │     │
          ├──────┴───────┴───────┴───────┴──────┴───────┴───────┴───────┴───────┤     │
          │                    Total startup budget: ≤ 6 s                      │     │
          └────────────────────────────────────────────────────────────────────┘     │
                                                                         Worst case─┘

          ─────►  = CAN message between PIMs
```

**Typical startup: ~1.2 s.** The 6 s budget (per [[06-Firmware Architecture]] spec) provides generous margin for slow PLL lock on distorted grids. Key improvements over the previous STM32/LLC design:

- No HRTIM DLL calibration → saves ~14 ms
- Faster PLL convergence at 140 kHz → saves ~100 ms
- No staggered DAB phase enable (all start at phi = 0) → simpler sequencing
- DAB phase-shift ramp is inherently safe (phi = 0 = zero power)
- **Dual-PIM CAN handshake** adds ~5 ms overhead (negligible)
- **Worst case: ~3 s** (slow PLL lock + conservative ramps)

---

## 6. Shutdown Sequence (SHUTDOWN State)

Shutdown is orchestrated by the **PFC PIM** and is the reverse of startup. The PFC PIM sends a CAN disable to the DAB PIM first, waits for DAB shutdown confirmation, then shuts down the PFC stage.

### 6.1 Shutdown Sequence Table

| Step | PIM | Action | Duration |
|------|-----|--------|----------|
| 1 | PFC PIM | Send CAN disable to DAB PIM (`PFC→DAB_CMD.enable=0`) | < 1 ms |
| 2 | DAB PIM | Ramp DAB phase shift phi to 0 (rate = -phi_operating / 500 ms) | 200–500 ms |
| 3 | DAB PIM | Disable DAB HS-PWM outputs (PG4–PG8 via IOCON override) | immediate |
| 4 | DAB PIM | Send CAN shutdown confirmation to PFC PIM (`DAB→PFC_STATUS.state=STANDBY`) | < 1 ms |
| 5 | PFC PIM | Receive DAB shutdown confirmation | < 1 ms |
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
    case 0:  /* Send disable to DAB PIM */
        CAN_Send_DAB_Enable(false);  /* PFC→DAB_CMD.enable = 0 */
        g_shutdown_step = 1;
        g_shutdown_timer = TMR_GetSystemTick();
        break;

    case 1:  /* Wait for DAB PIM shutdown confirmation */
        if (g_dab_status.state == DAB_STATE_STANDBY) {
            g_shutdown_step = 2;
        } else if ((TMR_GetSystemTick() - g_shutdown_timer) > 2000) {
            /* DAB PIM did not confirm within 2 s — force continue */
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

### 6.3 DAB PIM Shutdown Pseudocode

```c
void DAB_Shutdown_Tick(void)  /* DAB PIM master core, called at 1 kHz */
{
    switch (g_shutdown_step) {
    case 0:  /* Ramp DAB phase shift to zero */
        g_dab_phi -= g_dab_phi_operating / 500.0f;  /* ramp to 0 over 500 ms */
        if (g_dab_phi <= 0.01f) {
            g_dab_phi = 0.0f;
            HSPWM_SetPhaseShift_AllDAB(0.0f);

            /* Disable DAB outputs via IOCON override (PG4-PG8) */
            PG4IOCONLbits.OVRENH = 1;  PG4IOCONLbits.OVRENL = 1;
            PG5IOCONLbits.OVRENH = 1;  PG5IOCONLbits.OVRENL = 1;
            PG6IOCONLbits.OVRENH = 1;  PG6IOCONLbits.OVRENL = 1;
            PG7IOCONLbits.OVRENH = 1;  PG7IOCONLbits.OVRENL = 1;
            PG8IOCONLbits.OVRENH = 1;  PG8IOCONLbits.OVRENL = 1;
            g_shutdown_step = 1;
        }
        break;

    case 1:  /* Report shutdown complete to PFC PIM */
        CAN_Send_DAB_Status(DAB_STATE_STANDBY);
        g_shutdown_complete = true;
        break;
    }
}
```

---

## References

- [[06-Firmware Architecture]] — HS-PWM clock setup (§1.1), ADC triggering (§2.3), SRF-PLL structure (§4.2), bus voltage loop soft-start (§4.3), DAB phase-shift control (§5.1), dual-core MSI protocol (§6)
- [[08-Power-On Sequence and Inrush Management]] — HW inrush circuit, NTC sizing, bypass relay, contactor specifications, cold-start analysis
- [[01-Application State Machine]] — State definitions and transition table (this sub-folder)
- [[03-Fault State Machine and Recovery]] — Timeout fault handling (this sub-folder)
- [[05-CAN Master and Module Stacking]] — Inter-module CAN protocol and intra-module PIM-to-PIM CAN messages

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (STM32G474RE / HRTIM / LLC) |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to dsPIC33CH512MP506 / HS-PWM / DAB: dual-core init sequence, slave-core PLL at 140 kHz, DAB phase-shift ramp replaces LLC frequency ramp, simplified simultaneous phase enable, updated all peripheral calls to dsPIC equivalents |
| 0.3 | 2026-02-26 | Manas Pradhan | Dual-PIM architecture: split init into PFC PIM (full sequence + PLL) and DAB PIM (simpler, no PLL, waits for CAN enable). Startup orchestrated by PFC PIM — sends CAN enable to DAB PIM after V_bus stable. DAB PIM requests contactor close via CAN (contactor on PFC board). Shutdown reversed: PFC PIM sends CAN disable first, waits for DAB confirmation. Updated timing diagram to show inter-PIM CAN handshakes. |
