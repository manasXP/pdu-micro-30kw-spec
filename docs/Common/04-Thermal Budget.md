---
tags: [PDU, thermal, cooling, loss-budget, forced-air, SiC, DAB, 3-leg-interleave, Microchip]
created: 2026-02-22
updated: 2026-04-22
status: approved
---

# Thermal Budget — 30 kW PDU

> [!summary] Key Results
> Total module loss at 30 kW: **~750 W** (96.0 % system efficiency). Breakdown: ~150 W PFC (MSCSICPFC/REF5 discrete SiC, η ≈ 99 % at 30 kW — refresh in Rev 0.9 BOM retained) + ~600 W DC-DC (3× DAB legs × ~200 W each). Shared ~500 × 320 mm aluminum extrusion heatsink dissipates the combined load at 55 °C ambient with the cabinet fan tray (4× 120 mm, ~200 CFM rear-to-front). Hottest junction: per-leg secondary MOSFET at ~95 °C (well below 175 °C T_j_max of MSC025SMA120B4 → 80 °C margin). Per-leg thermal pockets isolate leg-to-leg thermal cross-talk. Heatsink base **T_hs ≈ 75 °C** at full load.

> [!info] Reference Sources
> - PFC: [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/PFC/10-Microchip Vienna PFC Reference Design]] (MSCSICPFC/REF5, DS50002952B)
> - DC-DC: [[17-Microchip 11kW DAB Reference Design]] (DS70005603A §3 key features incl. per-leg heatsinks)

> [!warning] Rev 1.0 migration note
> Replaces Rev 0.8 Polymorphic single-TX DC-DC budget (~420 W PFC + ~320 W Polymorphic DC-DC). The 3-leg DAB has higher *per-FET* loss × 24 FETs vs 4 FETs, but enjoys active-secondary ZVS across most of range (vs diode Vf drops in Polymorphic). Net DC-DC loss rises ~250 W but system η rises ~1 pp to ~97 % system peak because DC-DC peak η rises from ~97 % to ~98 %.

---

## 1. Design Constraints

| Parameter | Value |
|-----------|-------|
| Rated power | 30 kW per module |
| Module envelope | 480 × 340 × 120 mm (Rev 1.0 bumped from 440 × 320 × 120) |
| Module volume | ~19.6 L |
| Max ambient | 55 °C full load |
| Cooling method | Forced air, rear-to-front, cabinet fan tray (no per-module fans) |
| Fan noise (cabinet) | ≤ 65 dB |
| Weight target | ~12–14 kg (Rev 1.0 bumped from ~10–12 kg) |
| System efficiency spec | > 97 % peak |
| MTBF target | > 120 000 h |

Loss calculation approach: per-component bottom-up → thermal resistance network (junction → case → TIM → heatsink → ambient).

---

## 2. System Loss Summary

### 2.1 Module-Level Rollup at 30 kW / 750 V bus / 750 V out / 40 A

| Block | Loss (W) | Efficiency |
|---|---|---|
| PFC (Vienna, MSCSICPFC/REF5) | ~150 | 99.0 % (measured 98.6 % peak; ~99 % at unity) |
| DC-DC Leg A (DAB, DS70005603A) | ~200 | 98.0 % |
| DC-DC Leg B (DAB, DS70005603A) | ~200 | 98.0 % |
| DC-DC Leg C (DAB, DS70005603A) | ~200 | 98.0 % |
| AC-Entry / EMI filter | ~10 | ≥ 99.9 % |
| Aux supplies (all primary + secondary) | ~20 | — |
| **Total module loss** | **~780 W** | **System η ≈ 96.2 %** |

At the peak efficiency operating point (V_OUT ≈ 750 V, 30 kW) system η reaches ~97 %. Below 500 V output, DC-DC η dips to ~95 % at 300 V (current-limited region, ~18 kW — so absolute loss is ~900 W but constraint is not thermal since total is lower).

---

## 3. PFC Thermal Budget (MSCSICPFC/REF5, Rev 0.9 retained)

Unchanged from Rev 0.9. Discrete 6× 700 V mSiC MOSFETs + 12× 1200 V mSiC Schottky diodes per DS50002952B. Each device dissipates ~6–10 W at 30 kW / 140 kHz. 18 TO-247-style packages on the shared heatsink. Junction temp ~85–95 °C at 55 °C ambient, T_hs ≈ 70 °C.

