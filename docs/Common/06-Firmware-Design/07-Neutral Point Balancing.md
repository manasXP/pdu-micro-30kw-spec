---
tags: [PDU, firmware, Vienna-PFC, neutral-point, balancing, dsPIC33AK]
created: 2026-02-22
updated: 2026-04-22
---

# 07 – Neutral Point Balancing

> [!note] Rev 1.0 — Unchanged (PFC-only)
> Neutral point balancing is a PFC-stage algorithm and is **not affected** by the Rev 1.0 DAB migration. The algorithm moves from the Rev 0.8 dsPIC33CH slave core to the Rev 0.9 single-core dsPIC33AK (already captured in the Rev 0.9 migration banner) and remains unchanged in Rev 1.0. Bus setpoint is 750 V (vs prior 700 V), but balance targets the midpoint split (±V_BUS/2) so the algorithm is unaffected.

> [!note] Scope
> This document covers the **neutral point (NP) voltage balancing algorithm** for the Vienna rectifier DC-link midpoint. NP balance runs entirely on the **slave core** (PFC domain); results do not need to cross to the master core. For the bus voltage loop structure and NP balance overview, see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] §4.3. For the ADC channels used (V_cap_top, V_cap_bot), see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/06-ADC Pipeline and DMA Configuration]].

---

## 1. Problem Statement

The Vienna rectifier splits the DC bus into two series capacitors (C_top and C_bot), forming a **neutral point (NP)** at their junction. Ideally, V_cap_top = V_cap_bot = V_bus/2. In practice, the midpoint drifts due to:

- **Asymmetric switching**: Unequal duty cycles across phases (manufacturing tolerance, gate driver mismatch)
- **Grid voltage unbalance**: Different phase voltages cause asymmetric current draw
- **Load transients**: Uneven energy extraction from top/bottom halves
- **Capacitor tolerance**: ±20% ESR and capacitance variation between top and bottom caps

**Consequences of NP drift:**
- Increased voltage stress on one capacitor bank (risk of exceeding V_rated)
- Asymmetric device stress (SiC MOSFETs see different blocking voltages)
- Increased even-harmonic distortion in line currents
- Potential saturation of input inductors under heavy unbalance

---

## 2. Sensing

| Signal | ADC | Trigger | Sample Rate | Resolution |
|--------|-----|---------|-------------|-----------|
| V_cap_top | Slave core ADC, CH_TOP | Timer-triggered | 1 kHz | 16-bit (SW 16× oversample) |
| V_cap_bot | Slave core ADC, CH_BOT | Timer-triggered | 1 kHz | 16-bit (SW 16× oversample) |

Both channels are sampled by the slave core's dedicated ADC, triggered by a timer period match at 1 kHz. Results are written into a DMA buffer on the slave core. Software accumulates 16 consecutive samples and right-shifts by 4 to produce 16-bit effective resolution.

**Error signal:**

```
V_NP_err = V_cap_top − V_cap_bot
```

- `V_NP_err > 0`: Top capacitor overvoltaged → need to reduce top half charging
- `V_NP_err < 0`: Bottom capacitor overvoltaged → need to reduce bottom half charging

---

## 3. P-Controller Design

A simple proportional controller is sufficient because:
- The plant (capacitor voltage integrator) provides inherent integral action
- PI would risk oscillation at the 300 Hz ripple frequency
- The required bandwidth is low (< 10 Hz)

### 3.1 Control Law

```
d_offset = K_NP × V_NP_err
```

Where:
- `d_offset` is a duty cycle offset added to the zero-sequence component of the SVM modulation
- `K_NP` is the proportional gain (dimensionless: modulation index per volt)

### 3.2 Gain Selection

| Parameter | Minimum | Typical | Maximum |
|-----------|---------|---------|---------|
| K_NP | 0.001 | 0.005 | 0.01 |
| Bandwidth | ~1 Hz | ~5 Hz | ~10 Hz |
| Steady-state error | < 1 V | < 1 V | < 1 V |

**Tuning rationale:**
- K_NP = 0.005: at V_NP_err = 10 V → d_offset = 0.05 (5% modulation adjustment)
- Settling time: ~200 ms for a 20 V step disturbance
- Higher K_NP gives faster response but risks injecting audible harmonics (> 5 Hz bandwidth overlaps with grid frequency harmonics)

---

## 4. Integration with SVM Zero-Sequence Injection

The Space Vector Modulation (SVM) already produces three-phase duty cycles (d_a, d_b, d_c) from the inverse Park transform output. The NP balance offset is added as a **common-mode (zero-sequence) component**:

```
d_a' = d_a + d_offset
d_b' = d_b + d_offset
d_c' = d_c + d_offset
```

This shifts all three phases equally, which:
- Does not affect the differential-mode (line-to-line) output voltages
- Biases the NP current to rebalance the capacitor voltages
- Is equivalent to injecting a zero-sequence voltage

### 4.1 Why Zero-Sequence Works

In a 3-wire system (Vienna rectifier has no neutral return), the zero-sequence component does not flow as line current. Instead, it redistributes charge between C_top and C_bot by biasing which capacitor is charged during each switching interval.

---

## 5. Saturation and Limiting

### 5.1 Modulation Index Clamp

The zero-sequence offset is clamped to prevent over-modulation:

```
d_offset = CLAMP(d_offset, -0.05, +0.05)
```

**±5% of modulation index** is sufficient to correct typical imbalances without affecting THD.

### 5.2 Warning Condition

If the imbalance persists despite maximum correction effort:

