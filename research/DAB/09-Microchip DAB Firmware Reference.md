---
tags: [pdu, DAB, dc-dc, Microchip, firmware, dsPIC33CK, reference-design, phase-shift, control-loop]
created: 2026-02-23
updated: 2026-04-22
aliases: [DAB Firmware Reference, dsPIC33CK DAB Firmware, Microchip DAB Control Code, Microchip DAB Firmware Reference]
status: active (un-archived Rev 1.0)
---

# Microchip 11 kW DAB Firmware Reference (dsPIC33CK)

> [!success] Re-activated — Rev 1.0 (2026-04-22)
> Deprecated in Rev 0.8. **Rev 1.0** re-adopts DAB; each of our 3 legs runs a port of this firmware on its dsPIC33CK256MP506. Content below is informative but **supplementary** to the Rev 1.0 authoritative per-leg reference: [[17-Microchip 11kW DAB Reference Design]]. Our per-leg firmware follows DS70005603A (2025 update) which refines this platform.

See also: [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/08-Microchip DAB Reference Design]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/06-dsPIC33CH Controller Architecture]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/01-Application State Machine]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/02-Power-On Sequence and Ramp Control]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/03-Fault State Machine and Recovery]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/06-ADC Pipeline and DMA Configuration]]

> [!info] Context
> This note documents the firmware architecture of Microchip's 11 kW DAB demonstration platform (dsPIC33CK-DAB). The firmware is a production-quality reference for single-phase DAB control using the dsPIC33CK256MP506. This analysis extracts the patterns, data structures, and control techniques relevant to the PDU-Micro project's 3-phase interleaved DAB firmware on the dsPIC33CH512MP506 (dual-core).
>
> **Source:** [GitHub: dspic33ck-power-dcdc-dual-active-bridge-development-platform](https://github.com/microchip-pic-avr-examples/dspic33ck-power-dcdc-dual-active-bridge-development-platform)

---

## 1. Firmware Architecture Overview

### 1.1 Project Structure

```
dspic33ck-dab.X/
├── main.c                          # Entry point, peripheral init
├── main_tasks.c                    # Scheduler task callbacks
├── dcdt/                           # DCDT-generated compensator coefficients
│   ├── dab_psvo/                   #   Primary→Secondary Voltage (forward)
│   ├── dab_psio/                   #   Primary→Secondary Current (forward)
│   ├── dab_pspo/                   #   Primary→Secondary Power (forward)
│   ├── dab_spvo/                   #   Secondary→Primary Voltage (reverse)
│   ├── dab_spio/                   #   Secondary→Primary Current (reverse)
│   └── dab_sppo/                   #   Secondary→Primary Power (reverse)
├── mcc_generated_files/            # MCC-generated peripheral drivers
│   ├── adc/                        #   ADC1 driver
│   ├── can/                        #   CAN1 driver (CAN-FD for PBV GUI)
│   ├── clc/                        #   Configurable Logic Cell
│   ├── cmp/                        #   Analog comparators (CMP1-3)
│   ├── crc/                        #   CRC peripheral
│   ├── pwm_hs/                     #   High-Speed PWM module
│   ├── system/                     #   Clock, pins, interrupts, config bits
│   ├── timer/                      #   SCCP1 (control loop timer), TMR1 (OS tick)
│   └── uart/                       #   UART1 driver
└── sources/
    ├── config/
    │   ├── config.h                #   System-level parameters and thresholds
    │   ├── hardware.h              #   Sensor gain/offset constants
    │   └── macros.h                #   Computed PWM/ADC/fault macros
    ├── device/
    │   ├── dev_current_sensor.c/h  #   Current sensor offset calibration
    │   ├── dev_fan.c/h             #   Fan control
    │   ├── dev_iso_voltage_sense.c/h # Isolated voltage acquisition
    │   ├── dev_led.c/h             #   LED indicator driver
    │   └── dev_temp.c/h            #   Temperature sensing
    ├── driver/mcc_extension/
    │   ├── drv_custom_config_pwm.h #   PWM fault/trigger extensions
    │   ├── drv_custom_config_adc.h #   ADC filter configuration
    │   └── drv_mcc_extension_pwm.h #   PWM swap/mode helper macros
    ├── fault/
    │   ├── fault.c/h               #   Fault detection and handler
    │   ├── fault_common.c/h        #   Generic fault object (counter-based)
    │   └── fault_typedef.h         #   Fault data structures
    ├── os/
    │   ├── os.c/h                  #   OS initialization
    │   ├── os_scheduler_100us.c    #   100 µs tick scheduler (primary)
    │   ├── os_scheduler_1ms.c      #   1 ms tick scheduler (alternative)
    │   ├── os_sys_time.c/h         #   System time tracking
    │   ├── os_timer.c/h            #   Software timer abstraction
    │   └── os_watchdog.c/h         #   Watchdog driver
    ├── pwrctrl/
    │   ├── pwrctrl.c/h             #   Top-level power control init/execute
    │   ├── pwrctrl_sm.c            #   Power control state machine
    │   ├── pwrctrl_isr.c/h         #   Control loop ISR (100 kHz)
    │   ├── pwrctrl_isr_extension.c #   ADC processing, control loops, AGC
    │   ├── pwrctrl_pwm.c/h         #   PWM phase/period distribution
    │   ├── pwrctrl_common.c/h      #   Ramp generator, averaging utility
    │   ├── pwrctrl_comm_interface.c/h # PBV getter/setter API
    │   ├── pwrctrl_typedef.h       #   All power control data structures
    │   └── dcdt/
    │       ├── pwrctrl_dcdt.c/h    #   Compensator initialization
    │       ├── smps_control.h      #   SMPS_2P2Z_T / SMPS_3P3Z_T types
    │       ├── smps_2p2z_dspic.s   #   DSP assembly: 2P2Z update
    │       └── smps_3p3z_dspic.s   #   DSP assembly: 3P3Z update
    └── comm/
        ├── PBV_CAN.c/h             #   CAN-FD transport for PBV GUI
        ├── PBV_UART.c/h            #   UART transport for PBV GUI
        ├── PBV_DAB_frame_map.c/h   #   CAN frame definitions
        ├── PBV_config.c/h          #   PBV configuration
        └── PBV_interface.c/h       #   PBV task scheduling
```

### 1.2 Software Layers

```
┌─────────────────────────────────────────────────┐
│  Application Layer                              │
│  ┌─────────┐ ┌──────────┐ ┌───────┐ ┌────────┐  │
│  │ PwrCtrl │ │  Fault   │ │  Comm │ │ Device │  │
│  │   SM    │ │  Engine  │ │ (PBV) │ │ Drivers│  │
│  └────┬────┘ └────┬─────┘ └───┬───┘ └────┬───┘  │
├───────┼───────────┼───────────┼──────────┼──────┤
│  Control Layer                                  │
│  ┌─────────┐ ┌──────────┐ ┌───────┐             │
│  │ ISR     │ │  DCDT    │ │  PWM  │             │
│  │(100kHz) │ │2P2Z Comp │ │ Dist  │             │
│  └────┬────┘ └────┬─────┘ └───┬───┘             │
├───────┼──────────┼─────────┼────────────────────┤
│  OS / Scheduler Layer                           │
│  ┌──────────────────────────────────────┐       │
│  │ Timer1 ISR → 100µs → 1ms → 10ms →    │       │
│  │              100ms → 1s cascaded     │       │
│  └──────────────────────────────────────┘       │
├─────────────────────────────────────────────────┤
│  MCC HAL (Peripheral Drivers)                   │
│  PWM_HS │ ADC1 │ CAN1 │ CMP1-3 │ SCCP1 │ TMR1   │
└─────────────────────────────────────────────────┘
```

### 1.3 Initialization Sequence

The `main()` function executes this boot sequence:

```c
SYSTEM_Initialize();          // MCC: clock, pins, peripherals
MCC_Custom_User_Config();     // PWM fault modes, ADC filter config
PwrCtrl_Initialize();         // Control loops, PWM defaults, ramps
Fault_Initialize();           // Fault objects with thresholds
SCCP1_Timer_TimeoutCallbackRegister(&ControlLoop_Interrupt_CallBack);
OS_Init();                    // Scheduler, watchdog, timers
App_PBV_DAB_Init();           // CAN/UART communication setup
Dev_LED_Initialize();
Dev_Fan_Initialize();
Dev_Temp_Initialize();
OS_Scheduler_RunForever();    // Infinite main loop (never returns)
```

---

## 2. State Machine

### 2.1 States

The power control state machine runs every **100 µs** from `Tasks_Realtime_100us()`. It manages 5 states:

```
  ┌────────────────┐
  │   INITIALIZE   │◄──── Power-on / fault recovery / disable
  │ (PCS_INIT)     │
  └───────┬────────┘
          │ Current sensor calibration done
          ▼
  ┌────────────────┐
  │ FAULT_DETECTION│◄──── Fault detected (from any state)
  │ (Wait if fault)│
  └───────┬────────┘
          │ No faults active
          ▼
  ┌────────────────┐
  │    STANDBY     │◄──── PWM disabled, waiting for Enable
  │ (PCS_STANDBY)  │
  └───────┬────────┘
          │ Enable=1 (from PBV GUI or CAN)
          ▼
  ┌────────────────┐
  │  SOFT_START    │     V/I/P ramps run concurrently
  │ (Ramp refs up) │     PWM enabled, phase increasing
  └───────┬────────┘
          │ All 3 ramps complete
          ▼
  ┌────────────────────┐
  │ UP_AND_RUNNING     │  Steady-state regulation
  │ (PCS_ONLINE)       │  Re-enters SOFT_START if ref changes
  └────────────────────┘
```

### 2.2 State Definitions

```c
enum PWR_CTRL_STATES_e {
    PWRCTRL_STATE_INITIALIZE,      // 0: Init peripherals, calibrate
    PWRCTRL_STATE_FAULT_DETECTION, // 1: Hold until faults cleared
    PWRCTRL_STATE_STANDBY,         // 2: Idle, PWM off
    PWRCTRL_STATE_SOFT_START,      // 3: Ramp V/I/P references
    PWRCTRL_STATE_ONLINE           // 4: Steady-state regulation
};
```

### 2.3 State Handlers

| State | Entry Condition | Action | Exit Condition |
|-------|----------------|--------|----------------|
| **INITIALIZE** | Power-on or disable command | `PwrCtrl_Initialize()`, disable PWM, calibrate current sensor offset | Calibration complete → FAULT_DETECTION |
| **FAULT_DETECTION** | Fault detected from any state | Wait for `FaultDetected == 0` | Faults cleared → STANDBY |
| **STANDBY** | Faults clear | Monitor for `Enable` command; respond to faults | `Enable=1` → SOFT_START; fault → FAULT_DETECTION |
| **SOFT_START** | Enable asserted | Run 3 concurrent reference ramps (V, I, P); PWM active | All ramps complete → ONLINE; fault or disable → exit |
| **ONLINE** | All ramps reached target | Maintain regulation; monitor for reference changes | New reference → SOFT_START; disable → INITIALIZE; fault → FAULT_DETECTION |

### 2.4 Power Direction

The firmware supports bidirectional power flow via the `PowerDirection` enum:

```c
enum PWR_CTRL_CHARGE_STATE_e {
    PWR_CTRL_STOP,          // No power transfer
    PWR_CTRL_CHARGING,      // Primary → Secondary (forward)
    PWR_CTRL_DISCHARGING    // Secondary → Primary (reverse)
};
```

Direction change requires stopping the converter first. The `PwrCtrl_SetEnable()` API forces a STOP before switching direction, then re-enables. When direction changes, PWM H/L output swapping is reconfigured via `PwrCtrl_PWM_DAB_DirectionSpecificSwapCfg()`.

---

## 3. Control Loop Architecture

### 3.1 ISR Timing

The control loop ISR fires at **~100 kHz** (SCCP1 timer callback). The ISR structure in `ControlLoop_Interrupt_CallBack()`:

```c
void ControlLoop_Interrupt_CallBack(void) {
    GPIO_1_SetHigh();                    // Debug: ISR entry

    PwrCtrl_UpdateADConverterData();     // Read all ADC channels
    Fault_Execute();                     // Check fault thresholds
    PwrCtrl_10KHzVPLoopPrepareData();    // V/P loop data prep (÷10)

    PwrCtrl_ControlLoopExecute();        // Run compensators
    PwrCtrl_PrimToSecPHDegree();         // Phase → degrees conversion
    PwrCtrl_DeadTimeAdjust();            // Adaptive dead time

    if (dab.Status.bits.Running == 0)
        dab.Pwm.ControlPhase = 0;        // Zero phase when stopped

    PwrCtrl_PWM_Update(&dab);           // Write to PWM registers
    ADC1_SoftwareTriggerEnable();        // Trigger next ADC conversion
    GPIO_1_SetLow();                     // Debug: ISR exit
}
```

### 3.2 Triple-Loop Cascaded Architecture

The control uses **three cascaded loops**: voltage, power, and current. The voltage and power loops run at **10 kHz** (interleaved, ÷5 divider from 100 kHz ISR). The inner current loop runs at the full **100 kHz** ISR rate.

```
                  10 kHz                  10 kHz                 100 kHz
  ┌────────┐    ┌───────────┐    ┌────────────┐    ┌───────────────┐
  │ V_ref  ├───►│  Voltage  │    │   Power    │    │   Current     │
  │        │    │ 2P2Z+AGC  ├─┐  │   2P2Z     ├─┐  │   2P2Z        │
  └────────┘    └───────────┘ │  └────────────┘ │  │               │
                              │                 │  │ IRef = IRef ×  │
  ┌────────┐                  └───►  Multiply  ◄┘  │   VOut × POut │
  │ I_ref  ├──────────────────────►             ├──►│               ├──► Phase
  └────────┘                       (Cascaded    │  │ Output clamp  │    Shift
                                    mixing)     │  │ → ControlPhase│
  ┌────────┐    ┌────────────┐                  │  └───────────────┘
  │ P_ref  ├───►│  Power     ├──────────────────┘
  │        │    │  2P2Z      │
  └────────┘    └────────────┘
```

**Cascade mixing equation (in current loop):**

```c
// ILoopRef is modulated by V-loop and P-loop outputs
long int ILoopRef_temp = (long int)dab.Properties.IReference;
ILoopRef_temp = ILoopRef_temp * dab.VLoop.Output;       // V-loop scales I
ILoopRef_temp = ILoopRef_temp >> 15;                     // Q15 normalize
ILoopRef_temp = ILoopRef_temp * dab.PLoop.Output;       // P-loop scales I
ILoopRef_temp = ILoopRef_temp >> 15;                     // Q15 normalize
IMC_2p2z.controlReference = (int16_t)ILoopRef_temp;
```

### 3.3 Compensator Type: 2P2Z (Type III)

All three loops use **2-pole 2-zero** digital compensators generated by Microchip's Digital Compensator Design Tool (DCDT). The compensator structures are:

```c
typedef struct {
    int16_t* aCoefficients;      // A-coefficients (poles) in X-memory
    int16_t* bCoefficients;      // B-coefficients (zeros) in X-memory
    int16_t* controlHistory;     // Controller output history in Y-memory
    int16_t* errorHistory;       // Error input history in Y-memory
    int16_t  preShift;           // Pre-scaling shift
    int16_t  postShift;          // Post-scaling shift
    int16_t  postScaler;         // Post-scaling multiplier
    int16_t  minOutput;          // Output lower clamp (typically 0)
    int16_t  maxOutput;          // Output upper clamp (typically 0x7FFF)
    int16_t* KfactorCoeffsB;     // AGC gain adjustment coefficients
    int16_t  controlReference;   // Setpoint reference
    int16_t  controlOutput;      // Current output value
} SMPS_2P2Z_T;
```

The update function is implemented in **DSP assembly** (`smps_2p2z_dspic.s`) for maximum throughput, using the dsPIC's MAC (multiply-accumulate) instructions.

### 3.4 Six Compensator Instances

The firmware maintains **6 compensator objects** -- 3 for forward mode, 3 for reverse:

| Compensator | Direction | Loop | DCDT Profile | Fs |
|---|---|---|---|---|
| `VMC_2p2z` | Forward | Voltage | dab_psvo | 10 kHz |
| `IMC_2p2z` | Forward | Current | dab_psio | 100 kHz |
| `PMC_2p2z` | Forward | Power | dab_pspo | 10 kHz |
| `VMC_2p2z_Rev` | Reverse | Voltage | dab_spvo | 10 kHz |
| `IMC_2p2z_Rev` | Reverse | Current | dab_spio | 100 kHz |
| `PMC_2p2z_Rev` | Reverse | Power | dab_sppo | 10 kHz |

The DCDT generates the compensator coefficients as header-file macros with pre-computed `A1, A2, B0, B1, B2` values. Example from `dab_psio_dcdt.h`:

| Coefficient | Purpose | Example Value |
|---|---|---|
| A1 | 1st pole | 0x7FFC |
| A2 | 2nd pole | 0xCC7E |
| B0 | DC zero | 0x1A26 |
| B1 | 1st zero | 0x1AA1 |
| B2 | 2nd zero | 0x007B |
| Postscaler | Gain | 0x6B1D |
| Max clamp | Output limit | 0x7FFF |

### 3.5 Adaptive Gain Control (AGC)

The voltage loop uses an AGC mechanism to normalize the plant gain against input voltage variations. This ensures constant loop bandwidth regardless of the operating voltage.

```c
void PwrCtrl_AdaptiveGainUpdate(void) {
    // Normalize gain by primary voltage
    // AGC_VOLTAGE_FACTOR is precomputed: nominal_voltage / ADC_scale
    long int AgcTemp = (long int)AGC_VOLTAGE_FACTOR;
    AgcTemp = __builtin_divsd(AgcTemp, dab.Data.VPriVoltage);
    dab.VLoop.AgcFactor = (int16_t)AgcTemp;
}
```

The AGC factor is applied via the `KfactorCoeffsB` pointer in the `SMPS_2P2Z_T` structure. The extended `XFT_SMPS_Controller2P2ZUpdate()` assembly function multiplies the B-coefficients by the AGC factor before computing the compensator output.

### 3.6 Phase-Shift Output Mapping

The current loop output (0 to 0x7FFF) is mapped to the PWM phase-shift register:

```c
// Map current loop output → ControlPhase (PWM ticks)
dab.Pwm.ControlPhase = (uint16_t)(
    ((uint32_t)dab.Pwm.ControlDutyCycle * (uint32_t)dab.ILoop.Output) >> 15
) + MIN_PHASE_SHIFTED_PULSE;
```

Where `MIN_PHASE_SHIFTED_PULSE = 1200` ticks (300 ns at 250 ps resolution) ensures minimum on-time for ZVS.

### 3.7 Voltage/Power Loop Interleaving

The V and P loops share a 10 kHz execution slot, alternating on odd/even divider ticks:

```c
static uint16_t VPLoopDivider = 0;
if (++VPLoopDivider >= VPLOOP_ILOOP_EXE_RATIO) {  // ÷5 → 20 kHz
    VPLoopDivider = 0;
    VPLoopToggle ^= 1;
    if (VPLoopToggle) {
        dab.VLoop.Enable = true;   // VLoop runs this tick (10 kHz)
        dab.PLoop.Enable = false;
    } else {
        dab.VLoop.Enable = false;
        dab.PLoop.Enable = true;   // PLoop runs this tick (10 kHz)
    }
    // Update AGC, compute secondary power
}
```

---

## 4. PWM Configuration

### 4.1 PWM Generators

The DAB uses **4 PWM generators** in the HS-PWM module:

| Generator | Function | Outputs |
|---|---|---|
| `PWM_PRI_1` | Primary bridge leg 1 | PWMxH (high-side), PWMxL (low-side) |
| `PWM_PRI_2` | Primary bridge leg 2 | PWMxH, PWMxL |
| `PWM_SEC_1` | Secondary bridge leg 1 | PWMxH, PWMxL |
| `PWM_SEC_2` | Secondary bridge leg 2 | PWMxH, PWMxL |

All 4 generators operate in **complementary mode** with independent dead-time for high and low transitions.

### 4.2 Cascaded PWM Triggering

The PWM generators use a **cascaded retrigger scheme** where `PWM_SEC_2` is the timing master. The `TriggerC` (TRGC) compare value controls the **phase delay** between primary and secondary bridges:

```
PWM_PRI_1 ──TrigC──► PWM_SEC_1 (primary-to-secondary phase)
PWM_PRI_2 ──TrigC──► (same phase offset)
PWM_SEC_1 ──TrigC──► (primary leg delay for 180° within bridge)
```

All generators are set to **retriggerable mode** so the cascaded timing chain self-synchronizes each cycle.

### 4.3 Phase-Shift Distribution

The `PwrCtrl_PWM_Update()` function distributes the `ControlPhase` to all four PWM generators:

```c
// Period must be 8-tick aligned (250ps × 8 = 2ns resolution)
pcInstance->Pwm.ControlPeriod &= ~0x7;
pcInstance->Pwm.ControlDutyCycle = pcInstance->Pwm.ControlPeriod >> 1;  // 50%

// Phase is clamped to half-period maximum
if (ControlPhase > ControlDutyCycle)
    ControlPhase = ControlDutyCycle;

// Direction-specific phase distribution
if (CHARGING) {
    PrimarySecondaryPhase = ControlPhase >> 1;
    PrimaryPhaseDelay = ControlPhase >> 1;
} else if (DISCHARGING) {
    PrimarySecondaryPhase = DutyCycle - (ControlPhase >> 1);
    PrimaryPhaseDelay = 3 * (ControlPhase >> 1);
}
```

Key timing constraints:
- **Period alignment:** 8-tick boundary (2 ns granularity)
- **Minimum dead time:** 600 ticks (150 ns) — configurable
- **Maximum dead time:** 2000 ticks (500 ns)
- **Minimum phase pulse:** 1200 ticks (300 ns) — prevents narrow pulses that lose ZVS

### 4.4 Adaptive Dead Time

Dead time is adjusted based on the phase angle to optimize ZVS margin vs. effective duty cycle:

| Phase Angle (degrees) | Dead Time (ns) | Ticks (250 ps) | Rationale |
|---|---|---|---|
| < 29° | 500 | 2000 | Low current → need more time for Coss charge |
| 33° – 80° | 375 | 1500 | Moderate current → balanced |
| 80.5° – 87.5° | 175 | 700 | High current → fast Coss discharge |
| > 88° | 150 | 600 | Maximum current → minimum dead time |

### 4.5 PWM Fault Configuration

Hardware faults are configured as **latched, immediate-termination**:

```c
// Fault acceptance: latched (stays until software clears)
PWM_PCI_Fault_AcceptanceCriteria(PWM_PRI_1, PWM_PCI_ACCEPT_LATCHED);

// Fault termination: immediate (not end-of-period)
PWM_PCI_Fault_TimetoTerminateAfterEvent(PWM_PRI_1,
    PWM_PCI_TERMTIME_AFTER_EVENT_IMMEDIATE);

// Fault data mode: drive PWMxL low (safe state)
PWM_Fault_DataMode(PWM_PRI_1, PWM_FAULT_EVENT_PWML);
```

### 4.6 PWM Enable/Disable

PWM output is gated via **override registers**, not by stopping the PWM module:

```c
// Disable: force outputs low via override
PWM_OverrideHighEnable(PWM_PRI_1);  // Force PWMxH low
PWM_OverrideLowEnable(PWM_PRI_1);   // Force PWMxL low

// Enable: release overrides, let PWM generator drive outputs
PWM_OverrideHighDisable(PWM_PRI_1);
PWM_OverrideLowDisable(PWM_PRI_1);

PWM_SoftwareUpdateRequest(PWM_SEC_2);  // Sync all updates atomically
```

The `PWM_SoftwareUpdateRequest(PWM_SEC_2)` call triggers an atomic update of all period/duty/phase/dead-time registers across all 4 generators simultaneously, preventing glitches.

### 4.7 Direction-Specific PWM Swap

For reverse (discharging) mode, the firmware swaps PWMxH and PWMxL on specific legs to reverse the effective phase relationship:

| Generator | Charging | Discharging |
|---|---|---|
| PWM_PRI_1 | Normal | Normal |
| PWM_PRI_2 | Normal | **Swapped** |
| PWM_SEC_1 | Normal | **Swapped** |
| PWM_SEC_2 | Normal | Normal |

---

## 5. ADC Configuration

### 5.1 Channel Assignments

| ADC Channel | Signal | Type | Purpose |
|---|---|---|---|
| AN0 | ISEC_CT | Dedicated | Secondary CT current (instantaneous) |
| AN1 | ISEC_AVG | Dedicated | Secondary average current (filtered) |
| AN2 | VSEC | Shared | Secondary voltage |
| AN7 | IPRI_CT | Shared | Primary CT current (instantaneous) |
| AN10 | VPRI | Shared | Primary voltage |
| AN14 | TEMP | Shared | Board temperature (NTC) |
| AN19 | VRAIL_5V | Shared | 5 V auxiliary rail monitor |

### 5.2 Hardware Oversampling

Two ADC digital filters provide hardware-averaged voltage readings:

```c
// Filter 0: Primary voltage, 4× oversampling
ADC_Filter_Mode(0, ADC_FILTER_MODE_AVERAGING);
ADC_Filter_Averaging(0, ADC_FILTER_OVRSAM_AVG_4x);
ADC_Filter_Input(0, ADC_CHANNEL_VPRI);

// Filter 1: Secondary voltage, 4× oversampling
ADC_Filter_Mode(1, ADC_FILTER_MODE_AVERAGING);
ADC_Filter_Averaging(1, ADC_FILTER_OVRSAM_AVG_4x);
ADC_Filter_Input(1, ADC_CHANNEL_VSEC);
```

### 5.3 Software Averaging

Additional software averaging is performed in the ISR for current measurements:

```c
uint16_t PwrCtrl_UpdateAverage(AVERAGING_t* data, uint16_t sample) {
    data->Accumulator += sample;
    if (++data->Counter >= data->AveragingCount) {
        data->AverageValue = __builtin_divud(data->Accumulator, data->Counter);
        data->Accumulator = 0;
        data->Counter = 0;
    }
    return data->AverageValue;
}
```

### 5.4 Sensor Scaling Constants

From `hardware.h`:

| Sensor | Gain | Offset | Notes |
|---|---|---|---|
| VPRI | 3.600 mV/V | 0 or 3.318 V (optocoupler) | Resistive divider; polarity-selectable |
| VSEC | 3.18 mV/V | 0 V | Direct resistive divider |
| IPRI_CT | 82.5 mV/A | 0 V | Current transformer sense |
| ISEC_CT | 66.0 mV/A | 0 V | Current transformer sense |
| ISEC_AVG | 25.0 mV/A | 1.65 V (bipolar center) | Average current sensor |
| TEMP | Gain: -0.029 | Offset: 115 | NTC linearized |
| VRAIL_5V | 0.5 V/V | 0 V | Resistive divider |

### 5.5 Current Sensor Calibration

On initialization (and before each enable), the firmware calibrates the secondary current sensor offset:

```c
Dev_CurrentSensorOffsetCal();   // Measures ISEC_AVG with no load
dab.Data.ISecSensorOffset = Dev_CurrentSensor_Get_Offset();
```

This offset is subtracted from every ISEC_AVG reading during operation to eliminate any DC bias in the analog front-end.

---

## 6. Soft-Start / Ramp Generator

### 6.1 Ramp Mechanism

The ramp generator is a generic, reusable structure:

```c
typedef struct {
    uint16_t  Counter;           // Delay counter
    uint16_t  Delay;             // Ticks between steps
    uint16_t  StepSize;          // Increment per step
    uint16_t* ptrReference;      // Pointer to current value
    uint16_t* ptrReferenceTarget;// Pointer to target value
    bool      RampComplete;      // Set when target reached
} START_UP_RAMP_t;
```

The ramp function executes every 100 µs and is bidirectional (ramps up or down):

```c
bool PwrCtrl_RampReference(START_UP_RAMP_t* rampUp) {
    if (++rampUp->Counter > rampUp->Delay) {
        rampUp->Counter = 0;
        if (*ptrReference == *ptrReferenceTarget)
            rampUp->RampComplete = true;
        else if (*ptrReference + StepSize < *ptrReferenceTarget)
            *ptrReference += StepSize;
        else if (*ptrReference - StepSize > *ptrReferenceTarget)
            *ptrReference -= StepSize;
        else
            *ptrReference = *ptrReferenceTarget;  // Snap to target
    }
}
```

### 6.2 Three Concurrent Ramps

During SOFT_START, three ramps execute simultaneously:

| Ramp | Target | Step Size | Delay | Effective Rate |
|---|---|---|---|---|
| **Voltage** | VSecReference or VPriReference | 1 LSB | 20 (2 ms) | ~500 LSB/s |
| **Current** | IReference | 1 LSB | 60 (6 ms) | ~167 LSB/s |
| **Power** | PwrReference | 1 LSB | 4 (400 µs) | ~2500 LSB/s |

The state machine transitions to ONLINE only when **all three ramps** have reached their targets.

### 6.3 Open-Loop Mode Ramps

When `OPEN_LOOP_PBV == true`, the ramp pointers are redirected to PWM period and phase registers instead of control references, allowing direct open-loop period/phase-shift ramping from the PBV GUI for testing.

---

## 7. Fault System

### 7.1 Fault Object Model

Each fault is a counter-based detector:

```c
typedef struct {
    uint16_t* SourcePtr;       // ADC data pointer
    uint16_t  Threshold;       // Trip level
    uint16_t  Counter;         // Fault event counter
    uint16_t  CounterLimit;    // Trip count (debounce)
    uint16_t  RecoveryCounter; // Recovery counter
    uint16_t  RecoveryLimit;   // Recovery count
    bool      FaultActive;     // Latched fault flag
    bool      Detected;        // Raw comparison result
} FAULT_OBJ_T;
```

### 7.2 Registered Faults

| Fault | Type | Threshold | Source | Rate |
|---|---|---|---|---|
| **IPRI OCP** | Over-current | 39 A equivalent | IPRI_CT ADC | 100 kHz |
| **ISEC OCP** | Over-current | 49 A equivalent | ISEC_CT ADC | 100 kHz |
| **VPRI OVP** | Over-voltage | 700 V equivalent | VPRI ADC | 100 kHz |
| **VPRI UVP** | Under-voltage | Configurable | VPRI ADC | 100 kHz |
| **VSEC OVP** | Over-voltage | 500 V equivalent | VSEC ADC | 100 kHz |
| **VSEC UVP** | Under-voltage | Configurable | VSEC ADC | 100 kHz |
| **VRAIL_5V UV** | Under-voltage | Below 4.5 V equivalent | VRAIL_5V ADC | 100 kHz |
| **OTP** | Over-temperature | 80°C trigger / 70°C clear | NTC ADC | 10 Hz |
| **HW CMP1** | Comparator | Hardware-set threshold | Analog comparator | Immediate |
| **HW CMP3** | Comparator | Hardware-set threshold | Analog comparator | Immediate |
| **Load Disconnect** | Reverse current | Isec sign change | Software check | 100 kHz |

### 7.3 Fault Handler Action

When any fault triggers:

```c
void Fault_Handler(void) {
    FAULT_PIN_SetLow();              // Drive external FAULT line low
    PwrCtrl_PWM_Disable();           // Force all PWM outputs low
    dab.Status.bits.FaultActive = 1;
    dab.Status.bits.Running = 0;
    dab.Properties.Enable = 0;       // Require explicit re-enable
}
```

Hardware comparator faults (CMP1, CMP3) provide sub-microsecond response via the PCI fault input to the HS-PWM module (see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/09-Protection and Safety]] for the hardware fault chain).

