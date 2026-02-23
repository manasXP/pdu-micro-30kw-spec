---
tags: [PDU, firmware, DAB, light-load, pulse-skipping, dsPIC33CH]
created: 2026-02-23
---

# 04 – DAB Light-Load Mode

> [!note] Scope
> This document covers the **light-load pulse-skipping algorithm** for the Dual Active Bridge (DAB) DC-DC converter. For DAB phase-shift control and PWM configuration, see [[06-Firmware Architecture]] §5. For the overall application state machine (light-load mode runs as a sub-state within `APP_RUN`), see [[01-Application State Machine]]. For the DAB power transfer equation and phase-shift relationships, see [[03-DAB Power Transfer Analysis]].

---

## 1. Problem Statement

Below ~10% load (< 3 kW), the DAB phase shift `phi` becomes very small. This creates several interrelated problems:

- **ZVS loss at small phase shifts:** At very small `phi`, there is insufficient energy stored in the series inductance `Ls` to fully charge/discharge the MOSFET output capacitances `Coss` during the dead-time interval. Once ZVS is lost, switching losses increase sharply and device stress rises.
- **Circulating currents dominate:** Even at `phi = 0`, the transformer magnetizing current and parasitic ringing create non-trivial circulating currents. At light load, these circulating losses can exceed the delivered power.
- **Efficiency collapse:** Without mitigation, efficiency drops from >96% at rated load to <80% at 1 kW (3% load).
- **No frequency knob:** Unlike an LLC converter (which reduces gain by increasing switching frequency), the DAB operates at a **fixed switching frequency** (100 kHz). The only control variable in Single Phase-Shift (SPS) modulation is `phi`. This means the conventional frequency-based light-load strategy is not available.

Two strategies address this:

1. **Minimum phase-shift clamp with pulse-skipping** (implemented in firmware v1.0, this document)
2. **Dual Phase-Shift (DPS) modulation** — adds an inner phase-shift to reduce circulating current (reserved for firmware v2.0, see §7)

---

## 2. Light-Load Sub-States

Light-load mode is a sub-state machine within `APP_RUN`. It does not change the top-level application state.

```
                      ┌─────────────────────────────────────────────┐
                      │                  APP_RUN                    │
                      │                                             │
                      │   ┌───────────────────┐                     │
                      │   │ LIGHTLOAD_INACTIVE │  (normal SPS)      │
                      │   └────────┬──────────┘                     │
                      │            │ φ < φ_min for > 50 ms          │
                      │            v                                │
                      │   ┌───────────────────┐                     │
                      │   │ LIGHTLOAD_ACTIVE   │  (pulse-skipping)  │
                      │   │                   │                     │
                      │   │  Skip N of M cycles│                    │
                      │   │  φ = φ_min during  │                    │
                      │   │  active cycles     │                    │
                      │   └────────┬──────────┘                     │
                      │            │ load increases                 │
                      │            │ (φ demand > φ_min + hysteresis)│
                      │            v                                │
                      │   ┌───────────────────┐                     │
                      │   │ LIGHTLOAD_INACTIVE │                     │
                      │   └───────────────────┘                     │
                      └─────────────────────────────────────────────┘
```

### 2.1 Entry/Exit Conditions

| Parameter | Value |
|-----------|-------|
| Light-load entry | `phi_demand` < `phi_min` (~0.05 rad) sustained > 50 ms |
| Light-load exit | `phi_demand` > `phi_min` + 0.02 rad (hysteresis) |
| `phi_min` | ~0.05 rad (minimum phase shift for ZVS at full `V_bus`) |
| V_out monitoring | Continuous at 100 kHz via DAB phase-shift ISR |

### 2.2 State Transitions

| Source | Condition | Target | Action |
|--------|-----------|--------|--------|
| LIGHTLOAD_INACTIVE | `phi_demand` < `phi_min` for > 50 ms | LIGHTLOAD_ACTIVE | Enable pulse-skipping, set `phi = phi_min` |
| LIGHTLOAD_ACTIVE | `phi_demand` > `phi_min` + 0.02 rad | LIGHTLOAD_INACTIVE | Disable pulse-skipping, return to normal SPS |
| LIGHTLOAD_ACTIVE | V_out < V_target - 5 V | LIGHTLOAD_INACTIVE | Immediate exit for load transient |
| LIGHTLOAD_ACTIVE | dI/dt > 2 A/ms | LIGHTLOAD_INACTIVE | Fast exit on load step detection |

### 2.3 Hysteresis Rationale

