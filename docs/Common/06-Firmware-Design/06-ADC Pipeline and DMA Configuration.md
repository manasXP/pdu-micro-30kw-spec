---
tags: [PDU, firmware, ADC, DMA, dsPIC33AK, dsPIC33CK, DAB, 3-leg-interleave]
created: 2026-02-23
updated: 2026-04-22
status: stale — superseded by Rev 1.0 firmware architecture
---

# 06 – ADC Pipeline and DMA Configuration

> [!warning] Rev 1.1 — Content Stale
> Rev 1.0/1.1 DAB migration adds ADC channels across all 3 DC-DC leg MCUs (Rev 1.1 retires per-leg primary-aux MCUs):
> - **Per-leg dsPIC33CK (secondary-side)**: I_P (primary CT via burden + bridge rect), I_S (secondary CT same path), V_OUT (resistive divider), I_OUT (MCR1101-50-3 AMR), T_HS (RTD/NTC). **5 local ADC channels per leg.** V_BUS consumed from intra-module CAN-FD (supervisor relays PFC's 1 kHz V_BUS broadcast) — not a local ADC channel in Rev 1.1.
> - **Supervisor dsPIC33CK**: aggregates per-leg telemetry via CAN-FD; no fast ADC load. Relays V_BUS from PFC to each leg. Optional V_OUT/I_OUT aggregate sense for cross-check.
> - DMA: per-leg dsPIC33CK uses PWM-triggered ADC accumulation mode (identical across all 3 legs — same firmware image).
>
> Full refresh in EP-03. Authoritative: DS70005603A §4.1-4.3 + [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] §4.1 and §4.3 (Rev 1.1 V_BUS source).

> [!note] Scope
> This document covers **dual-PIM ADC architecture, PWM-triggered sampling, DMA buffer layout, hardware oversampling (accumulation mode), software filter chains, trigger routing, and inter-PIM data sharing** for the dsPIC33CH512MP506. Each PIM (PFC and DAB) contains its own dual-core dsPIC33CH with independent ADC modules. For the ADC signal list, channel allocation, and sampling rate requirements, see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] §2. For the dual-core partitioning rationale, see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] §1.3.

> [!warning] Migration Note
> This is a complete rewrite from the STM32G474RE version. The dsPIC33CH dual-core architecture is fundamentally different: each core has its own dedicated ADC module, there is no injected/regular group distinction, PWM generators provide direct ADC trigger outputs (ADTRGx), and there is no FMAC co-processor. The STM32 ES0430 errata concern is eliminated entirely by the dual-core ADC separation.
>
> **Rev 0.5 update:** The single-controller architecture has been replaced by a dual-PIM design. Each PIM (PFC PIM and DC-DC controller) has its own dsPIC33CH512MP506, with its own master/slave cores, ADC modules, and DMA controllers. Inter-PIM data sharing uses CAN-FD, not MSI.

---

## 1. Dual-PIM ADC Architecture

The PDU uses two independent Power Integrated Modules (PIMs), each containing a dsPIC33CH512MP506 dual-core DSC:

- **PFC PIM** — Vienna rectifier control, all thermal/auxiliary monitoring
- **DC-DC controller** — Single-phase full-bridge DC-DC control (dsPIC33CK256MP506, single-core)

Each dsPIC33CH contains two independent processor cores (master and slave), each with its own dedicated ADC module, DMA controller, and PWM peripherals. Within each PIM, the dual-core MSI mailbox provides intra-chip data sharing. Between PIMs, CAN-FD carries shared measurements (V_bus, V_out, I_out).

### 1.1 PFC PIM ADC Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    PFC PIM — dsPIC33CH512MP506 (#1)                     │
│                                                                         │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                    SLAVE CORE (PFC Fast Loop)                     │  │
│  │                                                                   │  │
│  │  HS-PWM PG1 ADTRG ──→ Slave ADC ──→ I_A, V_A                   │  │
│  │  HS-PWM PG2 ADTRG ──→ Slave ADC ──→ I_B, V_B                   │  │
│  │  HS-PWM PG3 ADTRG ──→ Slave ADC ──→ I_C, V_C, V_bus            │  │
│  │                           │                                       │  │
│  │                           ▼                                       │  │
│  │                    ADCBUFx registers ──→ ISR direct read          │  │
│  │                           │                                       │  │
│  │                           ▼                                       │  │
│  │                    PFC dq-frame control loop (140 kHz)            │  │
│  │                                                                   │  │
│  │  Timer1 (1 kHz) ──→ Slave ADC ──→ V_cap_top, V_cap_bot          │  │
│  │                           │                                       │  │
│  │                           ▼                                       │  │
│  │                    DMA ──→ RAM buffer ──→ background task         │  │
│  │                                                                   │  │
│  │  ═══════════ MSI Mailbox (1 kHz, intra-PIM) ═══════════════      │  │
│  │      V_bus, I_rms, PFC_state → Master Core                       │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                MASTER CORE (Monitor + System)                     │  │
│  │                                                                   │  │
│  │  Timer1 (100 Hz) ──→ Master ADC ──→ T_SiC_PFC, T_SiC_DAB,      │  │
│  │                                      T_magnetics, T_ambient,     │  │
│  │                                      V_aux_12V, V_aux_3V3,      │  │
│  │                                      V_aux_5V, V_24V_bus        │  │
│  │                           │                                       │  │
│  │                           ▼                                       │  │
│  │                    DMA ──→ RAM buffer ──→ thermal derating task   │  │
│  │                                                                   │  │
│  │  CAN-FD TX: V_bus → DC-DC controller                                      │  │
│  │  CAN-FD RX: V_out, I_out ← DC-DC controller                              │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.2 DC-DC Controller ADC Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│             DC-DC Controller — dsPIC33CK256MP506 (single-core)          │
│                                                                         │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                    SINGLE CORE (DC-DC Control)                    │  │
│  │                                                                   │  │
│  │  HS-PWM PG1 ADTRG ──→ ADC ──→ I_pri, V_out, I_out               │  │
│  │                           │                                       │  │
│  │                           ▼                                       │  │
│  │                    ADCBUFx registers ──→ ISR direct read          │  │
│  │                           │                                       │  │
│  │                           ▼                                       │  │
│  │                    DC-DC duty-cycle control loop (140 kHz)        │  │
│  │                                                                   │  │
│  │  CAN-FD RX: V_bus ← PFC PIM                                      │  │
│  │  CAN-FD TX: V_out, I_out → PFC PIM                               │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.3 Key Differences from STM32G474

| Aspect | STM32G474RE | dsPIC33CH512MP506 (per PIM) |
|--------|------------|-------------------|
| ADC instances | 5 shared across 1 CPU | 1 per core (2 total, fully isolated) |
| Conversion groups | Injected + Regular per instance | Scan mode with trigger sources (no distinction) |
| Trigger routing | HRTIM ADC trigger events (indirect) | PWM PGx ADTRG output (direct, per generator) |
| DMA buffering | Circular double-buffer (HT+TC) | Auto-reload DMA (simpler configuration) |
| Hardware filter | FMAC co-processor (IIR/FIR) | None — software DSP (single-cycle MAC) |
| Errata risk | ES0430 regular/injected intermix | None — each core owns its ADC exclusively |
| Cross-path data (intra-PIM) | Direct register access (same CPU) | MSI mailbox (inter-core protocol) |
| Cross-path data (inter-PIM) | N/A (single controller) | CAN-FD messages (see §8.5) |

