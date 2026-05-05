---
tags: [PDU, firmware, DC-DC, DAB, light-load, phase-shedding, adaptive-fsw, dsPIC33CK]
created: 2026-02-23
updated: 2026-04-22
status: stale — superseded by Rev 1.0 firmware architecture
---

# 04 – DC-DC Light-Load Mode

> [!warning] Rev 1.0 — Content Stale
> Rev 1.0 DAB completely changes the light-load strategy from Rev 0.8/0.9 duty-cycle minimum-pulse + burst:
> - **Phase-shedding** replaces burst mode. Below 66% load → 2 legs active (0°/180°). Below 33% load → 1 leg active. Hysteresis prevents chattering.
> - **Adaptive F_sw** within each active leg: 100 kHz at full load → up to 230 kHz at light load to preserve ZVS (per DS70005603A).
> - Standby behavior: all legs disabled; supervisor aux sleeps; target < 8 W module standby.
> - No DPS/TPS extension required in shipping scope (hardware-ready for later).
>
> Full refresh in EP-03. Authoritative: [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/DAB/03-DAB Power Transfer Analysis]] §7.

> [!note] Scope
> This document covers the **light-load burst-mode algorithm** for the single-phase full-bridge DC-DC converter with diode rectifier secondary. For DC-DC duty-cycle control and PWM configuration, see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] §5. For the overall application state machine (light-load mode runs as a sub-state within `APP_RUN`), see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/01-Application State Machine]].

---

## 1. Problem Statement

Below ~10% load (< 3 kW), the duty cycle `D` becomes very small. This creates several interrelated problems:

- **Increased switching losses at low duty cycle:** At very small `D`, the switching losses become comparable to the delivered power since each switching event has a fixed loss component regardless of duty cycle.
- **Discontinuous conduction mode (DCM):** At light load, the primary current may reach zero before the next switching event, entering DCM. The control dynamics change significantly in DCM, and the diode rectifier secondary introduces additional commutation losses.
- **Efficiency collapse:** Without mitigation, efficiency drops from >96% at rated load to <80% at 1 kW (3% load).
- **Fixed switching frequency:** The DC-DC operates at a **fixed switching frequency** (140 kHz) with duty-cycle modulation as the only control variable. Frequency reduction is not available in the current control scheme.

Two strategies address this:

1. **Minimum duty-cycle clamp with burst mode** (implemented in firmware v1.0, this document)
2. **Frequency reduction at light load** — reduce switching frequency to lower switching losses (reserved for firmware v2.0, see §7)

---

## 2. Light-Load Sub-States

Light-load mode is a sub-state machine within `APP_RUN`. It does not change the top-level application state.

```
                      ┌─────────────────────────────────────────────┐
                      │                  APP_RUN                    │
                      │                                             │
                      │   ┌───────────────────┐                     │
                      │   │ LIGHTLOAD_INACTIVE │  (normal PWM)      │
                      │   └────────┬──────────┘                     │
                      │            │ D < D_min for > 50 ms          │
                      │            v                                │
                      │   ┌───────────────────┐                     │
                      │   │ LIGHTLOAD_ACTIVE   │  (burst mode)      │
                      │   │                   │                     │
                      │   │  Skip N of M cycles│                    │
                      │   │  D = D_min during  │                    │
                      │   │  active cycles     │                    │
                      │   └────────┬──────────┘                     │
                      │            │ load increases                 │
                      │            │ (D demand > D_min + hysteresis)│
                      │            v                                │
                      │   ┌───────────────────┐                     │
                      │   │ LIGHTLOAD_INACTIVE │                     │
                      │   └───────────────────┘                     │
                      └─────────────────────────────────────────────┘
```

### 2.1 Entry/Exit Conditions

| Parameter | Value |
|-----------|-------|
| Light-load entry | `duty_demand` < `D_min` (~5%) sustained > 50 ms |
| Light-load exit | `duty_demand` > `D_min` + 2% (hysteresis) |
| `D_min` | ~5% (minimum duty cycle for efficient operation) |
| V_out monitoring | Continuous at 140 kHz via DC-DC current control ISR |

### 2.2 State Transitions