### 7.4 Fault Recovery

Fault recovery is **not automatic**. After `Fault_Reset()` clears all flags and the FAULT pin, the system re-enters STANDBY and waits for a new Enable command from the host.

---

## 8. Scheduler Architecture

### 8.1 Dual Timer Design

| Timer | Function | Rate | Priority |
|---|---|---|---|
| **SCCP1** | Control loop ISR | ~100 kHz | High (real-time control) |
| **TMR1** | OS scheduler tick | 100 µs (PR1=9999 @ 100 MHz) | Lower (state machine, comms) |

### 8.2 Task Dispatch Table

| Rate | Tasks | Purpose |
|---|---|---|
| **100 kHz** | `ControlLoop_Interrupt_CallBack()` | ADC, fault check, compensators, PWM update |
| **100 µs** | `PwrCtrl_Execute()` (state machine) | Power control FSM |
| **100 µs** | `App_PBV_Task_100us()` | CAN/UART communication polling |
| **10 ms** | `App_PBV_Task_10ms()`, `App_PBV_DAB_Task_10ms()` | PBV GUI data update |
| **100 ms** | `Dev_LED_Task_100ms()`, `Dev_Fan_Task_100ms()`, `Dev_Temp_Task_100ms()`, `Fault_Execute_100ms()` | Housekeeping, thermal monitoring |
| **1 s** | `App_PBV_DAB_Task_1s()`, `Dev_Fan_Task_1s()` | Slow telemetry, fan speed update |