### 1.4 ADC Channel Summary by PIM

| PIM | Core | Channels | Signals | Rate | Method |
|-----|------|----------|---------|------|--------|
| PFC | Slave | AN0–AN6 | I_A/B/C, V_A/B/C, V_bus | 140 kHz | ISR direct read |
| PFC | Slave | AN7–AN8 | V_cap_top, V_cap_bot | 1 kHz | DMA |
| PFC | Master | AN5–AN12 | T_SiC_PFC, T_SiC_DAB, T_mag, T_amb, V_12V, V_3V3, V_5V, V_24V | 100 Hz | DMA |
| DC-DC | Single | AN0–AN2 | I_pri, V_out, I_out | 140 kHz | ISR direct read |

---

## 2. PFC PIM: Slave Core ADC (PFC Signals)

The slave core ADC on the PFC PIM handles all signals required for the Vienna rectifier PFC control loop. The slave core runs the inner current loop at 140 kHz and the bus voltage outer loop at 1 kHz.

### 2.1 PWM-Triggered High-Speed Channels

Each PFC PWM generator (PG1, PG2, PG3) has a dedicated ADC trigger output (`ADTRGx`) that fires at the center of the PWM period. This ensures current sampling occurs at the midpoint of the switching cycle, capturing the average inductor current without switching noise.

**Trigger mechanism:** The PWM module `PGxTRIGA/B/C` register defines the trigger point within the PWM period. Setting `PGxTRIGA = PGxPER / 2` places the trigger at center-of-PWM. The ADC trigger is directly routed — no intermediate "HRTIM trigger event" routing table is needed.

```c
/* PFC PIM — Slave Core — PFC Current Control ISR
 * Triggered by PG1 ADTRG at center-of-PWM (140 kHz)
 * All three PG triggers are phase-aligned, so all channels convert simultaneously
 */
void __attribute__((interrupt, auto_psv)) _ADCAN0Interrupt(void)
{
    IFS5bits.ADCAN0IF = 0;  /* Clear interrupt flag */

    /* Direct register reads from dedicated ADC buffers — ~100 ns total */
    int16_t ia_raw = ADCBUF0;   /* AN0: I_A (phase A current) */
    int16_t ib_raw = ADCBUF1;   /* AN1: I_B (phase B current) */
    int16_t ic_raw = ADCBUF2;   /* AN2: I_C (phase C current) */

    int16_t va_raw = ADCBUF3;   /* AN3: V_A (grid voltage phase A) */
    int16_t vb_raw = ADCBUF4;   /* AN4: V_B (grid voltage phase B) */
    int16_t vc_raw = ADCBUF5;   /* AN5: V_C (grid voltage phase C) */

    int16_t vbus_raw = ADCBUF6; /* AN6: V_DC_bus */

    /* Scale to engineering units */
    float ia   = (float)ia_raw   * ADC_TO_AMPS;
    float ib   = (float)ib_raw   * ADC_TO_AMPS;
    float ic   = (float)ic_raw   * ADC_TO_AMPS;
    float va   = (float)va_raw   * ADC_TO_VGRID;
    float vb   = (float)vb_raw   * ADC_TO_VGRID;
    float vc   = (float)vc_raw   * ADC_TO_VGRID;
    float vbus = (float)vbus_raw * ADC_TO_VBUS;

    /* Clarke → Park → PI → Inverse Park → SVM → PWM update */
    PFC_dq_Control(ia, ib, ic, va, vb, vc, vbus);
}
```

**Why direct register reads (no DMA) for high-speed channels:**
- ISR execution is deterministic (< 3 us at 100 MIPS slave core clock)
- ADCBUFx registers are dedicated per channel — no race condition
- DMA interrupt latency would add unnecessary jitter to the control loop
- This is analogous to the STM32 injected group JDRx read, but simpler (no injected rank indexing)

### 2.2 High-Speed Channel Assignment (PFC PIM — Slave Core)

| ADC Channel (Slave) | Signal | Pin | Trigger Source | Sample Rate |
|---------------------|--------|-----|---------------|-------------|
| AN0 (dedicated S&H) | I_A (phase A current) | RA0 | PG1 ADTRG | 140 kHz |
| AN1 (dedicated S&H) | I_B (phase B current) | RA1 | PG2 ADTRG | 140 kHz |
| AN2 (dedicated S&H) | I_C (phase C current) | RB0 | PG3 ADTRG | 140 kHz |
| AN3 (shared S&H) | V_A (grid voltage) | RB1 | PG1 ADTRG | 140 kHz |
| AN4 (shared S&H) | V_B (grid voltage) | RB2 | PG2 ADTRG | 140 kHz |
| AN5 (shared S&H) | V_C (grid voltage) | RB3 | PG3 ADTRG | 140 kHz |
| AN6 (shared S&H) | V_DC_bus | RC0 | PG3 ADTRG | 140 kHz |

> [!tip] Dedicated vs Shared S&H
> The dsPIC33CH ADC module provides dedicated sample-and-hold circuits for the first few analog inputs (AN0–AN3 typically). Phase currents are assigned to dedicated S&H channels for simultaneous sampling. Grid voltages and bus voltage use the shared S&H, which is acceptable since these signals change slowly relative to the sampling rate.

### 2.3 Timer-Triggered Low-Speed Channels (PFC PIM — Slave Core)

The DC-link capacitor split voltages (V_cap_top and V_cap_bot) are used for capacitor balance monitoring and do not require high-speed sampling. These are triggered by Timer1 on the slave core at 1 kHz.

| ADC Channel (Slave) | Signal | Trigger Source | Sample Rate | Notes |
|---------------------|--------|---------------|-------------|-------|
| AN7 (shared S&H) | V_cap_top | Timer1 (1 kHz) | 1 kHz | DMA to RAM |
| AN8 (shared S&H) | V_cap_bot | Timer1 (1 kHz) | 1 kHz | DMA to RAM |

```c
/* PFC PIM — Slave core Timer1 configuration for low-speed ADC trigger */
void SlaveADC_SlowTrigger_Init(void)
{
    /* Timer1: 1 kHz period from Fp = 100 MHz / 2 = 50 MHz */
    T1CONbits.TON = 0;
    T1CONbits.TCKPS = 0b01;    /* 1:8 prescaler → 6.25 MHz */
    PR1 = 6250 - 1;            /* 6.25 MHz / 6250 = 1 kHz */

    /* ADC trigger on Timer1 period match */
    ADTRIG0Lbits.TRGSRC7 = 0x0C;  /* AN7 trigger = Timer1 period */
    ADTRIG0Lbits.TRGSRC8 = 0x0C;  /* AN8 trigger = Timer1 period */

    T1CONbits.TON = 1;
}
```

---

## 3. PFC PIM: Master Core ADC (Monitoring Signals)

The PFC PIM master core handles **all** slow-speed monitoring channels for the entire PDU — temperatures (PFC and DAB SiC, magnetics, ambient) and auxiliary voltage monitoring. The PFC PIM is the system monitoring hub; the DC-DC controller does not duplicate these channels.

