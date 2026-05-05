---
tags: [PDU, topology, Vienna, DAB, 3-phase-interleave, diagram, SiC, Microchip, MSCSICPFC-REF5, DS70005603A, dsPIC33AK, dsPIC33CK]
created: 2026-02-24
updated: 2026-04-22
status: approved
---

# Topology Diagrams — Vienna PFC + 3-Leg Interleaved DAB

> [!summary]
> Visual topology diagrams for the two power stages of the 30 kW PDU: Vienna Rectifier PFC (AC-DC) and **3-Leg Interleaved Dual Active Bridge** (DC-DC) per Microchip 11 kW DAB Demo × 3. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] for design rationale.

> [!info] Excalidraw Diagrams
> Interactive visual versions:
> - [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/diagrams/Common/Excalidraw/PDU Topology Overview]] — full system overview
> - [[Vienna Rectifier Single Phase Detail]] — per-phase Vienna T-type detail (MSCSICPFC/REF5, DS50002952B)
> - [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/diagrams/DAB/Excalidraw/DAB Single Phase Detail]] — per-leg DAB detail (DS70005603A)
> - [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/diagrams/Excalidraw/DAB 3-Leg Interleave]] — 3-leg interleave with 120° phasing

---

## 1. AC-DC Stage: Vienna Rectifier PFC

```
          3-Phase AC Input (260–530 VAC)
          ─────────────────────────────
              A         B         C
              │         │         │
         ┌────┴────┬────┴────┬────┴────┐
         │   EMI Filter (2-stage LC)   │
         └────┬────┴────┬────┴────┬────┘
              │         │         │
              │         │         │
    ──────────┼─────────┼─────────┼──────────────────── DC Bus + (Vbus/2)
    │         │         │         │                   │
    │    ┌────┴────┐┌───┴────┐┌───┴────┐              │
    │    │  D1a    ││  D2a   ││  D3a   │           ───┴───
    │    │  ↓  ↑   ││  ↓  ↑  ││  ↓  ↑  │           ───┬─── C_bus+
    │    │ D1b     ││ D2b    ││ D3b    │              │
    │    │    │    ││    │   ││    │   │              │
    │    │  ┌─┴─┐  ││  ┌─┴─┐ ││  ┌─┴─┐ │        ──────── DC Bus Mid (0V)
    │    │  │S1a│  ││  │S2a│ ││  │S3a│ │              │
    │    │  │ ↕ │  ││  │ ↕ │ ││  │ ↕ │ │           ───┴───
    │    │  │S1b│  ││  │S2b│ ││  │S3b│ │           ───┬─── C_bus-
    │    │  └─┬─┘  ││  └─┬─┘ ││  └─┬─┘ │              │
    │    │    │    ││    │   ││    │   │              │
    │    │  D1c    ││  D2c   ││  D3c   │              │
    │    │  ↓  ↑   ││  ↓  ↑  ││  ↓  ↑  │              │
    │    │  D1d    ││  D2d   ││  D3d   │              │
    │    └────┬────┘└───┬────┘└───┬────┘              │
    │         │         │         │                   │
    ──────────┼─────────┼─────────┼──────────────────── DC Bus - (−Vbus/2)


    Per MSCSICPFC/REF5 (DS50002952B): discrete SiC power stage (no module)
    ┌───────────────────────────────────────────────────┐
    │  Phase A          Phase B          Phase C        │
    │  S1a─┐─S1b       S2a─┐─S2b       S3a─┐─S3b        │   6× 700 V mSiC MOSFETs
    │      ├─→Mid          ├─→Mid          ├─→Mid       │
    │  D1a─┤─D1b       D2a─┤─D2b       D3a─┤─D3b        │  12× 1200 V mSiC SBDs
    │  D1c─┘─D1d       D2c─┘─D2d       D3c─┘─D3d        │
    │   (all discrete — per DS50002952B reference BOM)  │
    └───────────────────────────────────────────────────┘

    Output: DC Bus 750 VDC nominal (split ±375V), regulated
    Control: dsPIC33AK DSC (single-core, DP-FP), PG1–PG3, dq-frame current loops @ 140 kHz
```


**Operating principle:** Each phase connects to the DC bus midpoint through a bidirectional switch pair (back-to-back MOSFETs). The diode bridges route current to the positive or negative bus rail based on the AC polarity. Three-level switching means each device blocks only V_bus/2 (~400 V), reducing dV/dt and EMI.

### 1.1 Key Specifications

| Parameter | Value |
|-----------|-------|
| Topology | 3-phase Vienna rectifier (boost-type, 3-level) |
| Reference design | Microchip MSCSICPFC/REF5 (DS50002952B) |
| DC bus voltage | **750 VDC** nominal (regulated, split ±375 V). Full-power range 700–850 V. |
| Active switches | 6× Microchip 700 V mSiC MOSFETs (discrete) |
| Rectifier diodes | 12× Microchip 1200 V mSiC Schottky diodes (discrete) |
| Switching frequency | 140 kHz |
| Effective ripple frequency | 280 kHz (3-level doubling) |
| Peak efficiency | 98.6% at 30 kW (measured on MSCSICPFC/REF5) |
| Controller | dsPIC33AK DSC (single-core, double-precision FP, integrated CAN-FD) |

