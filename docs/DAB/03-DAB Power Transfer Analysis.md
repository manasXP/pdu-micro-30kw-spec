---
tags: [PDU, DC-DC, power-transfer, DAB, SPS, 3-leg-interleave, ripple-cancellation, efficiency, Microchip, SiC]
created: 2026-02-23
updated: 2026-04-22
status: approved
---

# DC-DC Power Transfer Analysis — 3-Leg Interleaved Dual Active Bridge

> [!summary] Key Findings
> 1. **SPS (single phase shift) modulation:** Each of 3 legs transfers power via phase shift θ between primary and secondary full-bridge square waves. Per-leg P = n·V_BUS·V_OUT·D·(1−D) / (2·F_sw·L), where D = θ/π, n = 1.43, L = 77 µH, F_sw = 100 kHz nominal.
> 2. **Per-leg peak efficiency ~98%** at unity operating point (V_BUS/n ≈ V_OUT), per DS70005603A. System efficiency ~97% across 300–900 V at rated 30 kW.
> 3. **3-leg 120° phase interleave cancels 1st and 2nd harmonics** on both DC bus input current and DC output current. RMS capacitor ripple reduced ~60% vs single-leg of equivalent power. Effective output ripple fundamental at 3·F_sw ≈ 300 kHz.
> 4. **ZVS across most of load range** via adaptive F_sw (65–230 kHz) — switching loss remains a minor fraction of total.
> 5. **Degraded-mode operation:** Any 2 legs can deliver 20 kW. Any 1 leg can deliver 10 kW.

> [!info] Source Material
> This analysis derives from DS70005603A §2 (Theory of Operation) and §4.6 (Calculating Total Inductance Needed). See [[17-Microchip 11kW DAB Reference Design]] for the authoritative reference.

---

## 1. Per-Leg Topology Overview

```
          V_BUS                                   V_OUT
       (750 V, 3 legs paralleled)             (150–900 V, 3 legs paralleled)
                │                                    │
                ▼                                    ▼
    ┌─────────────────────┐       ┌─────────────────────┐
    │  Primary FB (active)│       │ Secondary FB (active)│
    │  4× MSC025SMA120B4  │──L──→ │  4× MSC025SMA120B4  │
    │  V_1(t) =  Vbus     │       │  V_2(t) = V_OUT     │
    │  square wave, φ_P   │       │  square wave, φ_S   │
    └─────────────────────┘       └─────────────────────┘
                │                                    │
                └── TX Payton 63166 (n = 1.43, 2 mH pri, 30 µH lkg, 4 kV)
                    + Shim Payton 63296 (47 µH)
                    = L_total 77 µH  ──────────────┘

    Phase shift θ between V_1 and V_2 controls power transfer (SPS).
    All H-bridges run 50% duty, equal F_sw.
```

- **Primary bridge:** Active 4× MSC025SMA120B4 (1200 V / 25 mΩ SiC FETs). Square-wave V_1(t) at F_sw.
- **Secondary bridge:** Active 4× MSC025SMA120B4 (identical part). Square-wave V_2(t) at F_sw, phase-shifted by θ from V_1.
- **Energy transfer element:** L_total = L_leakage (≤30 µH) + L_shim (47 µH) = 77 µH. Inductor current I_L(t) is trapezoidal/triangular depending on modulation regime.

---

## 2. Power Transfer Equation (DS70005603A §2.2, Eqn 2-5)

For SPS modulation:

$$P = \frac{n \cdot V_\text{BUS} \cdot V_\text{OUT}}{2 \cdot F_\text{sw} \cdot L} \cdot D \cdot (1 - D), \quad D = \frac{\theta}{\pi}$$

Properties:
- **Maximum power** at D = 0.5 (θ = 90°): `P_max = n·V_BUS·V_OUT / (8·F_sw·L)`
- **Zero power** at D = 0 (θ = 0°) — bridges in phase, no net energy transfer
- **Reverse power** at D < 0 (θ < 0°) — bidirectional hardware capability, gated by firmware in our unidirectional SKU
- **Controllable** with single variable θ — SPS is simplest and most common DAB modulation

### 2.1 Per-leg operating points (10 kW target)

With n = 1.43, V_BUS = 750 V, F_sw = 100 kHz, L = 77 µH:

| V_OUT (V) | V_OUT × n / V_BUS | D required for 10 kW | θ (deg) | Regime |
|---|---|---|---|---|
| 150 | 0.29 | D saturated ← 60 A cap; P = 9 kW max | — | Current-limited |
| 300 | 0.57 | D saturated ← 60 A cap; P = 18 kW leg-aggregate | — | Current-limited |
| 500 | 0.95 | 0.23 | 41° | Constant-power knee |
| 750 | 1.43 | 0.13 | 23° | Unity-point, peak efficiency |
| 900 | 1.71 | 0.11 | 20° | Constant-power, mild boost |