### 3.1 Timer-Triggered Low-Speed Channels (PFC PIM — Master Core)

Temperature NTCs and auxiliary voltage monitoring run at 10–100 Hz, triggered by Timer1 on the master core. These channels use hardware oversampling (16x accumulation) and DMA transfer.

> [!note] No Fast Channels on PFC PIM Master Core
> Unlike the previous single-controller architecture where the master core ran the DC-DC control loop, the PFC PIM master core has **no PWM-triggered high-speed ADC channels**. The DC-DC fast loop now runs on the DC-DC controller (dsPIC33CK256MP506). The PFC PIM master core is dedicated to system monitoring, thermal management, CAN communication, and the application state machine.

| ADC Channel (Master) | Signal | Trigger Source | Sample Rate | Oversample |
|---------------------|--------|---------------|-------------|-----------|
| AN5 (shared S&H) | T_SiC_PFC | Timer1 (100 Hz) | 100 Hz | 16x |
| AN6 (shared S&H) | T_SiC_DAB | Timer1 (100 Hz) | 100 Hz | 16x |
| AN7 (shared S&H) | T_magnetics | Timer1 (100 Hz) | 100 Hz | 16x |
| AN8 (shared S&H) | T_ambient | Timer1 (10 Hz) | 10 Hz | 16x |
| AN9 (shared S&H) | V_aux_12V | Timer1 (100 Hz) | 100 Hz | 16x |
| AN10 (shared S&H) | V_aux_3V3 | Timer1 (100 Hz) | 100 Hz | 16x |
| AN11 (shared S&H) | V_aux_5V | Timer1 (100 Hz) | 100 Hz | 16x |
| AN12 (shared S&H) | V_24V_bus | Timer1 (100 Hz) | 100 Hz | 16x |

> [!tip] T_SiC_DAB NTC Location
> The T_SiC_DAB NTC is physically located on the DAB board heatsink area, but its signal is routed via the harness to the PFC PIM controller for centralized thermal monitoring. This avoids duplicating the thermal management firmware on the DC-DC controller.

```c
/* PFC PIM — Master core Timer1 configuration for slow ADC channels */
void MasterADC_SlowTrigger_Init(void)
{
    T1CONbits.TON = 0;
    T1CONbits.TCKPS = 0b11;    /* 1:256 prescaler */
    PR1 = (uint16_t)((FCY / 256 / 100) - 1);  /* 100 Hz base rate */

    /* Assign Timer1 period match as trigger for slow channels */
    ADTRIG1Lbits.TRGSRC5  = 0x0C;  /* AN5 trigger = Timer1 */
    ADTRIG1Lbits.TRGSRC6  = 0x0C;  /* AN6 trigger = Timer1 */
    ADTRIG1Hbits.TRGSRC7  = 0x0C;  /* AN7 trigger = Timer1 */
    ADTRIG2Lbits.TRGSRC8  = 0x0C;  /* AN8 trigger = Timer1 */
    ADTRIG2Lbits.TRGSRC9  = 0x0C;  /* AN9 trigger = Timer1 */
    ADTRIG2Hbits.TRGSRC10 = 0x0C;  /* AN10 trigger = Timer1 */
    ADTRIG2Hbits.TRGSRC11 = 0x0C;  /* AN11 trigger = Timer1 */
    ADTRIG3Lbits.TRGSRC12 = 0x0C;  /* AN12 trigger = Timer1 */

    T1CONbits.TON = 1;
}
```

### 3.2 Auxiliary Rail Voltage Thresholds

The three logic-domain rails (+3.3V, +5V, +12V) and the 24V DC bus are monitored via resistor dividers on the PFC PIM controller. The 24V bus monitoring (AN12) is a new addition with the distributed power architecture. Each divider scales the rail voltage to within the 0–3.3V ADC input range. Anti-alias filtering is provided by a 1kOhm series resistor + 10nF cap (fc ~ 16 kHz) at each ADC input.

| Rail | R_top | R_bot | Ratio | V_adc nom | ADC Count nom | ADC Channel |
|------|-------|-------|-------|-----------|---------------|-------------|
| +3.3V | 10kOhm | 100kOhm | 0.909 | 3.000V | 3724 | AN10 |
| +5V | 27kOhm | 22kOhm | 0.449 | 2.245V | 2785 | AN11 |
| +12V_FAN | 68kOhm | 22kOhm | 0.244 | 2.933V | 3638 | AN9 |

**UV/OV Threshold Table:**

| Rail | UV Trip | UV Counts | OV Trip | OV Counts | OV ADC Limit |
|------|---------|-----------|---------|-----------|-------------|
| +3.3V | 3.0V | 3386 | 3.6V | 4059 | OK (< 4095) |
| +5V | 4.5V | 2504 | 5.5V | 3060 | OK |
| +12V_FAN | 11.4V | 3448 | 13.2V | 3993 | ~13.5V saturates (4095) |

> [!warning] +12V OV Detection Limit
> The existing 68k/22k divider saturates the ADC at ~13.5V. Over-voltage detection is limited to ~13.2V (trip at 3993 counts). Voltages above 13.5V are indistinguishable at ADC full-scale. This is acceptable since the on-board 24V→12V buck output is internally regulated and cannot exceed ~13V under normal fault conditions.

**C Macro Definitions:**

```c
/* Divider scale factors (V_rail = V_adc / ratio) */
#define VAUX_3V3_SCALE    (1.0f / 0.909f)   /* 1.1001 */
#define VAUX_5V_SCALE     (1.0f / 0.449f)   /* 2.2272 */
#define VAUX_12V_SCALE    (1.0f / 0.244f)    /* 4.0984 */

/* ADC count thresholds (12-bit, 3.3V ref, counts = V_trip × ratio × 4095 / 3.3) */
#define VAUX_3V3_UV_COUNT  3386   /* 3.0V × 0.909 × 4095/3.3 */
#define VAUX_3V3_OV_COUNT  4059   /* 3.6V × 0.909 × 4095/3.3 */
#define VAUX_5V_UV_COUNT   2504   /* 4.5V × 0.449 × 4095/3.3 */
#define VAUX_5V_OV_COUNT   3060   /* 5.5V × 0.449 × 4095/3.3 */
#define VAUX_12V_UV_COUNT  3448   /* 11.4V × 0.244 × 4095/3.3 */
#define VAUX_12V_OV_COUNT  3993   /* 13.2V × 0.244 × 4095/3.3 */
```

---

## 4. DC-DC Controller: ADC (DC-DC Signals)

The DC-DC controller (dsPIC33CK256MP506, single-core) handles all DC-DC converter feedback signals. It runs the DC-DC duty-cycle control at 140 kHz. The DC-DC controller has **no slow monitoring channels** — all temperature and auxiliary voltage monitoring is centralized on the PFC PIM.

### 4.1 PWM-Triggered High-Speed Channels

The DC-DC controller uses PG1–PG2 for the single-phase full-bridge. PG1 drives leg A (high/low side), PG2 drives leg B (high/low side). ADC trigger is taken from PG1. Only 3 channels are needed: primary current (I_pri), output voltage (V_out), and output current (I_out).