The 0.02 rad hysteresis band between entry and exit prevents oscillation at the boundary. At 750 V output and typical transformer parameters (`Ls` ~ 15 uH, `fs` = 100 kHz, `n` = 1), the 0.02 rad hysteresis corresponds to approximately 500 W of load change — enough to avoid chatter but small enough for responsive transitions.

---

## 3. Pulse-Skipping Implementation

### 3.1 Concept

During **active** cycles, the DAB operates normally at `phi = phi_min`, which is the minimum phase shift that guarantees ZVS under all operating conditions. This ensures soft switching is maintained in every active cycle.

During **skip** cycles, all DAB PWM outputs are held in their idle state (all MOSFETs off). The transformer is completely de-energized, eliminating all switching and circulating current losses for those cycles.

The skip ratio determines average power delivery:

```
P_avg = P_at_φmin × (M - N) / M

Where:
  M = total cycle count in pattern (e.g., 8)
  N = skipped cycles (0 to M-1)
  P_at_φmin = power delivered at minimum phase shift

Example at 750 V output:
  P_at_φmin ≈ 4.5 kW (depends on Ls, Vbus, Vout, fs)
  With N = 5, M = 8: P_avg = 4.5 × 3/8 = 1.69 kW
  With N = 7, M = 8: P_avg = 4.5 × 1/8 = 0.56 kW
```

### 3.2 Skip Pattern

- **Pattern length:** `M = 8` switching cycles (80 us at 100 kHz switching frequency)
- **Skip count:** `N` varies from 0 (all active, no skipping) to 7 (1 of 8 active = 12.5% of `P_at_phi_min`)
- **Regulation:** The outer voltage loop adjusts `N` based on V_out error:
  - V_out rising above target: increment `N` (skip more cycles)
  - V_out falling below target: decrement `N` (skip fewer cycles)
- **Pattern distribution:** Skip cycles are spread evenly within the pattern to minimize output voltage ripple. For `N = 4`, the pattern is `ASASASAS` (A = active, S = skip) rather than `AAAASSSS`.

### 3.3 Distributed Skip Pattern Table

| N (skip) | Pattern (A=active, S=skip) | Active Fraction | Approx. Power (at 4.5 kW phi_min) |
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

### 3.4 dsPIC33CH Implementation

Unlike the STM32G474 HRTIM which has a dedicated Burst Mode Controller (BMC) that can autonomously gate timer outputs, the dsPIC33CH requires **software-managed output control** using the PWM Generator Override Control (`OVRCON`) registers or the `PGxCON.ON` bit.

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