| Source | Condition | Target | Action |
|--------|-----------|--------|--------|
| LIGHTLOAD_INACTIVE | `duty_demand` < `D_min` for > 50 ms | LIGHTLOAD_ACTIVE | Enable burst mode, set `D = D_min` |
| LIGHTLOAD_ACTIVE | `duty_demand` > `D_min` + 2% | LIGHTLOAD_INACTIVE | Disable burst mode, return to normal PWM |
| LIGHTLOAD_ACTIVE | V_out < V_target - 5 V | LIGHTLOAD_INACTIVE | Immediate exit for load transient |
| LIGHTLOAD_ACTIVE | dI/dt > 2 A/ms | LIGHTLOAD_INACTIVE | Fast exit on load step detection |

### 2.3 Hysteresis Rationale

The 2% duty-cycle hysteresis band between entry and exit prevents oscillation at the boundary. At 400 V output with V_bus = 700 V and the full-bridge transformer ratio, the 2% hysteresis corresponds to approximately 500 W of load change — enough to avoid chatter but small enough for responsive transitions.

---

## 3. Burst Mode Implementation

### 3.1 Concept

During **active** cycles, the DC-DC operates normally at `D = D_min`, which is the minimum duty cycle for efficient operation with acceptable switching losses. This ensures each active switching cycle delivers meaningful power.

During **skip** cycles, both full-bridge PWM outputs (PG1, PG2) are held in their idle state (all MOSFETs off). The transformer is completely de-energized, eliminating all switching losses for those cycles.

The skip ratio determines average power delivery:

```
P_avg = P_at_Dmin × (M - N) / M

Where:
  M = total cycle count in pattern (e.g., 8)
  N = skipped cycles (0 to M-1)
  P_at_Dmin = power delivered at minimum duty cycle

Example at 400 V output:
  P_at_Dmin ≈ 4.5 kW (depends on V_bus, D_min, transformer ratio)
  With N = 5, M = 8: P_avg = 4.5 × 3/8 = 1.69 kW
  With N = 7, M = 8: P_avg = 4.5 × 1/8 = 0.56 kW
```

### 3.2 Skip Pattern

- **Pattern length:** `M = 8` switching cycles (~57 us at 140 kHz switching frequency)
- **Skip count:** `N` varies from 0 (all active, no skipping) to 7 (1 of 8 active = 12.5% of `P_at_D_min`)
- **Regulation:** The outer voltage loop adjusts `N` based on V_out error:
  - V_out rising above target: increment `N` (skip more cycles)
  - V_out falling below target: decrement `N` (skip fewer cycles)
- **Pattern distribution:** Skip cycles are spread evenly within the pattern to minimize output voltage ripple. For `N = 4`, the pattern is `ASASASAS` (A = active, S = skip) rather than `AAAASSSS`.

### 3.3 Distributed Skip Pattern Table

| N (skip) | Pattern (A=active, S=skip) | Active Fraction | Approx. Power (at 4.5 kW D_min) |
|----------|----------------------------|----------------|------------------------------------|
| 0 | AAAAAAAA | 100% | 4.50 kW |
| 1 | AAASAAAA | 87.5% | 3.94 kW |
| 2 | AASAASAA | 75.0% | 3.38 kW |
| 3 | ASAASAAS | 62.5% | 2.81 kW |
| 4 | ASASASAS | 50.0% | 2.25 kW |
| 5 | SASSASAS | 37.5% | 1.69 kW |
| 6 | SSASSASS | 25.0% | 1.13 kW |
| 7 | SSSSSSSA | 12.5% | 0.56 kW |

> [!tip] Pattern generation
> The distributed patterns are stored in a lookup table as 8-bit bitmasks. Bit `1` = active, bit `0` = skip. The ISR indexes into the current bit position each cycle.

### 3.4 dsPIC33CK Implementation

Unlike the STM32G474 HRTIM which has a dedicated Burst Mode Controller (BMC) that can autonomously gate timer outputs, the dsPIC33CK requires **software-managed output control** using the PWM Generator Override Control (`OVRCON`) registers or the `PGxCON.ON` bit.