| ADC Channel | Signal | Pin | Trigger Source | Sample Rate |
|-------------|--------|-----|---------------|-------------|
| AN0 (dedicated S&H) | I_pri (primary current) | RA0 | PG1 ADTRG | 140 kHz |
| AN1 (dedicated S&H) | V_out (output voltage) | RA1 | PG1 ADTRG | 140 kHz |
| AN2 (dedicated S&H) | I_out (output current) | RB0 | PG1 ADTRG | 140 kHz |

> [!note] Simplified ADC on DC-DC Controller
> The dsPIC33CK256MP506 is a single-core device with one ADC module. Unlike the former 3-phase DAB design (5 ADC channels at 100 kHz across PG1/PG3/PG5), the single-phase full-bridge needs only 3 channels at 140 kHz, all triggered from PG1.

```c
/* DC-DC Controller — Single Core — DC-DC Control ISR
 * Triggered by PG1 ADTRG at center-of-PWM (140 kHz)
 */
void __attribute__((interrupt, auto_psv)) _ADCAN0Interrupt(void)
{
    IFS5bits.ADCAN0IF = 0;

    /* Direct register reads */
    int16_t ipri_raw = ADCBUF0;  /* AN0: I_pri (primary current) */
    int16_t vout_raw = ADCBUF1;  /* AN1: V_out */
    int16_t iout_raw = ADCBUF2;  /* AN2: I_out */

    float ipri = (float)ipri_raw * ADC_TO_IPRI;
    float vout = (float)vout_raw * ADC_TO_VOUT;
    float iout = (float)iout_raw * ADC_TO_IOUT;

    /* V_bus received from PFC PIM via CAN — use cached value */
    float vbus = g_can_rx.v_bus_from_pfc;

    /* Apply V_out filter → CC/CV control → duty-cycle update */
    DCDC_DutyCycle_Control(ipri, vout, iout, vbus);
}
```

### 4.2 Signal Conditioning Front-End (MCP6V51 + MCP1501)

> [!note] Adopted from Design B
> The MCP6V51 zero-drift op-amps and MCP1501 voltage reference were adopted from the Microchip Polymorphic DC-DC reference design to fill the signal conditioning gap left by CTRL-01 board elimination. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] §14 and [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/DAB/03-DAB Board]] §3a / [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/PFC/02-PFC Board]] §4a.

**DC-DC controller:** One **MCP6V51** zero-drift op-amp (45 V, 2 MHz GBW) conditions the primary current signal (I_pri) before AN0. The zero-drift architecture eliminates input offset voltage drift across the −40 °C to +125 °C operating range near the SiC MOSFETs, providing <15 µV offset vs ~5 mV typical for standard CMOS op-amps. The op-amp is configured as a differential-to-single-ended amplifier with a gain set by the sense resistor network (10 kΩ / 100 nF input filter, ~160 Hz bandwidth — well above the 140 kHz control loop Nyquist requirement for the averaged current signal). V_out (AN1) and I_out (AN2) use resistor-divider/shunt conditioning without op-amps.

**PFC PIM:** Three **MCP6V51** op-amps condition the Vienna PFC phase-current signals before AN0–AN2 on the PFC PIM slave core. Same configuration as the DC-DC controller current channel.

**ADC Voltage Reference:** The PFC PIM uses a **MCP1501-30** (3.0 V, 0.1%, 10 ppm/°C) to provide the VREF+ input to the dsPIC33CH ADC module, and the DC-DC controller uses a separate MCP1501-30 for its dsPIC33CK ADC, replacing the default connection to AVDD (3.3 V ±3%). This improves absolute measurement accuracy from ~1% (bandgap reference) to 0.1%, which directly impacts CC/CV regulation accuracy per CCS2 requirements.

**ADC scaling constant change:** With VREF+ = 3.0 V instead of 3.3 V:
```c
/* Old: AVDD reference (3.3V nominal) */
// #define ADC_VREF        3.3f
// #define ADC_TO_VOLTS    (ADC_VREF / 4096.0f)   /* 0.000806 V/LSB */

/* New: MCP1501-30 reference (3.000V, 0.1%) */
#define ADC_VREF        3.0f
#define ADC_TO_VOLTS    (ADC_VREF / 4096.0f)   /* 0.000732 V/LSB */

/* All downstream scaling constants (ADC_TO_AMPS, ADC_TO_VBUS, ADC_TO_VOUT,
 * ADC_TO_IPRI, ADC_TO_IOUT, ADC_TO_VGRID) must be recalculated using ADC_VREF = 3.0V.
 * The 0.1% reference accuracy also means these constants can be trusted
 * to 0.1% without per-unit calibration. */
```

> [!warning] VREF+ Hardware Connection
> On the PFC PIM (dsPIC33CH), the MCP1501-30 output must be connected to VREF+ pin (pin 21, AVREF+). On the DC-DC controller (dsPIC33CK), the MCP1501-30 connects to the equivalent VREF+ pin. In both cases, AVDD still requires a 3.3 V supply for the ADC analog power — only the reference voltage changes. The VREF source is selected in firmware via `ADCON3Hbits.VREFSEL = 1` (external VREF+).

### 4.3 DC-DC Controller — Single-Core Architecture

The DC-DC controller uses a dsPIC33CK256MP506, which is a **single-core** device (no slave core, no MSI mailbox). All ADC channels and control logic run on the single core. This simplifies the firmware architecture compared to the dual-core PFC PIM:

- No MSI mailbox configuration needed
- No slave core ADC initialization
- All 3 ADC channels (AN0–AN2) are read directly in the 140 kHz control ISR
- CAN-FD communication runs in the main loop / Timer1 ISR on the same core

If a local T_SiC NTC is added to the DC-DC board in the future, it would use a Timer1-triggered channel on the same core with DMA transfer.

---

## 5. Hardware Oversampling (Accumulation Mode)

The dsPIC33CH ADC supports hardware accumulation, where the ADC automatically sums multiple conversion results before generating a ready interrupt. This provides effective resolution improvement without CPU overhead, analogous to the STM32G474 oversampler but configured differently. Hardware oversampling is used only on the PFC PIM master core slow channels.

### 5.1 Configuration

The accumulation mode is configured per-channel via the `ADCON3H` register and the individual channel control registers (`ADCHITxH`).

| Parameter | Value | Register |
|-----------|-------|----------|
| Accumulation count | 16 samples | `ADCON3Hbits.CNVCHSEL` + loop |
| Result format | 16-bit accumulated sum | ADCBUFx |
| Right-shift (software) | 4 bits (divide by 16) | Done in ISR/DMA callback |
| Effective resolution | ~14-bit (12 + 2 from averaging) | — |

> [!note] Implementation Detail
> Unlike the STM32 where `CFGR2.OVSR` directly sets the ratio and `OVSS` the shift, the dsPIC33CH accumulation is configured by enabling oversampling in the `ADCON2L` register and setting the sample count in `ADCON2H.SHRSAMC`. The accumulated result must be right-shifted in software or DMA post-processing.

### 5.2 Effective ENOB Improvement