### 8.3 Cascaded Counter Scheme

The 100 µs TMR1 ISR uses nested counters to derive slower rates:

```c
// In TMR1 ISR (100 µs):
Tasks_Realtime_100us();          // Every tick
if (++counter_1ms >= 10) {       // ÷10 → 1 ms
    counter_1ms = 0;
    Tasks_Realtime_1ms();
}

// In main loop:
if (flag_100us) {
    Tasks_100us();
    if (++counter_10ms >= 100) {   // ÷100 → 10 ms
        counter_10ms = 0;
        Tasks_10ms();
        if (++counter_100ms >= 10) { Tasks_100ms(); ... }
    }
}
```

---

## 9. Central Data Structure

All converter state is held in a single global instance:

```c
POWER_CONTROL_t dab;   // Single DAB converter instance
```

### 9.1 Structure Map

```c
struct POWER_CONTROL_s {
    STATUS_FLAGS_t      Status;          // Running, FaultActive
    PWR_CTRL_STATE_t    State;           // Current FSM state
    PWR_CTRL_PROPERTIES_t Properties;    // VPriRef, VSecRef, IRef, PwrRef, Enable
    SWITCH_NODE_t       Pwm;             // Period, DutyCycle, Phase, DeadTime
    FEEDBACK_SETTINGS_t Data;            // All ADC readings
    FAULT_SETTINGS_t    Fault;           // Fault objects and FaultDetected flag
    START_UP_RAMP_t     VRamp;           // Voltage ramp state
    START_UP_RAMP_t     IRamp;           // Current ramp state
    START_UP_RAMP_t     PRamp;           // Power ramp state
    CONTROLLER_t        ILoop;           // Current compensator I/O
    CONTROLLER_t        VLoop;           // Voltage compensator I/O
    CONTROLLER_t        PLoop;           // Power compensator I/O
    PWR_CTRL_CHARGE_STATE_t PowerDirection;  // STOP / CHARGING / DISCHARGING
};
```