/* In DAB Phase-Shift ISR (100 kHz, master core) */
void DAB_PhaseShift_ISR(void)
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
            /* Skip cycle: force all DAB outputs to idle via OVRCON */
            PG4IOCONbits.OVRENH = 1;  /* Override high-side output */
            PG4IOCONbits.OVRENL = 1;  /* Override low-side output  */
            PG5IOCONbits.OVRENH = 1;
            PG5IOCONbits.OVRENL = 1;
            PG6IOCONbits.OVRENH = 1;
            PG6IOCONbits.OVRENL = 1;
            PG7IOCONbits.OVRENH = 1;
            PG7IOCONbits.OVRENL = 1;
            /* Override data = 0 → all outputs low (MOSFETs off) */
        } else {
            /* Active cycle: release overrides, normal operation at φ_min */
            PG4IOCONbits.OVRENH = 0;
            PG4IOCONbits.OVRENL = 0;
            PG5IOCONbits.OVRENH = 0;
            PG5IOCONbits.OVRENL = 0;
            PG6IOCONbits.OVRENH = 0;
            PG6IOCONbits.OVRENL = 0;
            PG7IOCONbits.OVRENH = 0;
            PG7IOCONbits.OVRENL = 0;
            DAB_SetPhaseShift(g_lightload.phi_min);
        }

        /* Load step detection runs every cycle (even during skip) */
        DAB_LightLoad_LoadDetect(vout, g_lightload.vout_prev);
        g_lightload.vout_prev = vout;
    }
}
```

> [!warning] Timing constraint
> The OVRCON register updates must complete before the next PWM edge. At 100 kHz switching frequency, the ISR has a 10 us window. The override logic above takes approximately 0.5 us on the dsPIC33CH master core at 200 MHz — well within budget.

---

## 4. PI Integrator Management During Skip Cycles

During skip cycles, the DAB voltage/current PI integrators must be frozen. If the integrator continues to accumulate error during skip cycles (when no control action is applied), it will wind up and cause a voltage overshoot when the next active cycle fires.

```c
/* In DAB voltage control loop (called from DAB_PhaseShift_ISR) */
void DAB_VoltageControl(float vout)
{
    float error = g_vout_ref - vout;

    if (g_lightload.state == LIGHTLOAD_ACTIVE && g_lightload.current_cycle_skip) {
        /* Skip cycle: freeze integrator to prevent windup.
         * Proportional path remains active for monitoring only —
         * it does not drive the phase register during skip. */

        /* Optional slow decay to prevent stale integrator state
         * after long idle periods. Tau ≈ 10 ms at 100 kHz. */
        g_dab_pi.integrator *= 0.999f;

        return;  /* Do not update PHASE register */
    }

    /* Normal PI update — active cycle or LIGHTLOAD_INACTIVE */
    g_dab_pi.integrator += g_dab_pi.Ki * error * DT_100KHZ;
    g_dab_pi.integrator = CLAMP(g_dab_pi.integrator, PI_INTEG_MIN, PI_INTEG_MAX);

    float phi_demand = g_dab_pi.Kp * error + g_dab_pi.integrator;
    phi_demand = CLAMP(phi_demand, PHI_MIN, PHI_MAX);

    DAB_SetPhaseShift(phi_demand);
}
```

### 4.1 Integrator Re-initialization on Light-Load Exit

When transitioning from `LIGHTLOAD_ACTIVE` back to `LIGHTLOAD_INACTIVE`, the integrator is not reset — it retains its last frozen value. This provides a smooth handoff back to normal SPS control without a step change in phase shift.

---

## 5. Load Step Detection

During light-load mode (including skip cycles), the output capacitor discharges into the load. V_out is monitored at the full 100 kHz ISR rate for fast load transient detection.

| Detection Method | Threshold | Response Time |
|-----------------|-----------|---------------|
| V_out absolute drop | V_out < V_target - 5 V | 1 sample (10 us at 100 kHz) |
| dI/dt estimation | dV_out/dt x C_out > 2 A/ms | 2 samples (20 us, via V_out differentiation) |
| V_out large drop | V_out < V_target - 10 V | 1 sample, immediate exit + fault flag |

```c
void DAB_LightLoad_LoadDetect(float vout, float vout_prev)
{
    /* Method 1: Absolute voltage drop */
    if (vout < g_vout_target - 5.0f) {
        DAB_LightLoad_ExitImmediate();
        return;
    }

    /* Method 2: dI/dt estimation from capacitor voltage change
     * i_load ≈ C_out × dV/dt
     * At 100 kHz sample rate, dt = 10 us */
    float dvdt = (vout - vout_prev) * DAB_SAMPLE_RATE_HZ;  /* V/s */
    float di_est = fabsf(dvdt) * C_OUT_F;                    /* A/s */
    if (di_est > 2000.0f) {  /* 2 A/ms = 2000 A/s */
        DAB_LightLoad_ExitImmediate();
        return;
    }

    /* Method 3: Large drop → possible short or rapid load step */
    if (vout < g_vout_target - 10.0f) {
        DAB_LightLoad_ExitImmediate();
        Protection_SetFlag(PROT_LOAD_TRANSIENT);
    }
}

void DAB_LightLoad_ExitImmediate(void)
{
    /* Release all PWM overrides immediately */
    PG4IOCONbits.OVRENH = 0;  PG4IOCONbits.OVRENL = 0;
    PG5IOCONbits.OVRENH = 0;  PG5IOCONbits.OVRENL = 0;
    PG6IOCONbits.OVRENH = 0;  PG6IOCONbits.OVRENL = 0;
    PG7IOCONbits.OVRENH = 0;  PG7IOCONbits.OVRENL = 0;

    /* Return to normal SPS mode */
    g_lightload.state = LIGHTLOAD_INACTIVE;
    g_lightload.cycle_count = 0;

    /* Unfreeze PI integrator */
    /* (integrator retains its last value for smooth handoff) */
}
```

---

## 6. Efficiency vs. Ripple Trade-Off

| Load (kW) | Without Light-Load | With Pulse-Skip | V_out Ripple (pk-pk) |
|-----------|-------------------|-----------------|---------------------|
| 0.5 (1.7%) | ~70% | ~85% | ~8 V (1.1% at 750 V) |
| 1.0 (3%) | ~78% | ~89% | ~6 V (0.8% at 750 V) |
| 2.0 (7%) | ~84% | ~92% | ~4 V (0.5%) |
| 3.0 (10%) | ~89% | ~93% | ~2 V (0.3%) |

> [!tip] Ripple management
> At 1 kW with pulse-skipping, the 6 V peak-to-peak ripple translates to approximately 1.7 V RMS at 750 V (0.23%), well within the 0.5% RMS specification. If ripple is excessive at very light loads, the pattern length `M` can be increased from 8 to 16, providing finer skip granularity at the cost of a larger lookup table.

### 6.1 Ripple Estimation

The output voltage ripple during pulse-skipping depends on the output capacitance, load current, and skip duration:

```
Delta_V ≈ (I_load × N × T_sw) / C_out