| Accumulation Count | Additional Bits | Effective ENOB | Conversion Time (at 300 MHz TAD) |
|-------------------|----------------|----------------|----------------------------------|
| 1x (none) | 0 | ~10.5 | 0.3 us |
| 4x | 1 | ~11.5 | 1.2 us |
| 16x | 2 | ~12.5 | 4.8 us |
| 64x | 3 | ~13.5 | 19.2 us |

16x accumulation remains the optimal trade-off for NTC and auxiliary signals: 4.8 us total conversion time is negligible at 100 Hz rate, and ~12.5 ENOB provides approximately 0.3 degrees C temperature resolution with a typical NTC divider network.

### 5.3 Configuration Code

```c
void ADC_Oversampling_Config(uint16_t channel, uint16_t accum_count)
{
    /* Configure channel for hardware accumulation
     * accum_count: number of samples to accumulate (must be power of 2)
     * Result in ADCBUFx will be the sum; software divides by accum_count
     */

    /* Set oversampling filter for the channel */
    ADFL0CONbits.FLEN = 1;           /* Enable digital filter */
    ADFL0CONbits.MODE = 0b11;        /* Averaging mode */
    ADFL0CONbits.OVRSAM = 0b010;     /* 16x oversampling */
    ADFL0CONbits.FLCHSEL = channel;  /* Assign filter to this channel */

    /* Alternative: use accumulation via repeated trigger
     * and software right-shift in DMA callback */
}

/* Software right-shift applied in DMA completion callback */
static inline int16_t ADC_Oversample_Result(int32_t accumulated, uint16_t shift)
{
    return (int16_t)(accumulated >> shift);
}
```

---

## 6. Software Filter Chains

The software filter implementations remain functionally identical to the STM32 version. The dsPIC33CH does not have an FMAC co-processor, but its DSP-enhanced CPU core provides single-cycle multiply-accumulate (MAC) instructions that make biquad IIR filters very efficient (~10 CPU cycles per sample vs. ~25 cycles on the STM32 Cortex-M4F).

### 6.1 Bus Voltage Biquad IIR (100 Hz Butterworth)

Applied to V_DC_bus on the **PFC PIM slave core** in the 1 kHz bus voltage outer-loop ISR to reject 300 Hz ripple (6-pulse rectifier ripple at 3x grid frequency).

**Design:**
- Type: 2nd-order Butterworth low-pass
- Cutoff: 100 Hz
- Sample rate: 1 kHz (bus voltage ISR)
- 300 Hz attenuation: -18 dB

**Coefficients** (Direct Form II Transposed):

```
Transfer function: H(z) = (b0 + b1*z^-1 + b2*z^-2) / (1 + a1*z^-1 + a2*z^-2)

  b0 =  0.06745527f
  b1 =  0.13491055f
  b2 =  0.06745527f
  a1 = -1.14298050f
  a2 =  0.41280160f
```

```c
typedef struct {
    float b0, b1, b2;
    float a1, a2;
    float z1, z2;    /* state variables (Direct Form II Transposed) */
} Biquad_t;

/* dsPIC MAC instruction makes this ~10 cycles per call.
 * The compiler generates DSP instructions for float multiply-accumulate
 * when optimization is enabled (-O2 or higher). */
float Biquad_Update(Biquad_t *f, float x)
{
    float y = f->b0 * x + f->z1;
    f->z1 = f->b1 * x - f->a1 * y + f->z2;
    f->z2 = f->b2 * x - f->a2 * y;
    return y;
}

/* Initialization — same coefficients as STM32 version */
static Biquad_t g_vbus_filter = {
    .b0 =  0.06745527f,
    .b1 =  0.13491055f,
    .b2 =  0.06745527f,
    .a1 = -1.14298050f,
    .a2 =  0.41280160f,
    .z1 = 0.0f, .z2 = 0.0f,
};
```

> [!note] FMAC Replacement
> The STM32G474 FMAC co-processor offloaded the biquad filter at ~60 ns (0 CPU cycles via DMA). On the dsPIC33CH, the same filter executes in ~10 CPU cycles (~100 ns at 100 MIPS) using the DSP multiply-accumulate instruction. The overhead is negligible compared to the 1 kHz ISR period (1 ms budget). For the PFC inner loop where the biquad is not needed (raw ADC values are used), there is no impact.

### 6.2 Temperature EMA (Exponential Moving Average)

Applied to all NTC temperature readings on the **PFC PIM master core** in the 100 Hz background task.

```c
#define TEMP_EMA_ALPHA  0.01f   /* tau = 1/alpha * T_s = 1 s at 100 Hz */

float Temp_EMA_Update(float *state, float new_sample)
{
    *state = TEMP_EMA_ALPHA * new_sample + (1.0f - TEMP_EMA_ALPHA) * (*state);
    return *state;
}
```

| Parameter | Value |
|-----------|-------|
| Alpha | 0.01 |
| Sample rate | 100 Hz |
| Time constant | ~1 s |
| Settling time (2%) | ~4 s |

This is appropriate for NTC thermal response (thermal time constant of heatsink is 10-30 s).

### 6.3 DC-DC Output Voltage 1st-Order IIR

Applied to V_out on the **DC-DC controller** in the DC-DC control ISR at 140 kHz. The filter alpha is adjusted to maintain the same effective cutoff frequency.

```c
#define VOUT_IIR_ALPHA   0.043f  /* fc = alpha * fs / (2*pi) ~ 959 Hz at 140 kHz */

float Vout_IIR_Update(float *state, float x)
{
    *state = VOUT_IIR_ALPHA * x + (1.0f - VOUT_IIR_ALPHA) * (*state);
    return *state;
}
```

| Parameter | Value |
|-----------|-------|
| Alpha | 0.043 |
| Sample rate | 140 kHz |
| Effective cutoff | ~959 Hz |
| 70 kHz attenuation | -34 dB |

> [!note] Alpha Adjustment
> The STM32 version used alpha=0.3 at fs=20 kHz. With the dsPIC DC-DC loop running at 140 kHz, alpha is reduced to 0.043 to maintain the same ~960 Hz effective cutoff: fc = alpha * fs / (2*pi).

---

## 7. DMA Configuration

The dsPIC33CH DMA module is simpler than the STM32 DMA: it provides direct peripheral-to-RAM transfers with auto-reload capability. There is no circular double-buffer mode with half-transfer/transfer-complete interrupts. Instead, DMA channels transfer individual ADC results to a RAM buffer and generate an interrupt on completion.

### 7.1 DMA Architecture

Each core has its own DMA controller with independent channels. DMA is used only for low-speed channels (timer-triggered); high-speed channels are read directly in the ISR.

**PFC PIM DMA:**

```
PFC PIM — SLAVE CORE DMA:
  DMA CH0: AN7 (V_cap_top) ADCBUFx → slave_slow_buf[0]
  DMA CH1: AN8 (V_cap_bot) ADCBUFx → slave_slow_buf[1]
  → DMA completion interrupt at 1 kHz → background processing

PFC PIM — MASTER CORE DMA:
  DMA CH0: AN5 (T_SiC_PFC)    ADCBUFx → master_slow_buf[0]
  DMA CH1: AN6 (T_SiC_DAB)    ADCBUFx → master_slow_buf[1]
  DMA CH2: AN7 (T_magnetics)  ADCBUFx → master_slow_buf[2]
  DMA CH3: AN8 (T_ambient)    ADCBUFx → master_slow_buf[3]
  DMA CH4: AN9 (V_aux_12V)    ADCBUFx → master_slow_buf[4]
  DMA CH5: AN10 (V_aux_3V3)   ADCBUFx → master_slow_buf[5]
  DMA CH6: AN11 (V_aux_5V)    ADCBUFx → master_slow_buf[6]
  DMA CH7: AN12 (V_24V_bus)   ADCBUFx → master_slow_buf[7]
  → DMA completion interrupt at 100 Hz → thermal derating + monitoring
```