### 9.2 Controller Sub-Structure

```c
struct CONTROLLER_s {
    int16_t  Reference;   // Loop setpoint (modified by ramp)
    uint16_t Feedback;    // ADC feedback value
    uint16_t Output;      // Compensator output (0–0x7FFF)
    int16_t  AgcFactor;   // Adaptive gain (0x7FFF = unity)
    bool     Enable;      // Loop active flag
};
```

---

## 10. Key Design Macros

### 10.1 PWM Timing (from `macros.h`)

```c
#define PWM_CLOCK_FREQUENCY        4.0e9    // 250 ps resolution
#define MAX_PWM_PERIOD             (PWM_CLOCK / MIN_FREQ)  // ~15384 @ 65 kHz
#define MIN_PWM_PERIOD             (PWM_CLOCK / MAX_FREQ)  // ~5882 @ 170 kHz
#define MIN_PWM_DEAD_TIME          600      // 150 ns / 250 ps
#define MAX_PWM_DEAD_TIME          2000     // 500 ns / 250 ps
#define MIN_PHASE_SHIFTED_PULSE    1200     // 300 ns / 250 ps
```

### 10.2 Operating Limits (from `config.h`)

```c
#define MAXIMUM_SWITCHING_FREQUENCY  170000  // Hz
#define MINIMUM_SWITCHING_FREQUENCY  65000   // Hz
#define MINIMUM_DEADTIME             150e-9  // s
#define MAXIMUM_DEADTIME             500e-9  // s
#define PRI_TO_SEC_PHASE_DEGREES_LIMIT  90   // degrees max
#define VPLOOP_ILOOP_EXE_RATIO       5      // V/P loop divider
```