```c
/* Skip pattern lookup table — distributed patterns for minimum ripple */
static const uint8_t skip_pattern[8] = {
    0xFF, /* N=0: 11111111 — all active              */
    0xFE, /* N=1: 11101111 — 7 active                */
    0xDB, /* N=2: 11011011 — 6 active                */
    0xB5, /* N=3: 10110101 — 5 active                */
    0xAA, /* N=4: 10101010 — 4 active (alternating)  */
    0x52, /* N=5: 01010010 — 3 active                */
    0x24, /* N=6: 00100100 — 2 active                */
    0x02, /* N=7: 00000010 — 1 active                */
};

/* In DC-DC Current Control ISR (140 kHz, single-core dsPIC33CK) */
void DCDC_CurrentControl_ISR(void)
{
    float vout = ADC_Read_Vout_HS();  /* High-speed V_out sample */

    if (g_lightload.state == LIGHTLOAD_ACTIVE) {
        /* Advance cycle counter within pattern */
        g_lightload.cycle_count++;
        if (g_lightload.cycle_count >= g_lightload.pattern_len) {
            g_lightload.cycle_count = 0;
        }

        /* Look up whether this cycle is active or skip */
        uint8_t pattern = skip_pattern[g_lightload.skip_count];
        bool active = (pattern >> g_lightload.cycle_count) & 0x01;

        if (!active) {
            /* Skip cycle: force all DC-DC outputs to idle via OVRCON */
            PG1IOCONLbits.OVRENH = 1;  /* Override high-side output */
            PG1IOCONLbits.OVRENL = 1;  /* Override low-side output  */
            PG2IOCONLbits.OVRENH = 1;
            PG2IOCONLbits.OVRENL = 1;
            /* Override data = 0 → all outputs low (MOSFETs off) */
        } else {
            /* Active cycle: release overrides, normal operation at D_min */
            PG1IOCONLbits.OVRENH = 0;
            PG1IOCONLbits.OVRENL = 0;
            PG2IOCONLbits.OVRENH = 0;
            PG2IOCONLbits.OVRENL = 0;
            DCDC_SetDutyCycle(g_lightload.duty_min);
        }

        /* Load step detection runs every cycle (even during skip) */
        DCDC_LightLoad_LoadDetect(vout, g_lightload.vout_prev);
        g_lightload.vout_prev = vout;
    }
}
```

> [!warning] Timing constraint
> The OVRCON register updates must complete before the next PWM edge. At 140 kHz switching frequency, the ISR has a ~7.1 us window. The override logic above takes approximately 0.3 us on the dsPIC33CK at 200 MHz — well within budget.

---

## 4. PI Integrator Management During Skip Cycles

During skip cycles, the DC-DC voltage/current PI integrators must be frozen. If the integrator continues to accumulate error during skip cycles (when no control action is applied), it will wind up and cause a voltage overshoot when the next active cycle fires.

```c
/* In DC-DC voltage control loop (called from DCDC_CurrentControl_ISR) */
void DCDC_VoltageControl(float vout)
{
    float error = g_vout_ref - vout;

    if (g_lightload.state == LIGHTLOAD_ACTIVE && g_lightload.current_cycle_skip) {
        /* Skip cycle: freeze integrator to prevent windup.
         * Proportional path remains active for monitoring only —
         * it does not drive the duty-cycle register during skip. */

        /* Optional slow decay to prevent stale integrator state
         * after long idle periods. Tau ≈ 7 ms at 140 kHz. */
        g_dcdc_pi.integrator *= 0.999f;

        return;  /* Do not update duty-cycle register */
    }

    /* Normal PI update — active cycle or LIGHTLOAD_INACTIVE */
    g_dcdc_pi.integrator += g_dcdc_pi.Ki * error * DT_140KHZ;
    g_dcdc_pi.integrator = CLAMP(g_dcdc_pi.integrator, PI_INTEG_MIN, PI_INTEG_MAX);

    float duty_demand = g_dcdc_pi.Kp * error + g_dcdc_pi.integrator;
    duty_demand = CLAMP(duty_demand, DUTY_MIN, DUTY_MAX);

    DCDC_SetDutyCycle(duty_demand);
}
```

### 4.1 Integrator Re-initialization on Light-Load Exit

When transitioning from `LIGHTLOAD_ACTIVE` back to `LIGHTLOAD_INACTIVE`, the integrator is not reset — it retains its last frozen value. This provides a smooth handoff back to normal PWM control without a step change in duty cycle.

---

## 5. Load Step Detection

During light-load mode (including skip cycles), the output capacitor discharges into the load. V_out is monitored at the full 140 kHz ISR rate for fast load transient detection.