**DC-DC controller DMA:**

```
DC-DC controller (dsPIC33CK, single-core) — DMA:
  (no DMA channels — all 3 fast ADC channels are read directly in ISR)
```

> [!note] DC-DC controller DMA Simplification
> The DC-DC controller (dsPIC33CK256MP506, single-core) has no timer-triggered slow channels and therefore requires no DMA configuration. All three DC-DC ADC channels (AN0–AN2) are read directly in the 140 kHz control ISR. If a local T_SiC NTC is added to the DC-DC controller board in the future, a single Timer1-triggered DMA channel would be added.

### 7.2 DMA Buffer Layout (PFC PIM Only)

```c
/* PFC PIM — Slave core DMA buffers — low-speed PFC monitoring */
#define SLAVE_SLOW_CHANNELS   2
#define SLAVE_DMA_DEPTH       8    /* 8 samples per channel for averaging */

static volatile uint16_t slave_slow_buf[SLAVE_SLOW_CHANNELS][SLAVE_DMA_DEPTH]
    __attribute__((space(dma), aligned(16)));

/* Total: 2 channels x 8 samples x 2 bytes = 32 bytes */

/* PFC PIM — Master core DMA buffers — temperatures and aux voltages */
#define MASTER_SLOW_CHANNELS  8
#define MASTER_DMA_DEPTH      16   /* 16 samples for hardware averaging */

static volatile uint16_t master_slow_buf[MASTER_SLOW_CHANNELS][MASTER_DMA_DEPTH]
    __attribute__((space(dma), aligned(32)));

/* Total: 8 channels x 16 samples x 2 bytes = 256 bytes */
```

**PFC PIM total DMA buffer: 32 + 256 = 288 bytes** (negligible RAM usage on 48 kB master SRAM + 16 kB slave SRAM)

**DC-DC controller total DMA buffer: 0 bytes** (no DMA used)

### 7.3 DMA Initialization (PFC PIM — Master Core)

```c
void MasterADC_DMA_Init(void)
{
    /* --- DMA Channel 0: AN5 (T_SiC_PFC) --- */
    DMACH0bits.CHEN = 0;              /* Disable during config */
    DMACH0bits.SIZE = 0;              /* Word (16-bit) transfer */
    DMACH0bits.TRMODE = 0b01;         /* Repeated one-shot mode */
    DMACH0bits.DATEFM = 0;            /* Normal data format */
    DMACH0bits.RELOAD = 1;            /* Auto-reload source/dest addresses */

    DMASRC0 = (uint16_t)&ADCBUF5;    /* Source: ADC buffer for AN5 */
    DMADST0 = (uint16_t)&master_slow_buf[0][0];  /* Destination: RAM */
    DMACNT0 = MASTER_DMA_DEPTH;       /* Transfer count */

    DMAINT0bits.CHSEL = 0x17;         /* DMA trigger: ADC AN5 done */
    DMAINT0bits.DONEIF = 0;           /* Clear done flag */
    DMAINT0bits.DONEEN = 1;           /* Enable done interrupt */

    DMACH0bits.CHEN = 1;              /* Enable channel */

    /* --- DMA Channels 1-7: AN6..AN12 (same pattern) --- */
    /* ... configured identically with appropriate source/dest addresses ... */

    /* Enable DMA module */
    DMACONbits.DMAEN = 1;
}
```

### 7.4 DMA Completion Callback (PFC PIM — Master Core)

```c
/* PFC PIM — Master core DMA done interrupt — process slow channels */
void __attribute__((interrupt, auto_psv)) _DMA0Interrupt(void)
{
    IFS0bits.DMA0IF = 0;

    /* Average the DMA buffer (software post-processing for accumulation) */
    int32_t sum = 0;
    for (uint16_t i = 0; i < MASTER_DMA_DEPTH; i++) {
        sum += master_slow_buf[0][i];
    }
    int16_t t_sic_pfc_avg = (int16_t)(sum >> 4);  /* Divide by 16 */

    /* Apply EMA filter and update thermal state */
    float t_sic_pfc = (float)t_sic_pfc_avg * ADC_TO_DEGC;
    Temp_EMA_Update(&g_temp_sic_pfc, t_sic_pfc);
}
```

---

## 8. ADC Trigger Routing Summary

Complete mapping of PWM generators and timers to ADC channels for both PIMs.

### 8.1 PFC PIM — Slave Core (PFC Fast Loop)

| PWM Generator | Trigger Event | ADC Channel(s) | Signal(s) | Rate | Purpose |
|--------------|--------------|----------------|-----------|------|---------|
| PG1 | ADTRG (PER/2) | AN0, AN3 | I_A, V_A | 140 kHz | PFC phase A feedback |
| PG2 | ADTRG (PER/2) | AN1, AN4 | I_B, V_B | 140 kHz | PFC phase B feedback |
| PG3 | ADTRG (PER/2) | AN2, AN5, AN6 | I_C, V_C, V_bus | 140 kHz | PFC phase C + bus voltage |
| Timer1 | Period match | AN7, AN8 | V_cap_top, V_cap_bot | 1 kHz | Capacitor balance (DMA) |

### 8.2 PFC PIM — Master Core (System Monitoring)

| PWM Generator | Trigger Event | ADC Channel(s) | Signal(s) | Rate | Purpose |
|--------------|--------------|----------------|-----------|------|---------|
| (none) | — | — | — | — | No fast ADC channels on PFC PIM master |
| Timer1 | Period match | AN5–AN12 | T_SiC_PFC, T_SiC_DAB, T_mag, T_amb, V_12V, V_3V3, V_5V, V_24V | 100 Hz | Thermal + aux (DMA) |

### 8.3 DC-DC Controller (Single-Core, DC-DC Fast Loop)

| PWM Generator | Trigger Event | ADC Channel(s) | Signal(s) | Rate | Purpose |
|--------------|--------------|----------------|-----------|------|---------|
| PG1 | ADTRG (PER/2) | AN0, AN1, AN2 | I_pri, V_out, I_out | 140 kHz | Full-bridge primary current + output feedback |

> [!note] Single Trigger Source
> All 3 ADC channels are triggered from PG1 at center-of-PWM. PG2 (leg B) does not need a separate ADC trigger since I_pri is measured at the transformer primary (common to both legs).

### 8.5 Trigger Routing Initialization (PFC PIM — Slave Core)