### 10.3 Fault Thresholds (from `config.h`)

```c
#define IPRI_OC_THRESHOLD    39   // A (primary overcurrent)
#define ISEC_OC_THRESHOLD    49   // A (secondary overcurrent)
#define VPRI_OV_THRESHOLD    700  // V (primary overvoltage, for 400V system)
#define VSEC_OV_THRESHOLD    500  // V (secondary overvoltage, for 400V system)
#define OTP_TRIGGER_TEMP     80   // °C
#define OTP_CLEAR_TEMP       70   // °C
```

---

## 11. Adaptation Notes for PDU-Micro Firmware

### 11.1 What Transfers Directly

| Reference Design Pattern | PDU-Micro Applicability |
|---|---|
| State machine (5 states) | Adopt as-is for each DAB phase; wrap in master FSM |
| POWER_CONTROL_t data structure | Instantiate 3× (`dab_a`, `dab_b`, `dab_c`) |
| 2P2Z compensator with DCDT | Re-tune coefficients for our L/C/plant; same assembly |
| Ramp generator | Reuse directly; adjust step/delay for 30 kW ramp rate |
| Fault object model | Extend with per-phase isolation; add CAN fault reporting |
| PWM override enable/disable | Same pattern on dsPIC33CH HS-PWM |
| Adaptive dead time | Retune angle breakpoints for MSC080SMA120B Coss |