Refer to [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/PFC/10-Microchip Vienna PFC Reference Design]] for device-level thermal model.

---

## 4. DC-DC Thermal Budget — Per-Leg (DAB, DS70005603A)

### 4.1 Per-Leg Loss Breakdown at 10 kW / 100 kHz / 750 V unity

From [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/DAB/03-DAB Power Transfer Analysis]] §6:

| Loss source | Per-leg (W) | Per-device (W) | Notes |
|---|---|---|---|
| Primary FB conduction | 40 | 10 | 4× MSC025SMA120B4 @ 13 A RMS, 25 mΩ |
| Secondary FB conduction | 40 | 10 | 4× MSC025SMA120B4 @ 13 A RMS, 25 mΩ |
| Primary FB switching | 10 | 2.5 | Residual hard-switch near ZVS boundary |
| Secondary FB switching | 10 | 2.5 | Same |
| Main TX core + copper | 75 | — | Payton 63166 (300 W rated) |
| Shim inductor core + copper | 18 | — | Payton 63296 (30 W rated) |
| Gate drive | 3 | — | 8× MCP14C1SS050 |
| Aux supply (primary flyback + 5 V buck + 3V3 LDO) | 5 | — | UCC28600 + MIC2176 + MCP1801 |
| **Per-leg total** | **~200 W** | — | Per-leg η ≈ 98.0 % |

### 4.2 Per-Device Junction Temperature (per leg)

MSC025SMA120B4 (1200 V, 25 mΩ, TO-247-4):
- T_j_max = 175 °C
- R_th(j-c) = 0.35 °C/W
- TIM: Sil-Pad 1500 or equivalent, R_th(c-hs) ≈ 0.3 °C/W
- Heatsink base T_hs ≈ 75 °C (see §5)
- T_j = T_hs + P_dev × (R_th(j-c) + R_th(c-hs)) = 75 + 12.5 × 0.65 ≈ **83 °C**

**Margin: 92 °C to T_j_max.** Ample headroom for 60 °C ambient derate scenarios.

### 4.3 Transformer and Inductor Thermal

Payton 63166 TX rated for 300 W loss ceiling. Actual ~75 W per leg at 100 kHz unity → surface temperature ~85 °C (direct thermal contact to heatsink plate via mounting plate). Well within 125 °C safe operating temperature for ferrite.

Payton 63296 shim rated for 30 W. Actual ~18 W. Surface ~75 °C. Same thermal path.

---

## 5. Heatsink Thermal Analysis

### 5.1 Sizing (500 × 320 mm)

Total load: 150 W (PFC) + 600 W (DC-DC) = ~750 W.

Required R_th(hs-amb) at 55 °C ambient with target T_hs ≈ 75 °C:

```
R_th(hs-amb) ≤ (75 − 55) / 750 = 0.027 °C/W
```

Achievable with a black-anodized aluminum extrusion 500 × 320 × 40 mm fin profile (~0.02 °C/W at 200 CFM forced convection). Cabinet fan tray (4× 120 mm, ~200 CFM) provides the flow.

### 5.2 Load Distribution Across Heatsink

```
    ┌─ Heatsink 500 × 320 mm ───────────────────────────────────────┐
    │                                                               │
    │  PFC-02 (~150 W)              DCDC-02 (~600 W)                │
    │  ┌─────────────┐   ┌────────────────────────────────────┐     │
    │  │ 18 devices  │   │  Leg A    │    Leg B     │  Leg C  │     │
    │  │ (6 M + 12 D)│   │ ~200 W    │   ~200 W     │ ~200 W  │     │
    │  │ ~150 W tot  │   │ (8 FET+TX+sh)│ (8 FET+TX+sh)│ (...)  │     │
    │  └─────────────┘   └────────────────────────────────────┘     │
    │                                                               │
    │  ─── Airflow direction (rear → front) ──→                     │
    └───────────────────────────────────────────────────────────────┘
```

Rear-most devices see coolest air; front-most see air pre-heated by upstream loss. Per-leg arrangement puts all three legs in parallel along airflow direction (not in series) — each leg sees independent 55 °C ambient. This prevents worst-case pre-heating.