```c
void SlaveADC_TriggerRouting_Init(void)
{
    /* --- PWM-triggered high-speed channels --- */

    /* PG1 ADTRG → AN0 (I_A) and AN3 (V_A) */
    ADTRIG0Lbits.TRGSRC0 = 0x04;  /* AN0 trigger = PG1 trigger */
    ADTRIG0Hbits.TRGSRC3 = 0x04;  /* AN3 trigger = PG1 trigger */

    /* PG2 ADTRG → AN1 (I_B) and AN4 (V_B) */
    ADTRIG0Lbits.TRGSRC1 = 0x05;  /* AN1 trigger = PG2 trigger */
    ADTRIG1Lbits.TRGSRC4 = 0x05;  /* AN4 trigger = PG2 trigger */

    /* PG3 ADTRG → AN2 (I_C), AN5 (V_C), AN6 (V_bus) */
    ADTRIG0Lbits.TRGSRC2 = 0x06;  /* AN2 trigger = PG3 trigger */
    ADTRIG1Lbits.TRGSRC5 = 0x06;  /* AN5 trigger = PG3 trigger */
    ADTRIG1Hbits.TRGSRC6 = 0x06;  /* AN6 trigger = PG3 trigger */

    /* --- Timer-triggered low-speed channels --- */

    /* Timer1 → AN7 (V_cap_top), AN8 (V_cap_bot) */
    ADTRIG1Hbits.TRGSRC7 = 0x0C;  /* AN7 trigger = Timer1 */
    ADTRIG2Lbits.TRGSRC8 = 0x0C;  /* AN8 trigger = Timer1 */

    /* Configure PWM trigger points at center-of-PWM */
    PG1TRIGAbits.TRIGA = PG1PER >> 1;  /* PG1 trigger at PER/2 */
    PG2TRIGAbits.TRIGA = PG2PER >> 1;  /* PG2 trigger at PER/2 */
    PG3TRIGAbits.TRIGA = PG3PER >> 1;  /* PG3 trigger at PER/2 */

    /* Enable ADC trigger output on each PWM generator */
    PG1CONHbits.UPDTRG = 0b01;   /* Trigger on TRIGA match */
    PG2CONHbits.UPDTRG = 0b01;
    PG3CONHbits.UPDTRG = 0b01;
}
```

### 8.6 Trigger Routing Initialization (DC-DC Controller)

```c
void DCDC_ADC_TriggerRouting_Init(void)
{
    /* --- PWM-triggered high-speed channels --- */
    /* DC-DC controller (dsPIC33CK256MP506, single-core) uses PG1-PG2
     * PG1 = leg A (high/low side), PG2 = leg B (high/low side)
     * ADC trigger from PG1 only — all 3 channels sampled simultaneously
     */

    /* PG1 ADTRG → AN0 (I_pri), AN1 (V_out), AN2 (I_out) */
    ADTRIG0Lbits.TRGSRC0 = 0x04;  /* AN0 trigger = PG1 trigger */
    ADTRIG0Lbits.TRGSRC1 = 0x04;  /* AN1 trigger = PG1 trigger */
    ADTRIG0Lbits.TRGSRC2 = 0x04;  /* AN2 trigger = PG1 trigger */

    /* Configure PWM trigger point at center-of-PWM */
    PG1TRIGAbits.TRIGA = PG1PER >> 1;  /* 140 kHz, sample at mid-cycle */

    /* Enable ADC trigger output on PG1 */
    PG1CONHbits.UPDTRG = 0b01;   /* Trigger on TRIGA match */
}
```

---

## 9. Data Sharing: Intra-PIM (MSI Mailbox) and Inter-PIM (CAN-FD)

### 9.1 Intra-PIM Data Sharing (MSI Mailbox)

The dsPIC33CH dual-core architecture means the master core **cannot** directly read slave core ADC registers. Within each PIM, the MSI (Master-Slave Interface) mailbox protocol provides the inter-core data path. In the current dual-PIM design, only the **PFC PIM** uses the MSI mailbox (the DC-DC controller slave core is unused).

#### 9.1.1 PFC PIM Shared Data Structure

```c
/* PFC PIM: Data written by slave core, read by master core */
typedef struct {
    int16_t  v_bus_filtered;    /* Filtered V_DC_bus (Q12 format) */
    int16_t  i_rms_a;          /* Phase A RMS current (Q12) */
    int16_t  i_rms_b;          /* Phase B RMS current (Q12) */
    int16_t  i_rms_c;          /* Phase C RMS current (Q12) */
    int16_t  v_cap_top;        /* Capacitor top voltage (Q12) */
    int16_t  v_cap_bot;        /* Capacitor bottom voltage (Q12) */
    uint16_t pfc_state;        /* PFC FSM state (enum) */
    uint16_t pfc_fault_code;   /* Active fault bitmap */
} SlaveToMaster_ADC_t;         /* 16 bytes = 8 mailbox slots */
```

#### 9.1.2 Mailbox Update Rate

| Data | Update Rate | Rationale |
|------|------------|-----------|
| V_bus_filtered | 1 kHz | Bus voltage outer loop (master monitors for UV/OV) |
| I_rms (all phases) | 1 kHz | Current sharing, CAN reporting |
| V_cap_top/bot | 1 kHz | Capacitor balance monitoring |
| PFC state + fault code | 1 kHz | State coordination with master FSM |

1 kHz update rate is sufficient because:
- CAN bus reporting is at 100 Hz maximum
- Thermal derating decisions are at 10-100 Hz
- The PFC inner loop (140 kHz) does not need any data from the master core

#### 9.1.3 Mailbox Write (PFC PIM — Slave Core)

```c
/* Called from PFC PIM slave core 1 kHz timer ISR */
void SlaveADC_UpdateMailbox(void)
{
    /* Write PFC measurements to MSI mailbox registers */
    MSI1MBX0D = g_vbus_filtered_q12;
    MSI1MBX1D = g_irms_a_q12;
    MSI1MBX2D = g_irms_b_q12;
    MSI1MBX3D = g_irms_c_q12;
    MSI1MBX4D = g_vcap_top_q12;
    MSI1MBX5D = g_vcap_bot_q12;
    MSI1MBX6D = (uint16_t)g_pfc_state;
    MSI1MBX7D = g_pfc_fault_code;

    /* Set protocol A data ready flag → triggers master interrupt */
    MSI1MBX0Dbits.DTRDYA = 1;
}
```

#### 9.1.4 Mailbox Read (PFC PIM — Master Core)

```c
/* PFC PIM — Master core MSI read-ready interrupt */
void __attribute__((interrupt, auto_psv)) _MSI1Interrupt(void)
{
    IFS8bits.MSI1IF = 0;

    /* Read all mailbox slots atomically */
    g_slave_data.v_bus_filtered = (int16_t)MSI1MBX0D;
    g_slave_data.i_rms_a       = (int16_t)MSI1MBX1D;
    g_slave_data.i_rms_b       = (int16_t)MSI1MBX2D;
    g_slave_data.i_rms_c       = (int16_t)MSI1MBX3D;
    g_slave_data.v_cap_top     = (int16_t)MSI1MBX4D;
    g_slave_data.v_cap_bot     = (int16_t)MSI1MBX5D;
    g_slave_data.pfc_state     = MSI1MBX6D;
    g_slave_data.pfc_fault_code = MSI1MBX7D;
}
```