---

## 2. DC-DC Stage: 3-Leg Interleaved Dual Active Bridge

Three single-phase DAB legs, each per Microchip 11 kW DAB Demo (DS70005603A), share the DC bus on the input and the DC output capacitor bank on the output. PWM clocks are phase-shifted 0° / 120° / 240° by the supervisor. Each leg delivers ~10 kW; total module 30 kW.

### 2.1 Per-Leg Schematic (per DS70005603A §2.2, Figure 2-2)

```
          DC Bus (~750 V)                                                           DC Output (150–900 V)
         ┌──────┤├──────┐           Primary FB            Secondary FB              ┌──────────────┐
         │    C_bus      │                                                          │              │
    ┌────┴────┐     ┌────┴────┐       ┌────────┐                   ┌────────┐       ┌────┴────┐    ┌────┴────┐
    │ Dp1 (SiC)│    │ Dp2(SiC)│      │  V1(t) │                   │  V2(t) │      │  Ds1(SiC)│   │ Ds2(SiC)│
    │ (MSC025) │    │ (MSC025)│   ┌──┤        │──L_shim──┬──┬─────┤        ├──┐   │ (MSC025) │   │ (MSC025)│
    ├─────────┤    ├─────────┤    │  │   n:1  │  47 µH   │  │     │        │  │   ├─────────┤   ├─────────┤
    │Dp1'(SiC)│    │Dp2'(SiC)│    │  │  TX63166│          │  │     │        │  │   │Ds1'(SiC)│   │Ds2'(SiC)│
    │ (MSC025)│    │ (MSC025)│   │  │ 2mH/30µH│   GND_P  │  │     │        │  │   │ (MSC025)│   │ (MSC025)│
    └────┬────┘    └────┬────┘    │  └────────┘          │  │     └────────┘  │   └────┬────┘   └────┬────┘
         │              │          └─────────────────────┘  └───────────────────┘       │              │
         └──────────────┘                                                                └──────┬───────┘
              GND_P                                                                        C_out (shared)
                                                                                                │
                                                                                             GND_S
              ←── Primary side (referenced to DC bus −) ──→    ←── 4 kV reinforced isolation ──→    ←── Secondary (floating, battery ref) ──→
```

### 2.2 3-Leg Interleave (Bus-Paralleled, 120° Phase-Shifted)

```
    PFC DC Bus (750 V) ─────┬────┬────┬─────────────────── DC Output (150–900 V)
                            │    │    │                      ▲
                        ┌───┴────┴────┴───┐                  │
                        │                 │                  │
                     ┌──┴──┐           ┌──┴──┐           ┌──┴──┐
                     │ Leg │           │ Leg │           │ Leg │
                     │  A  │           │  B  │           │  C  │
                     │ φ=0°│           │φ=120│           │φ=240│
                     │10 kW│           │10 kW│           │10 kW│
                     │     │           │     │           │     │
                     │DS700│           │DS700│           │DS700│
                     │05603│           │05603│           │05603│
                     │  A  │           │  A  │           │  A  │
                     └──┬──┘           └──┬──┘           └──┬──┘
                        │                 │                  │
                        └────┬────┬───────┴──────┬──┬────────┘
                             │    │              │  │
                        dsPIC33CK    CAN-FD + SPI    dsPIC33CK
                        (Leg A,        Supervisor        (Leg C,
                         B, C)      (120° phase dist)     etc.)

    Output waveform: I_out(t) = I_A(t − 0°/ω) + I_B(t − 120°/ω) + I_C(t − 240°/ω)
                   → 1st + 2nd harmonic at F_sw cancel (triplen)
                   → ripple fundamental at 3 × F_sw (≈ 300 kHz)
                   → ~60% reduction in output cap RMS current vs single-phase
```

### 2.3 SPS Power Transfer (per DS70005603A §2.2, Equation 2-5)

```
              Primary       Secondary
              square         square
                │              │
      ┌─────────┘              └─────────┐
      │                                   │
      │     V1(t)                V2(t)    │
      │   ┌─────┐              ┌─────┐    │
      │   │     │              │     │    │
    ──┤   │     │       θ      │     │    ├──
      │ ──┘     └── ←─────────→│     └──  │
      │                         │          │
      │     ▲                   ▲          │
      │     │                   │          │
      │     └── dP1 drives dP2 ─┘          │
      │                                    │
      └────────────────────────────────────┘

              nV_BUS·V_OUT
        P =  ────────────── · D (1 − D)        D = θ/π = phase-shift duty
             2 · F_sw · L

        L = L_leakage + L_shim = 30 µH + 47 µH = 77 µH (per leg, per DS70005603A §4.5-4.6)
        F_sw = 100 kHz nominal (65–230 kHz adaptive for ZVS)
        n = 20:14 ≈ 1.43 (Payton 63166)

        At 10 kW, V_BUS=750 V, V_OUT=750 V, F_sw=100 kHz → D ≈ 0.2 (θ ≈ 36°)
        Peak power at θ = 90° (D = 0.5); gyrator natural current source
```