At D ≤ ~0.3, SPS is simple and ZVS-dominated. No DPS/TPS needed in steady state.

### 2.2 Peak-Power Check at θ = 90°

```
P_max = (1.43 × 750 × 750) / (8 × 100e3 × 77e-6)
      = 804,375 / 61.6
      ≈ 13,060 W per leg
```

Headroom: P_max ≈ 13 kW per leg vs 10 kW nominal → 30% margin. Supports the 11 kW peak headroom in DS70005603A.

---

## 3. 3-Leg Interleave — Harmonic Cancellation

### 3.1 Phase Relationship

Supervisor distributes 0° / 120° / 240° PWM phase to the three legs. Each leg's inductor current I_L,k(t) is a trapezoidal ac waveform at F_sw = 100 kHz. The DC-bus input current and DC-output current are the sums of rectified leg currents:

$$I_\text{in,total}(t) = I_\text{in,A}(t) + I_\text{in,B}(t - T_\text{sw}/3) + I_\text{in,C}(t - 2T_\text{sw}/3)$$

$$I_\text{out,total}(t) = I_\text{out,A}(t) + I_\text{out,B}(t - T_\text{sw}/3) + I_\text{out,C}(t - 2T_\text{sw}/3)$$

### 3.2 Harmonic Content

Single-leg rectified current (either bus side) has harmonics at F_sw, 2·F_sw, 3·F_sw, … with magnitudes `a_n ∝ 1/n`. Summing three identical waveforms with 0°/120°/240° phase:

$$\sum_{k=0}^{2} e^{j n \theta_k} = 1 + e^{j 2\pi n/3} + e^{j 4\pi n/3}$$

- When `n mod 3 ≠ 0` → sum = 0 (harmonic **cancels**)
- When `n mod 3 = 0` → sum = 3 (harmonic **sums**)

**Result:** Harmonics at F_sw, 2·F_sw, 4·F_sw, 5·F_sw, 7·F_sw, … are fully cancelled. Only 3·F_sw, 6·F_sw, 9·F_sw, … remain. **Ripple fundamental shifts from 100 kHz to 300 kHz** on both DC bus and DC output.

### 3.3 RMS Ripple Reduction

Dominant harmonic is n=1 in single-leg, magnitude I_peak/π. In 3-leg interleave, dominant harmonic is n=3, magnitude I_peak/(3π). **Capacitor RMS current reduced ~60%** vs single-leg of same power.

Implication: Output bulk capacitor sized for ~40% of one leg's RMS ripple → ~300–500 µF film + electrolytic hybrid meets <0.5 % RMS ripple spec. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/05-EMI Filter Design]].

### 3.4 Imperfect Interleave — Robustness

If one leg free-runs (supervisor SYNC lost): degraded 60 kHz–140 kHz beat pattern between legs. Output ripple envelope grows; capacitor thermal stress rises but stays below spec. System FSM derates to 20 kW ceiling until SYNC restored.

If leg currents mismatch ±5% (typical component tolerance): triplen cancellation degrades gracefully. Imbalance supervisor trims per-leg θ to equalize.

---

## 4. ZVS Analysis

### 4.1 ZVS Mechanism (per DS70005603A §2.2)

DAB achieves ZVS on all 8 FETs per leg when inductor current I_L is sufficient to discharge the bridge node parasitic capacitance during the dead time. Condition:

$$|I_L(\text{switching instant})| > I_\text{ZVS,min} = \frac{2 \cdot C_\text{oss} \cdot V_\text{bridge}}{t_\text{dead}}$$

With Coss ≈ 800 pF (MSC025SMA120B4 at 750 V), V_bridge ≈ 750 V, t_dead ≈ 100 ns: I_ZVS,min ≈ 12 A.

### 4.2 ZVS Region

At the unity point (V_OUT ≈ V_BUS/n), SPS achieves ZVS across ~95% of rated load. Away from unity (V_OUT ≪ or ≫ unity) and at light load, ZVS boundary contracts.

### 4.3 Adaptive F_sw Extends ZVS

DS70005603A uses adaptive F_sw in the 65–230 kHz range. At light load, F_sw ↑ → inductor current rises in proportion → ZVS maintained. At heavy load away from unity, F_sw ↓ → more inductor current per cycle → ZVS maintained.

PDU-Micro inherits this strategy unmodified from the reference firmware.

### 4.4 Hard-Switching Transient

At startup (1 V/ms slew from 0) and at the minimum-power operating point (θ → 0), some hard-switching is tolerated. Switching losses remain bounded — see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]].

---

## 5. Efficiency Map

### 5.1 Per-Leg Efficiency (per DS70005603A)