> [!warning] MSI Latency
> The MSI mailbox introduces up to 1 ms latency for PFC data visibility on the master core. This is acceptable for monitoring and CAN forwarding but means the master core **must not** attempt to close fast control loops using slave-core ADC data. The PFC fast loop operates exclusively on its own local (slave core) ADC readings.

### 9.2 Inter-Controller Data Sharing (CAN-FD)

The PFC PIM (dsPIC33CH) and DC-DC controller (dsPIC33CK) are separate physical controllers on separate boards. There is **no MSI mailbox between controllers** — MSI is an intra-chip mechanism available only on the dual-core PFC PIM. All inter-controller data sharing uses CAN-FD messages on the shared CAN bus.

#### 9.2.1 Inter-Controller CAN Messages

| CAN ID | Direction | Payload | Rate | Purpose |
|--------|-----------|---------|------|---------|
| 0x110 | PFC PIM → DC-DC controller | V_bus (Q12, 2 bytes), PFC_state (1 byte), fault_code (2 bytes) | 1 kHz | DC-DC needs V_bus for feedforward compensation |
| 0x120 | DC-DC controller → PFC PIM | V_out (Q12, 2 bytes), I_out (Q12, 2 bytes), DCDC_state (1 byte), fault_code (2 bytes) | 1 kHz | PFC PIM reports to system, CC/CV outer loop coordination |

> [!note] CAN Latency vs MSI Latency
> The CAN-FD inter-controller link introduces ~0.5–1.0 ms worst-case latency (at 1 Mbit/s arbitration + 5 Mbit/s data phase), comparable to the MSI mailbox 1 ms update rate. This is acceptable because:
> - The DC-DC duty-cycle control loop (140 kHz) uses **local** V_out/I_out measurements, not V_bus from PFC PIM
> - V_bus from PFC PIM is used only for feedforward compensation and soft-start coordination — both are slow processes
> - Fault propagation uses separate hardware FAULT lines (not CAN) for sub-microsecond response

#### 9.2.2 CAN RX Cache (DC-DC controller)

```c
/* DC-DC controller — cached data received from PFC PIM via CAN */
typedef struct {
    float    v_bus_from_pfc;     /* DC bus voltage (V), updated at 1 kHz */
    uint8_t  pfc_state;          /* PFC FSM state */
    uint16_t pfc_fault_code;     /* PFC fault bitmap */
    uint32_t last_rx_timestamp;  /* For timeout detection */
} CAN_PFC_Data_t;

static volatile CAN_PFC_Data_t g_can_rx;

/* Called from CAN RX interrupt when CAN ID 0x110 is received */
void CAN_ProcessPFCMessage(uint8_t *data, uint8_t len)
{
    int16_t v_bus_q12 = (int16_t)((data[0] << 8) | data[1]);
    g_can_rx.v_bus_from_pfc = (float)v_bus_q12 * Q12_TO_VOLTS;
    g_can_rx.pfc_state = data[2];
    g_can_rx.pfc_fault_code = (uint16_t)((data[3] << 8) | data[4]);
    g_can_rx.last_rx_timestamp = TMR1;  /* Watchdog timestamp */
}
```

#### 9.2.3 CAN TX (PFC PIM — Master Core)

```c
/* PFC PIM — transmit V_bus and state to DC-DC controller at 1 kHz */
void CAN_SendBusVoltage(void)
{
    uint8_t tx_data[5];
    int16_t v_bus_q12 = g_slave_data.v_bus_filtered;

    tx_data[0] = (uint8_t)(v_bus_q12 >> 8);
    tx_data[1] = (uint8_t)(v_bus_q12 & 0xFF);
    tx_data[2] = (uint8_t)g_slave_data.pfc_state;
    tx_data[3] = (uint8_t)(g_slave_data.pfc_fault_code >> 8);
    tx_data[4] = (uint8_t)(g_slave_data.pfc_fault_code & 0xFF);

    CAN_Transmit(0x110, tx_data, 5);
}
```

#### 9.2.4 CAN Timeout Protection

If either controller does not receive an expected CAN message within 5 ms (5 missed cycles at 1 kHz), it raises a communication fault:

```c
#define CAN_INTER_CTRL_TIMEOUT_MS  5

void CAN_CheckInterCtrlTimeout(void)
{
    uint32_t elapsed = TMR1 - g_can_rx.last_rx_timestamp;
    if (elapsed > CAN_INTER_CTRL_TIMEOUT_MS * TMR1_TICKS_PER_MS) {
        Fault_Set(FAULT_CAN_INTER_CTRL_TIMEOUT);  /* Trigger controlled shutdown */
    }
}
```

---

## References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] — ADC signal list (§2), dual-core architecture (§1.3), PFC PIM + DC-DC controller partitioning
- Microchip DS70005349 — dsPIC33CH ADC Module Reference Manual
- Microchip DS70005413 — dsPIC33CK ADC Module Reference Manual
- Microchip DS70005348 — dsPIC33CH DMA Module Reference Manual
- Microchip DS70005371 — dsPIC33CH Master-Slave Interface (MSI) Reference Manual
- Microchip DS70005320 — dsPIC33CH/CK High-Speed PWM Module Reference Manual

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (STM32G474RE) |
| 0.2 | 2026-02-23 | Manas Pradhan | Complete rewrite for dsPIC33CH dual-core ADC |
| 0.3 | 2026-02-24 | Manas Pradhan | Added AN10 (V_aux_3V3) and AN11 (V_aux_5V) to master slow channels, DMA CH5/CH6, new §3.3 threshold table with C macros, updated buffer sizes (160→224 bytes) |
| 0.4 | 2026-02-24 | Manas Pradhan | Added 24V bus monitoring channel (AN12). Updated Aux PSU references to distributed power architecture. |
| 0.5 | 2026-02-26 | Manas Pradhan | Dual-PIM architecture rewrite: split ADC pipeline into PFC PIM (slave=PFC fast, master=monitoring) and DC-DC controller (master=DAB fast, slave=unused). Replaced single dual-core diagram with two per-PIM diagrams. Renumbered DAB PWM generators to PG1-PG6 (local to DC-DC controller chip). Added inter-PIM CAN-FD data sharing (§9.2). Clarified MSI as intra-PIM only. Simplified DC-DC controller DMA (none needed). |
| 0.6 | 2026-03-12 | Manas Pradhan | Added §4.2: MCP6V51 signal conditioning front-end (DAB AN2–AN4, PFC AN0–AN2) and MCP1501-30 VREF+ (3.0 V) replacing AVDD reference. ADC scaling constants updated. Adopted from Design B (Polymorphic DC-DC reference). |
| 0.7 | 2026-03-12 | Manas Pradhan | Polymorphic: 3 ADC channels (I_pri, V_out, I_out) at 140 kHz. |
| **1.0** | **2026-04-22** | **Manas Pradhan** | **Rev 1.0 stale banner added.** ADC pipeline expands to per-leg ×3 + per-leg primary-aux ×3. Full refresh in EP-03. |
| **1.1** | **2026-04-22** | **Manas Pradhan** | Banner updated: per-leg primary-aux (PIC16F1764) retired — V_BUS now from intra-module CAN-FD, not per-leg primary ADC. Per-leg dsPIC33CK local ADC load: 6 channels → **5 channels** (V_BUS removed). Tag `PIC16F1764` removed from frontmatter. |