### 11.2 What Needs Modification

| Aspect | Reference Design | PDU-Micro Requirement |
|---|---|---|
| **Core architecture** | Single-core dsPIC33CK | Dual-core dsPIC33CH: slave=DAB ISR, master=FSM+CAN |
| **Phase count** | Single phase | 3-phase interleaved (120° offset) |
| **PWM generators** | 4 (PRI_1, PRI_2, SEC_1, SEC_2) | 12 (4 per phase × 3 phases), mapped to PG1–PG8 + GPIO-based secondary |
| **ADC channels** | 7 channels, single converter | Per-phase current sensing × 3; slave core dedicated ADC |
| **Communication** | PBV GUI (debug tool) | CAN-FD master protocol for 5-module stacking |
| **Direction swap** | Software PWM swap per bridge | Same pattern × 3 phases; coordinated direction change |
| **Fault handler** | Single FAULT pin | Per-phase fault isolation + system-level FAULT |
| **Compensator coefficients** | Tuned for 11 kW, single transformer | Retune for 10 kW per phase, PDU transformer parameters |
| **AGC** | Normalize by VPRI | Normalize by VPRI + per-phase ISEC balance |
| **Current sharing** | N/A | Add inter-phase current balancing loop on master core |

### 11.3 Dual-Core Resource Mapping