| Detection Method | Threshold | Response Time |
|-----------------|-----------|---------------|
| V_out absolute drop | V_out < V_target - 5 V | 1 sample (~7.1 us at 140 kHz) |
| dI/dt estimation | dV_out/dt x C_out > 2 A/ms | 2 samples (~14 us, via V_out differentiation) |
| V_out large drop | V_out < V_target - 10 V | 1 sample, immediate exit + fault flag |

```c
void DCDC_LightLoad_LoadDetect(float vout, float vout_prev)
{
    /* Method 1: Absolute voltage drop */
    if (vout < g_vout_target - 5.0f) {
        DCDC_LightLoad_ExitImmediate();
        return;
    }

    /* Method 2: dI/dt estimation from capacitor voltage change
     * i_load ≈ C_out × dV/dt
     * At 140 kHz sample rate, dt ≈ 7.1 us */
    float dvdt = (vout - vout_prev) * DCDC_SAMPLE_RATE_HZ;  /* V/s */
    float di_est = fabsf(dvdt) * C_OUT_F;                     /* A/s */
    if (di_est > 2000.0f) {  /* 2 A/ms = 2000 A/s */
        DCDC_LightLoad_ExitImmediate();
        return;
    }

    /* Method 3: Large drop → possible short or rapid load step */
    if (vout < g_vout_target - 10.0f) {
        DCDC_LightLoad_ExitImmediate();
        Protection_SetFlag(PROT_LOAD_TRANSIENT);
    }
}

void DCDC_LightLoad_ExitImmediate(void)
{
    /* Release all PWM overrides immediately */
    PG1IOCONLbits.OVRENH = 0;  PG1IOCONLbits.OVRENL = 0;
    PG2IOCONLbits.OVRENH = 0;  PG2IOCONLbits.OVRENL = 0;

    /* Return to normal PWM mode */
    g_lightload.state = LIGHTLOAD_INACTIVE;
    g_lightload.cycle_count = 0;

    /* Unfreeze PI integrator */
    /* (integrator retains its last value for smooth handoff) */
}
```

---

## 6. Efficiency vs. Ripple Trade-Off

| Load (kW) | Without Light-Load | With Burst Mode | V_out Ripple (pk-pk) |
|-----------|-------------------|-----------------|---------------------|
| 0.5 (1.7%) | ~70% | ~85% | ~8 V (2.0% at 400 V) |
| 1.0 (3%) | ~78% | ~89% | ~6 V (1.5% at 400 V) |
| 2.0 (7%) | ~84% | ~92% | ~4 V (1.0%) |
| 3.0 (10%) | ~89% | ~93% | ~2 V (0.5%) |

> [!tip] Ripple management
> At 1 kW with burst mode, the 6 V peak-to-peak ripple translates to approximately 1.7 V RMS at 400 V (0.43%), within the 0.5% RMS specification. If ripple is excessive at very light loads, the pattern length `M` can be increased from 8 to 16, providing finer skip granularity at the cost of a larger lookup table.

### 6.1 Ripple Estimation

The output voltage ripple during burst mode depends on the output capacitance, load current, and skip duration:

```
Delta_V ≈ (I_load × N × T_sw) / C_out

Where:
  I_load = load current (A)
  N = consecutive skip cycles (worst case)
  T_sw = switching period ≈ 7.1 us at 140 kHz
  C_out = output capacitance (F)

Example: I_load = 2.5 A (1 kW at 400 V), N = 4, T_sw = 7.1 us, C_out = 1 mF
  Delta_V = 2.5 × 4 × 7.1e-6 / 1e-3 = 0.071 V (per skip burst)
```

> [!note]
> The distributed skip pattern (§3.3) limits the maximum consecutive skip count to approximately `N/2`, which halves the worst-case ripple compared to a contiguous skip pattern.

---

## 7. Future Enhancement: Variable Switching Frequency

At light load, reducing the switching frequency lowers per-cycle switching losses while maintaining the same duty cycle and power transfer per cycle.

### 7.1 Benefits of Frequency Reduction

- **Lower switching losses:** Each switching event has a fixed loss component; fewer events per second directly reduces total switching loss
- **Continuous regulation:** Unlike burst mode, frequency reduction provides smooth, continuous power regulation down to very light loads
- **Lower EMI:** Reduced switching frequency may simplify EMI filter requirements at light load

### 7.2 Implementation Complexity

Variable frequency requires dynamic modification of the PG1/PG2 period registers (`PGxPER`) during operation, which changes the ADC trigger timing and requires re-synchronization of the current control loop sample rate. The output filter design must also accommodate the variable frequency range.