### 2.4 Key Specifications

| Parameter | Value |
|-----------|-------|
| Topology | 3 single-phase DAB legs, bus-paralleled, 120° PWM interleave |
| Reference | Microchip 11 kW dsPIC33 DAB Demo (DS70005603A) — per leg |
| Per-leg power | 10 kW nominal, 11 kW peak |
| Input | 700–850 VDC (750 V nominal), from Vienna PFC |
| Output | 150–900 VDC, 0–60 A |
| Per-leg primary FETs | 4× MSC025SMA120B4 (active FB) |
| Per-leg secondary FETs | 4× MSC025SMA120B4 (active FB; enables HW-bidirectional) |
| Gate drivers | 8× MCP14C1SS050 (per leg, isolated) |
| Main transformer | 1× Payton 63166 per leg (20:14, 2 mH, 30 µH leakage, 4 kV) |
| Shim inductor | 1× Payton 63296 per leg (47 µH, 31 A peak) |
| Switching frequency | 100 kHz nominal (65–230 kHz adaptive) |
| Modulation | SPS (single phase shift) baseline |
| Per-leg peak efficiency | ~98% |
| Per-leg controller | dsPIC33CK256MP506 (secondary only; V_BUS via supervisor CAN-FD relay from PFC) |
| DC-DC supervisor | 1× dsPIC33CK256MP506 (CC/CV, leg arbitration, 120° sync) |
| Isolation | 4 kV reinforced per leg (primary ↔ secondary) |

---

## 3. Full System Signal Flow

```
3φ AC ──► EMI ──► Vienna PFC ──► DC Bus ──┬─► DAB Leg A (φ=0°)   ──┐
260-530V  Filter   (dsPIC33AK)     750V    │                        │
                   PF≥0.99                 ├─► DAB Leg B (φ=120°) ──┼─► DC Out
                   η 98.6% peak            │                        │   150-900V
                   (MSCSICPFC/REF5)        └─► DAB Leg C (φ=240°) ──┘   30 kW, ≤60 A
                                                                        η ~97% system
                                                                        (DS70005603A ×3)
```

### 3.1 Key Design Points

- **Vienna PFC** unchanged from Rev 0.9 — discrete SiC per MSCSICPFC/REF5 (DS50002952B), dsPIC33AK. Bus setpoint bumped to 750 V to match DAB nominal.
- **DC-DC** is three single-phase DAB legs — each leg is a near-verbatim copy of the Microchip 11 kW dsPIC33 DAB Demo (DS70005603A). Bus-paralleled on both DC sides.
- **120° phase-shift** cancels 1st and 2nd harmonics on DC bus input current and output current — input/output capacitor RMS current reduced ~60% vs single-phase.
- **Active primary + active secondary** per leg (SiC FETs on both sides) → SPS phase-shift modulation → ZVS across most of load range → ~98% peak efficiency per leg.
- **Output 150–900 VDC** covers both 400 V-class EVs (Model 3/Y, Leaf, ID.3/4) and 800 V-class EVs (Ioniq 5/6, EV6, Taycan, EQS, i7).
- **Hardware is bidirectional** (DAB active secondary); current firmware scope is unidirectional only.
- **Degraded mode:** single-leg fault → continue at 20 kW on remaining two legs, supervisor FSM-arbitrated.

---

## 4. Related Documents

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] — Full trade study and design rationale (Rev 3.0)
- [[17-Microchip 11kW DAB Reference Design]] — DS70005603A authoritative reference anchor
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] — Rev 1.0 verdict reversal
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/02-Magnetics Design]] — Per-leg TX + shim inductor design
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/DAB/03-DAB Power Transfer Analysis]] — SPS math + 3-leg ripple analysis
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] — Loss breakdown and cooling design
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/05-EMI Filter Design]] — Input EMI filter for EN 55032 Class B
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] — PFC + DC-DC supervisor + 3 leg slaves

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-24 | Manas Pradhan | Initial draft — topology diagrams for Vienna PFC and 3-phase interleaved DAB |
| 0.2 | 2026-03-12 | Manas Pradhan | **Polymorphic DC-DC migration:** Replaced 3-phase DAB with Asymmetric Dual Full-Bridge. |
| 0.3 | 2026-04-21 | Manas Pradhan | **PFC re-spec to MSCSICPFC/REF5 (DS50002952B):** discrete 6× 700 V mSiC + 12× 1200 V mSiC SBDs + dsPIC33AK. |
| **1.0** | **2026-04-22** | **Manas Pradhan** | **DC-DC re-migrated to 3-leg interleaved DAB per DS70005603A × 3.** Per-leg schematic, 120° interleave diagram, SPS power-transfer diagram added. Bus 700→750 V. Output 150–650 V → 150–900 V. |
| **1.1** | **2026-04-22** | **Manas Pradhan** | Per-leg controller table row updated: dropped PIC16F1764 primary V_BUS sense. Rev 1.1 removes 3× PIC16F1764 + associated V_BUS opto chain; V_BUS now via PFC intra-module CAN-FD broadcast. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] §4.3. |