### 5.3 Fan Tray Sizing

4× 120 mm PWM axial fans in the cabinet fan tray (shared across 5 modules in 150 kW cabinet).
- Per-module airflow: ~40 CFM (200 CFM ÷ 5).
- Pressure drop across heatsink: ~0.1 in H₂O.
- Acoustic: ~62 dB @ 1 m at full RPM; throttleable by PWM to ~55 dB at half-load.

### 5.4 Derating

At 60 °C ambient:
- T_hs = 60 + 0.027 × 750 = 80 °C
- T_j = 80 + 0.65 × 12.5 = 88 °C (still 87 °C margin)

Full 30 kW output maintained up to ~65 °C ambient with fan-tray RPM boost.

---

## 6. Inter-Leg Thermal Cross-Coupling

The 3 DAB legs share one heatsink plate. Concerns:
- **Heatsink lateral gradient:** With 200 W/leg, lateral ΔT along the 500 mm plate is ~5 °C — negligible.
- **Copper plane bypass:** Each leg's primary + secondary SiC FETs sit within a ~150 × 200 mm pocket on the DCDC-02 PCB. The PCB's inner copper planes are split per leg to limit ground-bounce coupling; they are **not** used as thermal spreaders between legs.
- **Fault isolation:** If Leg A shorts and conducts 60 A through a FET for 200 ms before OCP trips, its transient ΔT(FET junction) ≈ 60 °C — local but not adjacent-leg. Thermal mass of heatsink absorbs within 1–2 s.

---

## 7. Transient Thermal — Startup and Load Steps

### 7.1 Soft Start

1 V/ms slew per DS70005603A §2 (user-note). Full 0 → 900 V ramp = 900 ms. Leg currents ramp linearly from 0 → nominal; losses ramp from 0 → 200 W/leg over ~1 s. Thermal time constant of heatsink ~30 s → no transient overshoot.

### 7.2 Load Step (0 → 30 kW in <10 ms)

Possible during fast charging session initiation. Per-FET transient:
- P_dev jump: 0 → 12.5 W in <10 ms
- Device thermal time constant τ_dev ≈ 100 ms
- T_j rise during 10 ms: ΔT ≈ 0.1 °C (negligible)

Heatsink steady-state reached in ~30 s. Fan tray PWM preemptively ramps based on supervisor-commanded power setpoint.

### 7.3 Load Step-Down (30 → 0 kW)

Thermal decay τ ≈ 30 s. Hot-pull-down fault scenarios handled by aux supply + fan tray continuing to run for ≥60 s after last load.

---

## 8. Derating Map

| Ambient (°C) | Max module P (kW) | Fan RPM | T_hs (°C) | T_j (worst) (°C) |
|---|---|---|---|---|
| 25 | 30 | 50% | 45 | 55 |
| 40 | 30 | 75% | 60 | 70 |
| 55 | 30 | 100% | 75 | 85 |
| 60 | 30 | Boost | 80 | 90 |
| 65 | 30 | Boost | 85 | 95 |
| 70 | 25 | Max | 85 (cap) | 95 (cap) |

## 9. Related Documents

- [[17-Microchip 11kW DAB Reference Design]] — Per-leg thermal assumptions
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/Common/04-SiC Device Thermal Parameters]] — MSC025SMA120B4 R_th and SOA
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/DAB/03-DAB Power Transfer Analysis]] — Loss source breakdown
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/10-Mechanical Integration]] — Heatsink physical + mounting

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial — 3-phase DAB 24-FET thermal |
| 0.8 | 2026-03-12 | Manas Pradhan | Polymorphic single-TX DC-DC (~320 W) + MSCSM120VR1M16CTPAG PFC |
| 0.9 | 2026-04-21 | Manas Pradhan | PFC migrated to MSCSICPFC/REF5 discrete — PFC numbers flagged for refresh |
| **1.0** | **2026-04-22** | **Manas Pradhan** | **3-leg DAB DC-DC per DS70005603A × 3 (~600 W).** Heatsink upsized 400 × 280 → 500 × 320 mm. Per-leg thermal pockets. Derating map refreshed. |