```
┌────────────────────────────┐  ┌────────────────────────────┐
│     SLAVE CORE (PFC)       │  │     MASTER CORE (DAB+SYS)  │
│ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─  │  │ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─  │
│ Vienna PFC control ISR     │  │ 3× DAB control ISR (100kHz)│
│ PFC ADC (dedicated)        │  │ DAB ADC channels (shared)  │
│ PFC PWM (PG5-PG8)          │  │ DAB PWM (PG1-PG4)          │
│ PFC fault monitoring       │  │ State machine (100 µs)     │
│                            │  │ Fault manager              │
│                            │  │ CAN-FD master protocol     │
│                            │  │ Current sharing balance    │
│                            │  │ Thermal derating           │
└────────────────────────────┘  └────────────────────────────┘
         ▲                                  ▲
         └──── MSI mailbox (DC bus V, status) ─┘
```

### 11.4 Firmware Porting Checklist

- [ ] Create `POWER_CONTROL_t dab[3]` array for 3-phase operation
- [ ] Map 12 PWM generators to PG1–PG4 (phase A), PG5–PG8 used by PFC → need external GPIO bridge for secondary-side PWM or restructure PG allocation
- [ ] Port 100 kHz ISR to master core with 3-phase round-robin or parallel execution
- [ ] Implement 120° interleaving offset in PWM trigger chain
- [ ] Add CAN-FD stacking protocol (replace PBV comms layer)
- [ ] Retune DCDT compensator coefficients for PDU-specific Ls, transformer, and plant
- [ ] Add current-sharing PI loop across phases (10 kHz rate on master core)
- [ ] Integrate with Vienna PFC slave core via MSI mailbox for DC bus voltage handoff
- [ ] Extend fault system with per-phase fault isolation and CAN fault reporting