Where:
  I_load = load current (A)
  N = consecutive skip cycles (worst case)
  T_sw = switching period = 10 us at 100 kHz
  C_out = output capacitance (F)

Example: I_load = 1.33 A (1 kW at 750 V), N = 4, T_sw = 10 us, C_out = 1 mF
  Delta_V = 1.33 × 4 × 10e-6 / 1e-3 = 0.053 V (per skip burst)
```

> [!note]
> The distributed skip pattern (§3.3) limits the maximum consecutive skip count to approximately `N/2`, which halves the worst-case ripple compared to a contiguous skip pattern.

---

## 7. Future Enhancement: Dual Phase-Shift (DPS) Modulation

At light load, DPS modulation adds an **inner phase-shift** within each H-bridge. Instead of a simple two-level square wave, each bridge generates a three-level waveform (positive, zero, negative) by phase-shifting the two legs of the same bridge relative to each other.

### 7.1 Benefits of DPS

- **Reduced circulating current:** The zero-voltage intervals reduce the RMS current through the transformer and switches without losing ZVS
- **Continuous regulation:** Unlike pulse-skipping, DPS provides smooth, continuous power regulation down to very light loads
- **Lower ripple:** No output voltage pulsation from skipped cycles

### 7.2 Implementation Complexity

DPS requires independent phase control of all four bridge legs (8 PWM signals), which significantly increases the PWM configuration complexity on the dsPIC33CH. Each leg pair needs a separate phase register, and the modulation strategy requires real-time computation of two phase-shift angles (`phi_outer` and `phi_inner`).

This enhancement is reserved for firmware v2.0 after the basic SPS + pulse-skipping strategy is validated.

---

## 8. Pseudocode: `DAB_LightLoad_Tick()`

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
    float            phi_min;           /* minimum phase shift for ZVS (rad)*/
    float            phi_demand_filt;   /* filtered phi demand from PI loop */
    float            vout_prev;         /* previous V_out sample            */
    bool             current_cycle_skip;/* true if current cycle is skipped */
} LightLoad_t;

static LightLoad_t g_lightload;

#define PHI_MIN_ZVS        0.05f    /* rad — minimum for ZVS              */
#define PHI_EXIT_HYST      0.02f    /* rad — hysteresis for exit           */
#define ENTRY_DEBOUNCE_MS  50       /* sustained below threshold           */
#define PATTERN_LEN        8        /* M = 8 switching cycles              */
#define SKIP_MAX           7        /* maximum skippable cycles (M - 1)    */
#define VOUT_DROP_EXIT     5.0f     /* V below target → immediate exit     */

void DAB_LightLoad_Tick(void)
{
    float phi_demand = DAB_GetPhiDemand();  /* from PI voltage loop */
    float vout = ADC_Read_VoutFilt();

    switch (g_lightload.state) {

    case LIGHTLOAD_INACTIVE:
        /* Check entry condition: phase-shift demand below ZVS minimum */
        if (phi_demand < PHI_MIN_ZVS) {
            if (g_lightload.entry_timer == 0)
                g_lightload.entry_timer = SysTimer_GetMs();
            else if ((SysTimer_GetMs() - g_lightload.entry_timer) > ENTRY_DEBOUNCE_MS) {
                /* Enter light-load mode */
                g_lightload.state = LIGHTLOAD_ACTIVE;
                g_lightload.phi_min = PHI_MIN_ZVS;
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
        if (phi_demand > PHI_MIN_ZVS + PHI_EXIT_HYST) {
            g_lightload.state = LIGHTLOAD_INACTIVE;
            g_lightload.entry_timer = 0;
            DAB_LightLoad_ReleaseOverrides();
        }

        /* Fast exit on V_out drop is handled in ISR (§5) */
        break;
    }
}
```

---

## References

- [[06-Firmware Architecture]] — DAB phase-shift control (§5), HS-PWM PHASE register (§5.1)
- [[01-Topology Selection]] — DAB operating frequency, ZVS conditions
- [[01-Application State Machine]] — APP_RUN state
- [[03-DAB Power Transfer Analysis]] — Power vs phase-shift relationship, ZVS boundary analysis

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial draft — replaces LLC Burst Mode |