This enhancement is reserved for firmware v2.0 after the basic fixed-frequency + burst mode strategy is validated.

---

## 8. Pseudocode: `DCDC_LightLoad_Tick()`

Called at 1 kHz from the main loop while in `APP_RUN` state. Manages light-load entry/exit and adjusts skip ratio.

```c
typedef enum {
    LIGHTLOAD_INACTIVE = 0,
    LIGHTLOAD_ACTIVE   = 1,
} LightLoadState_t;

typedef struct {
    LightLoadState_t state;
    uint32_t         entry_timer;       /* ms timestamp for entry debounce  */
    uint8_t          cycle_count;       /* current position in skip pattern */
    uint8_t          pattern_len;       /* M: total cycles in pattern (8)   */
    uint8_t          skip_count;        /* N: number of skipped cycles      */
    float            duty_min;          /* minimum duty cycle (fraction)    */
    float            duty_demand_filt;  /* filtered duty demand from PI loop*/
    float            vout_prev;         /* previous V_out sample            */
    bool             current_cycle_skip;/* true if current cycle is skipped */
} LightLoad_t;

static LightLoad_t g_lightload;

#define DUTY_MIN_THRESH    0.05f    /* 5% — minimum for efficient operation */
#define DUTY_EXIT_HYST     0.02f    /* 2% — hysteresis for exit             */
#define ENTRY_DEBOUNCE_MS  50       /* sustained below threshold            */
#define PATTERN_LEN        8        /* M = 8 switching cycles               */
#define SKIP_MAX           7        /* maximum skippable cycles (M - 1)     */
#define VOUT_DROP_EXIT     5.0f     /* V below target → immediate exit      */

void DCDC_LightLoad_Tick(void)
{
    float duty_demand = DCDC_GetDutyDemand();  /* from PI voltage loop */
    float vout = ADC_Read_VoutFilt();

    switch (g_lightload.state) {

    case LIGHTLOAD_INACTIVE:
        /* Check entry condition: duty-cycle demand below minimum */
        if (duty_demand < DUTY_MIN_THRESH) {
            if (g_lightload.entry_timer == 0)
                g_lightload.entry_timer = SysTimer_GetMs();
            else if ((SysTimer_GetMs() - g_lightload.entry_timer) > ENTRY_DEBOUNCE_MS) {
                /* Enter light-load mode */
                g_lightload.state = LIGHTLOAD_ACTIVE;
                g_lightload.duty_min = DUTY_MIN_THRESH;
                g_lightload.cycle_count = 0;
                g_lightload.skip_count = 1;  /* Start with minimal skipping */
                g_lightload.pattern_len = PATTERN_LEN;
            }
        } else {
            g_lightload.entry_timer = 0;
        }
        break;

    case LIGHTLOAD_ACTIVE:
        /* Adjust skip count based on V_out error (slow outer loop at 1 kHz) */
        if (vout > g_vout_target + 1.0f && g_lightload.skip_count < SKIP_MAX) {
            g_lightload.skip_count++;  /* Output too high → skip more */
        } else if (vout < g_vout_target - 1.0f && g_lightload.skip_count > 0) {
            g_lightload.skip_count--;  /* Output too low → skip fewer */
        }

        /* Check exit condition: load has increased */
        if (duty_demand > DUTY_MIN_THRESH + DUTY_EXIT_HYST) {
            g_lightload.state = LIGHTLOAD_INACTIVE;
            g_lightload.entry_timer = 0;
            DCDC_LightLoad_ReleaseOverrides();
        }

        /* Fast exit on V_out drop is handled in ISR (§5) */
        break;
    }
}
```

---

## References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] — DC-DC duty-cycle control (§5), HS-PWM configuration
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] — DC-DC operating frequency, switching loss analysis
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/01-Application State Machine]] — APP_RUN state

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial draft — replaces LLC Burst Mode with DAB pulse-skipping |
| 0.2 | 2026-03-12 | Manas Pradhan | Polymorphic migration: single-phase full-bridge duty-cycle burst mode at 140 kHz. |
| **1.0** | **2026-04-22** | **Manas Pradhan** | **Rev 1.0 stale banner added.** Light-load strategy changes fundamentally to **phase-shedding (3→2→1 legs)** + adaptive F_sw (100 → 230 kHz) per DS70005603A. Refresh deferred to EP-03. |