---

## 12. Communication Interface (PBV)

The firmware exposes setpoints and telemetry via CAN-FD (or UART fallback) for Microchip's Power Board Visualizer GUI tool:

### 12.1 Setter API

| Function | Parameter | Effect |
|---|---|---|
| `PwrCtrl_SetVSecReference()` | Secondary voltage setpoint | Updates `Properties.VSecReference` |
| `PwrCtrl_SetVPriReference()` | Primary voltage setpoint | Updates `Properties.VPriReference` |
| `PwrCtrl_SetIReference()` | Current limit | Updates `Properties.IReference` |
| `PwrCtrl_SetPwrReference()` | Power limit | Updates `Properties.PwrReference` |
| `PwrCtrl_SetEnable()` | Start/stop + direction | Handles direction change sequence |
| `PwrCtrl_SetPeriodTarget()` | Switching period (open-loop) | Updates `Pwm.PBVPeriodTarget` |
| `PwrCtrl_SetPhaseTarget()` | Phase shift (open-loop) | Updates `Pwm.PBVControlPhaseTarget` |

### 12.2 Telemetry Getters

All ADC readings, averaged values, control loop outputs, state, fault status, and phase angle in degrees×10 are readable through getter functions.

---

## References

- [GitHub: dspic33ck-power-dcdc-dual-active-bridge-development-platform](https://github.com/microchip-pic-avr-examples/dspic33ck-power-dcdc-dual-active-bridge-development-platform)
- [GitHub: dspic33ck-power-pwm-phase-shift](https://github.com/microchip-pic-avr-examples/dspic33ck-power-pwm-phase-shift) — PWM phase-shift configuration example
- [GitHub: 11kw-three-phase-pfc-demonstration-application](https://github.com/microchip-pic-avr-examples/11kw-three-phase-pfc-demonstration-application) — Companion PFC reference
- [11kW DAB User Guide (DS70005603, PDF)](https://ww1.microchip.com/downloads/aemDocuments/documents/MCU16/ProductDocuments/UserGuides/11kW-dsPIC33-DAB-Demonstration-Application-User-Guide-DS70005603.pdf)
- [11kW DAB Product Page](https://www.microchip.com/en-us/tools-resources/reference-designs/11-kw-dual-active-bridge-dc-dc-demonstration-application)
- [dsPIC33CK256MP508 Data Sheet (DS70005349)](https://www.microchip.com/70005349)
- Microchip Application Note: "Digital Compensator Design Tool" (DCDT)

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial draft — full firmware architecture from source code analysis |