From DS70005603A measured data (400 V / 800 V test points), extrapolated to PDU-Micro operating envelope:

| V_OUT (V) | Load (% of 10 kW) | Per-leg η (%) | Module η (system) |
|---|---|---|---|
| 150 | 30% (3 kW, 20 A) | 94 | 93 |
| 300 | 60% (6 kW, 20 A) | 96 | 95 |
| 500 | 100% (10 kW, 20 A) | 97.5 | 96.5 |
| 750 | 100% (10 kW, 13 A) | **98.0** | **97.0** |
| 900 | 100% (10 kW, 11 A) | 97.8 | 96.8 |

System efficiency includes PFC (~98.5%) in series — `η_system ≈ η_PFC × η_DAB`.

### 5.2 Peak Efficiency Location

Unity point: `V_OUT ≈ V_BUS / n = 750 / 1.43 ≈ 525 V` for reference turns ratio; extended by SPS to ~500–800 V range at ≥ 97%. Per-leg peak ~98% in this band.

### 5.3 Efficiency Below 300 V

Gyrator behavior at deep buck (V_OUT ≪ unity) causes inductor RMS current to rise vs power transferred. Copper + switching losses dominate → efficiency dips to ~94–95 %. Power is current-limited (60 A) in this region → thermal stress lower (9–18 kW not 30 kW). Acceptable for the 400 V-class low-SoC start-up phase which is a minority of session energy.

---

## 6. Loss Breakdown — Per-Leg at 10 kW (750 V in / 750 V out)

| Loss source | Per leg (W) | Module total (W) | Notes |
|---|---|---|---|
| Primary FB conduction | ~40 | 120 | 4× MSC025 @ 13 A RMS, 25 mΩ × 4 |
| Secondary FB conduction | ~40 | 120 | 4× MSC025 @ 13 A RMS, 25 mΩ × 4 |
| Primary FB switching (ZVS) | ~10 | 30 | Residual hard-switch at ZVS boundary |
| Secondary FB switching | ~10 | 30 | Same |
| Main TX loss | ~75 | 225 | Payton 63166, ~75 W typical (300 W rated) |
| Shim inductor loss | ~18 | 54 | Payton 63296, ~18 W typical (30 W rated) |
| Gate drive | ~3 | 9 | 8× MCP14C1SS050 |
| Aux supply (flyback + buck + LDO) | ~5 | 15 | UCC28600 + MIC2176 + MCP1801 |
| **Per-leg total** | **~200 W** | | Per-leg η ≈ 98.0 % |
| **Module total** | | **~600 W** | System η (DC-DC only) ≈ 98.0 %; incl PFC ≈ 97.0 % |

Heatsink sized for 600 W + 150 W PFC losses = ~750 W total at 55 °C ambient. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]].

---

## 7. Light-Load Behavior

### 7.1 Phase-Shedding (Supervisor-Controlled)

Below 33 % load (10 kW aggregate), the supervisor sheds legs:

| Load | Legs active | Phase assignment | Efficiency kept |
|---|---|---|---|
| >20 kW | 3 | 0° / 120° / 240° | ≥ 97 % |
| 10–20 kW | 2 | 0° / 180° (opposite phase, still cancels 1st harm) | ≥ 96 % |
| <10 kW | 1 | Solo | ≥ 94 % |

Transition hysteresis prevents leg-shedding oscillation at the boundaries. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/04-DAB Light-Load Mode]].

### 7.2 Adaptive F_sw

Within each active leg, F_sw slews from 100 kHz (full load) to 230 kHz (light load) to preserve ZVS.

### 7.3 Standby

Below ~200 W demand, all legs disabled; module enters standby. Aux supplies continue (~5 W/leg + supervisor + PFC auxiliary ≈ 20 W standby). Target <8 W standby is achievable with aux-supply rail sequencing (disable 2/3 leg-aux rails in standby).

---

## 8. Related Documents

- [[17-Microchip 11kW DAB Reference Design]] — DS70005603A §2 + §4.6 source material
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/02-Magnetics Design]] — Payton 63166 + 63296, L_total = 77 µH
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] — Loss budget integration, heatsink sizing
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/05-EMI Filter Design]] — Capacitor sizing with triplen cancellation
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] — Supervisor + leg PWM control partition
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/sim/DAB/dab_3leg_efficiency_map]] — Python efficiency model

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial — 3-phase DAB SPS, ZVS boundary, circulating current |
| 0.8 | 2026-03-12 | Manas Pradhan | Polymorphic single-phase: PWM duty-cycle, no ZVS map needed |
| **1.0** | **2026-04-22** | **Manas Pradhan** | **3-leg interleaved DAB per DS70005603A × 3.** SPS power equation. Triplen harmonic cancellation analysis. Per-leg efficiency map extended to 900 V. Phase-shedding light-load strategy. |