| Condition | Threshold | Action |
|-----------|-----------|--------|
| |V_NP_err| > 20 V for > 1 s | Warning | Log event, set LED amber |
| |V_NP_err| > 50 V for > 100 ms | Major fault | → FAULT state (capacitor overstress risk) |

---

## 6. Expected Performance

| Grid Condition | Expected |V_NP_err| | Notes |
|---------------|----------------------|-------|
| Balanced grid (< 2% unbalance) | < 5 V | Well within limits |
| 5% grid voltage unbalance | < 10 V | Normal industrial environment |
| 10% grid voltage unbalance | < 15 V | Weak grid, rural installation |
| Phase loss (one phase missing) | — | Not correctable; PLL detects phase loss → FAULT |
| Capacitor 20% mismatch | < 8 V | Worst-case component tolerance |

---

## 7. Pseudocode: `NP_Balance_Update()`

Called at 1 kHz from the bus voltage background loop on the **slave core** (PFC domain), within `APP_RUN` / `APP_DERATE` states.

```c
#define KNP_GAIN           0.005f   /* modulation index per volt */
#define NP_OFFSET_MAX      0.05f    /* ±5% clamp */
#define NP_WARN_THRESHOLD  20.0f    /* V */
#define NP_WARN_TIME_MS    1000     /* 1 s sustained */
#define NP_FAULT_THRESHOLD 50.0f    /* V */
#define NP_FAULT_TIME_MS   100      /* 100 ms sustained */

typedef struct {
    float    d_offset;        /* zero-sequence duty offset */
    float    v_np_err;        /* V_cap_top - V_cap_bot */
    uint32_t warn_timer;      /* timestamp when warning condition started */
    uint32_t fault_timer;     /* timestamp when fault condition started */
} NP_Balance_t;

static NP_Balance_t g_np;

void NP_Balance_Update(void)
{
    /* Read capacitor voltages from slave core ADC DMA buffer (already oversampled) */
    float v_top = ADC_Read_VcapTop();   /* slave core ADC channel */
    float v_bot = ADC_Read_VcapBot();   /* slave core ADC channel */

    /* Compute error */
    g_np.v_np_err = v_top - v_bot;

    /* P-controller */
    g_np.d_offset = KNP_GAIN * g_np.v_np_err;

    /* Clamp */
    if (g_np.d_offset > NP_OFFSET_MAX)  g_np.d_offset = NP_OFFSET_MAX;
    if (g_np.d_offset < -NP_OFFSET_MAX) g_np.d_offset = -NP_OFFSET_MAX;

    /* Export to PFC current ISR (read in SVM apply).
     * Slave core is single-threaded for PFC, so a volatile store
     * is sufficient — no atomic intrinsic required. */
    g_svm_zs_offset = g_np.d_offset;   /* volatile float */

    /* --- Warning / Fault monitoring --- */
    uint32_t now = SlaveTimer_GetTick();   /* slave core free-running timer tick (ms) */
    float abs_err = fabsf(g_np.v_np_err);

    /* Warning: |err| > 20 V for > 1 s */
    if (abs_err > NP_WARN_THRESHOLD) {
        if (g_np.warn_timer == 0) g_np.warn_timer = now;
        if ((now - g_np.warn_timer) > NP_WARN_TIME_MS) {
            EventLog_Write(EVT_NP_IMBALANCE_WARN, (uint16_t)(g_np.v_np_err * 10.0f));
            LED_SetAmber();
        }
    } else {
        g_np.warn_timer = 0;
    }

    /* Fault: |err| > 50 V for > 100 ms */
    if (abs_err > NP_FAULT_THRESHOLD) {
        if (g_np.fault_timer == 0) g_np.fault_timer = now;
        if ((now - g_np.fault_timer) > NP_FAULT_TIME_MS) {
            /* Signal master core via MSI mailbox to enter FAULT state */
            MSI_Mailbox_SendFault(FAULT_NP_IMBALANCE);
        }
    } else {
        g_np.fault_timer = 0;
    }
}
```

### 7.1 Integration in PFC Current ISR

The zero-sequence offset is applied inside the SVM calculation on the slave core:

```c
/* Inside PFC_dq_Control() on slave core, after inverse Park transform: */
void SVM_ApplyZeroSequence(float *da, float *db, float *dc)
{
    /* Single-threaded on slave core — volatile read is sufficient */
    float zs = g_svm_zs_offset;   /* volatile float */
    *da += zs;
    *db += zs;
    *dc += zs;

    /* Clamp individual duties to [0, 1] */
    *da = CLAMP(*da, 0.0f, 1.0f);
    *db = CLAMP(*db, 0.0f, 1.0f);
    *dc = CLAMP(*dc, 0.0f, 1.0f);
}
```

> [!tip] Core Assignment
> Both `NP_Balance_Update()` and `SVM_ApplyZeroSequence()` execute entirely on the **slave core** (PFC domain). The NP balance result (`d_offset`) stays local to the slave core and does not need to cross to the master. Only fault escalation uses the MSI mailbox to notify the master core.

---

## References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] — Bus voltage loop and NP balance overview (§4.3)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/06-ADC Pipeline and DMA Configuration]] — Slave core ADC channel allocation for V_cap_top/V_cap_bot
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] — Vienna rectifier midpoint topology
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] — Capacitor temperature and ESR derating
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/01-Application State Machine]] — APP_RUN state where NP balance runs (this sub-folder)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/03-Fault State Machine and Recovery]] — MSI mailbox fault signaling from slave to master

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (STM32G474RE) |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrate to dsPIC33CH512MP506: slave core ADC, timer tick, volatile store, MSI fault mailbox |
