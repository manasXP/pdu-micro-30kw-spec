---
tags: [PDU, topology, design-decision, SiC, EV-charging, DAB, 3-phase-interleave, Microchip, dsPIC33AK, dsPIC33CK]
created: 2026-02-21
updated: 2026-04-22
status: approved
---

# Topology Selection — 30 kW PDU for DC Fast Charging

> [!summary] Decision (Rev 3.0)
> **Vienna Rectifier (PFC) + 3-Leg Interleaved Dual Active Bridge (DC-DC)**
> Hardware-bidirectional, firmware-unidirectional, all-Microchip SiC. Reference baselines:
> - **PFC** — Microchip **MSCSICPFC/REF5 (DS50002952B)**: discrete 700 V mSiC MOSFETs + 1200 V mSiC Schottky diodes, **dsPIC33AK** DSC (double-precision FP, integrated CAN-FD). 750 V nominal DC bus.
> - **DC-DC** — three single-phase DAB legs per Microchip **11 kW dsPIC33 DAB Demonstration Application (DS70005603A)**, bus-paralleled, PWM phase-shifted 120°, ~10 kW/leg. Per leg: 8× MSC025SMA120B4 active H-bridges, Payton 63166 main TX + Payton 63296 shim inductor, **dsPIC33CK256MP506** secondary-side controller. One additional dsPIC33CK256MP506 supervises. V_BUS consumed from PFC intra-module CAN-FD broadcast (Rev 1.1 — no per-leg primary-side sense MCU; see §4.5).

## 1. Design Requirements

From [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-TCC/Testing/__init|Testing Test Plan]] and authoritative [[__Workspaces/Energy/PDU/VISION|VISION.md]]:

| Parameter | Specification |
|-----------|--------------|
| Input voltage | 260–530 VAC, 3-phase + PE |
| Input current | ≤60 A per module |
| Input frequency | 45–65 Hz |
| Power factor | ≥0.99 |
| THDi | ≤5% at full load |
| Output voltage | **150–900 VDC** (covers both 400 V- and 800 V-class EVs) |
| Output current | 0–60 A |
| Rated power | 30 kW constant power from ~500 V to 900 V; current-limited below 500 V (18 kW @ 300 V, 9 kW @ 150 V) |
| Peak efficiency | >97% system (target >98% DC-DC per DS70005603A) |
| Voltage accuracy | ±0.5% |
| Current accuracy | ±1% |
| Output ripple | <0.5% RMS (triplen-cancelled by 120° interleave) |
| Soft start | ≤6 s, 1 V/ms max slew per DS70005603A |
| Stacking | 5 modules via CAN-FD bus, ≤5% current imbalance |
| Dimensions | ~480 × 340 × 120 mm, ~12–14 kg |
| Cooling | Forced air, ≤65 dB |
| Temperature | −30°C to +55°C full load |
| Standards | IEC 61851-23 (up to 900 V), UL 2202, CE |
| Power flow | **Firmware: unidirectional.** Hardware: bidirectional (DAB active secondary enables V2G as firmware-only future SKU) |
| Controllers | dsPIC33AK (PFC, per MSCSICPFC/REF5) + 1× dsPIC33CK256MP506 (DC-DC supervisor) + 3× dsPIC33CK256MP506 (per-leg slaves). Module total 5 MCUs. V_BUS distributed on intra-module CAN-FD (no per-leg primary aux) |

## 2. Architecture Overview

See also: [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/00-Topology Diagrams]] for ASCII schematics.

![[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/diagrams/Common/Excalidraw/PDU Topology Overview]]

```
3φ AC ──► EMI Filter ──► Vienna Rectifier (PFC) ──► DC Bus (~750V) ──┬─► DAB Leg A (10 kW, φ=0°) ────┐
  260-530V                 PF≥0.99, THD≤5%                            │                               │
                           η 98.6% peak                               ├─► DAB Leg B (10 kW, φ=120°) ──┼─► DC Output
                           (MSCSICPFC/REF5)                           │                               │   150-900V
                                                                      └─► DAB Leg C (10 kW, φ=240°) ──┘   0-60A
                                                                                                          30 kW
      ┌─────────────────────────────────────┐       ┌──────────────────────────────────────────────┐
      │  dsPIC33AK (PFC, MSCSICPFC/REF5)    │       │  DC-DC supervisor (dsPIC33CK256MP506)        │
      │  dq current loops, DP-FP            │       │  CC/CV outer loop, setpoint arbitration      │
      │  Bus V outer loop (750 V)           │◄─────►│  120° phase-offset distribution to 3 legs    │
      │  SRF-PLL, NP balance                │ CAN-FD│  CAN-FD master (intra-module) + slave to PFC │
      │  System FSM, CAN-FD inter-module master     └──────────────────────────────────────────────┘
      └─────────────────────────────────────┘              │    │    │  CAN-FD (intra-module)
                                                           ▼    ▼    ▼
                                        ┌──────────────────────────────────────────┐
                                        │ Leg A / B / C — dsPIC33CK256MP506 each:  │
                                        │  SPS phase-shift PWM (PG1–PG4), ~100 kHz │
                                        │  Inner current loop, ZVS monitoring       │
                                        │  V_BUS from CAN-FD (supervisor relay)    │
                                        └──────────────────────────────────────────┘
```

## 3. PFC Stage — Vienna Rectifier

### 3.1 Why Vienna

See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/PFC/01-3-Phase PFC Topology Selection]] for the full trade study. Summary:

| Topology | Efficiency | Switches | Bidirectional | EMI | Risk |
|----------|-----------|----------|---------------|-----|------|
| **Vienna Rectifier** | **98.0–98.6%** | 6 MOSFETs + 12 diodes | No | Low (3-level) | **Lowest** |
| B6 Active Bridge | 98.0–98.5% | 6 MOSFETs | Yes | Higher (2-level) | Low |
| Swiss Rectifier | 96.5–97.5% | 8+ switches + 12+ diodes | No | Lowest | High |
| Two-Level VSI | 98.0–98.5% | 6 MOSFETs | Yes | Higher (2-level) | Low |

**Decision: Vienna Rectifier.** PFC-stage bidirectional capability is not required — the DAB active secondary handles output-side bidirectional independently, and a future V2G SKU would require a separate PFC topology change (and is explicitly out of scope for this programme). The Vienna's 3-level switching advantage (lower EMI filter size, lower dV/dt, simpler control) makes it the clear choice for unidirectional 30 kW charger modules, and every major SiC vendor ships a reference design around it.

### 3.2 Operating Principle

Unchanged from prior revision — 3-phase, 3-level boost PFC, split DC bus, ~750 V setpoint (bumped from 700 V to match the DAB reference nominal). See DS50002952B.

### 3.3 Key Specifications

| Parameter | Value |
|-----------|-------|
| Topology | 3-phase Vienna rectifier (boost-type, 3-level) |
| Reference design | **Microchip MSCSICPFC/REF5, DS50002952B** |
| DC bus voltage | **750 VDC** nominal (regulated, split ±375 V). Full-power input range 700–850 V per DS70005603A. |
| Active switches | 6× Microchip 700 V mSiC MOSFETs (discrete, per DS50002952B) |
| Rectifier diodes | 12× Microchip 1200 V mSiC Schottky barrier diodes (discrete) |
| Gate driver | Isolated SiC-compatible drivers, 6 channels (per reference design) |
| Switching frequency | 140 kHz |
| Effective ripple frequency | 280 kHz (3-level doubling) |
| Peak efficiency | 98.6% at 30 kW (measured on MSCSICPFC/REF5) |
| Controller | dsPIC33AK DSC (single-core, double-precision FP) |
| Firmware | Microchip MSCSICPFC/REF5 reference firmware (dsPIC33AK port) |

### 3.4 Design Considerations

- **Bus setpoint 700 → 750 V.** Matches the DS70005603A nominal input (750 V nom, 700–850 V full-power). Minimum change to PFC firmware (setpoint constant). Bus capacitors and Vienna ratings are unchanged (already sized for ~800 V peak).
- **DC bus ripple.** The 3-leg interleaved DAB draws bus current with triplen harmonic cancellation — this *reduces* DC bus capacitor ripple stress vs the prior single-phase Polymorphic load, and vs the prior 3-phase DAB design with less coordinated interleave. Link to [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/DAB/03-DAB Power Transfer Analysis]] §3-leg ripple cancellation.
- **Discrete SiC power stage** (unchanged): 6× 700 V mSiC + 12× 1200 V mSiC Schottky per DS50002952B.
- **EMI filter** (unchanged): 140 kHz switching, harmonics > 150 kHz CISPR band start.
- **Reference**: [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/PFC/10-Microchip Vienna PFC Reference Design]].

## 4. DC-DC Stage — 3-Leg Interleaved Dual Active Bridge

### 4.1 Why 3-Leg Interleaved DAB

See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] Rev 1.0 for the reversal rationale and [[17-Microchip 11kW DAB Reference Design]] for the authoritative per-leg reference. Summary:

| Topology | Peak η | V_out range | V2G | Soft Switching | Complexity | Cost | Ref design |
|----------|--------|-------------|-----|----------------|------------|------|-----------|
| **3-Leg Interleaved DAB** (DS70005603A × 3) | **~98%** | **150–900 V** | **HW-ready** | ZVS all switches | Medium-High | High | **Turnkey per leg** |
| Asymmetric FB (Polymorphic, DS00005741A) | ~97% | 150–650 V | None | ZVS primary | Low | Lowest | Turnkey |
| CLLC Resonant | >98% | Adequate | Yes | ZVS both sides | High | Medium | Limited |
| Phase-Shifted Full Bridge | 96–97% | Good | None | ZVS primary only | Low | Low | Many |

**Decision: 3-Leg Interleaved DAB.** Selected because:

- **Reference design is now turnkey.** Microchip's 11 kW dsPIC33 DAB Demo (DS70005603A, 2025) de-risks the per-leg design: validated 4 kV isolation, characterized magnetics (Payton 63166 + 63296), complete firmware on dsPIC33CK256MP506, BOM we can lift directly. Using three copies of this as bus-paralleled, 120° phase-shifted legs gives us a 30 kW module with three-per-side redundancy.
- **800 V-class EV market coverage.** Output ceiling of 900 V (per DS70005603A Table 1, max 950 V) covers Hyundai Ioniq 5/6, Kia EV6, Porsche Taycan, Mercedes EQS, BMW i7. 400 V-class EVs (Model 3/Y, Leaf, ID.3/4, Bolt) remain fully supported down to 150 V.
- **Triplen harmonic cancellation.** 120° phase-shift between legs cancels 1st/2nd harmonics on both DC bus and output, reducing input/output capacitor RMS current by ~60% vs a single-leg of equal power. Smaller filters, lower thermal stress, better EMC margin.
- **Hardware-ready V2G.** DAB active secondary makes bidirectional power flow firmware-enabled. We keep V2G out of the current firmware scope, but the hardware does not preclude it — a future SKU can enable V2G at firmware cost only, without PCB changes on the DCDC board (PFC would still need a bidirectional topology for full V2G; see §8).
- **Degraded-mode operation.** If one leg faults, the remaining two continue at 20 kW — module stays on line. A 5-module cabinet degrades 150 kW → 140 kW rather than 120 kW. Meaningful for fleet charging availability.
- **Wide ZVS across load.** SPS modulation achieves ZVS on all 8 FETs across most of the operating region (DS70005603A §2.2). Switching loss is a small fraction of total loss, enabling ~98% peak efficiency.

**Trade-offs accepted:**
- +~$575 DC-DC stage cost vs Polymorphic (24× MSC025SMA120B4 + 3× magnetics + 4× MCUs vs 4× FET + 1× TX + 1× MCU). Module total ~$1,935 @100 vs ~$1,541 (Rev 1.1 saves ~$12–15 vs Rev 1.0 by retiring primary-aux chain).
- Higher firmware complexity (supervisor + 3 leg slaves). Partially mitigated — each leg runs the DS70005603A reference firmware with the primary-side V_BUS sense chain stripped (V_BUS consumed from CAN-FD instead); only the supervisor is new code.
- +40 mm module length / +2 kg weight for larger PCB + heatsink.
- SPS (phase-shift) control is more sensitive to magnetizing current balance than duty-cycle control; DPS/TPS extensions available if needed.

### 4.2 Operating Principle

Each of the three legs is a single-phase Dual Active Bridge per DS70005603A §2.2. An active full-bridge primary applies a square-wave V_1 to the transformer primary at switching frequency F_sw (~100 kHz nominal, 65–230 kHz adaptive). An active full-bridge secondary applies a phase-shifted square-wave V_2 to the transformer secondary. Power transfer is governed by the phase shift θ between V_1 and V_2 through the series inductance L = L_leakage + L_shim.

Power-transfer equation (single phase shift, SPS):

```
P = n · V_BUS · V_OUT · D · (1 − D) / (2 · F_sw · L)
```

where `D = θ/π` is the phase-shift duty ratio, `n` is the transformer turns ratio, and `L` is the total series inductance (leakage + shim). See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/DAB/03-DAB Power Transfer Analysis]] for the derivation.

The three legs share the DC bus on the input and the DC output capacitor bank on the output. Their PWM clocks are synchronized by the supervisor at 120° offsets (0°, 120°, 240°), which cancels triplen harmonics on the shared capacitor currents.

### 4.3 Key Specifications

| Parameter | Value |
|-----------|-------|
| Topology | 3 single-phase DAB legs, bus-paralleled, 120° PWM interleave |
| Per-leg power | 10 kW nominal, 11 kW peak headroom (matches DS70005603A 10.8 kW rating) |
| Input | 750 VDC nominal (700–850 V full-power range per ref) |
| Output | 150–900 VDC, 0–60 A |
| Constant-power region | 500–900 V @ 30 kW (each leg ≈ 10 kW) |
| Current-limited region | <500 V: 60 A cap, derating to 18 kW @ 300 V, 9 kW @ 150 V |
| Per-leg primary MOSFETs | 4× MSC025SMA120B4 (1200 V, 25 mΩ, TO-247-4) |
| Per-leg secondary MOSFETs | 4× MSC025SMA120B4 (same part; active secondary enables DAB + V2G) |
| Per-leg gate drivers | 8× MCP14C1SS050 (isolated, SiC-compatible) |
| Per-leg main transformer | Payton 63166 (20:14, 2 mH primary, 30 µH leakage, 4 kV isolation, 11 kW) |
| Per-leg shim inductor | Payton 63296 (47 µH, 20 A RMS, 31 A peak, 100 kHz nominal) |
| Switching frequency | 100 kHz nominal (65–230 kHz adaptive per DS70005603A) |
| Modulation | SPS (single phase shift) baseline; DPS/TPS optional for extended ZVS |
| Per-leg peak efficiency | ~98% at 750 V in / 750 V out, full load (per DS70005603A) |
| Per-leg controller | dsPIC33CK256MP506 (secondary side only; V_BUS via intra-module CAN-FD from PFC) |
| DC-DC supervisor | 1× dsPIC33CK256MP506 — CC/CV outer loop, 3-leg setpoint arbitration, 120° sync |
| Per-leg isolation | 4 kV reinforced (primary ↔ secondary) |
| Output current sensor | 1× MCR1101-50-3 AMR per leg (battery-side) |

See [[17-Microchip 11kW DAB Reference Design]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/Common/03-Microchip SiC Device Selection]].

### 4.4 Wide Output Voltage Strategy

The 150–900 VDC output range (6:1 ratio) is handled by DAB's native operating principle — the converter is a gyrator (current source) whose output current is proportional to V_BUS / V_OUT × sin(θ). Unity operating point (V_BUS/n = V_OUT) gives peak efficiency; the adaptive F_sw extends ZVS range to moderate load where fixed-frequency SPS would hard-switch.

**500–900 VDC (constant-power region, 30 kW):**
- Supervisor sets θ per-leg to deliver 10 kW each at current load.
- All three legs at equal θ → equal current share (enforced by supervisor outer loop + inner phase-current balance).
- Peak efficiency ~98% around 750 V / full load (unity point).

**150–500 VDC (current-limited, 60 A):**
- Current capped at 60 A, power tapers from 30 kW @ 500 V → 18 kW @ 300 V → 9 kW @ 150 V.
- DAB gyrator behavior handles wide V_OUT natively; no topology pathology.
- F_sw may rise toward 230 kHz at low load to maintain ZVS.

**Output capacitance:** Triplen cancellation from 120° interleave reduces RMS ripple current ~60% vs single-phase of same power → smaller output capacitor bank. Target ~300–500 µF film + electrolytic hybrid to meet <0.5% RMS ripple at 900 V full load.

### 4.5 Design Considerations

- **Leg-level reuse of DS70005603A.** Each leg is a near-verbatim copy of the reference design: schematic, BOM, magnetics, firmware. The programme's engineering effort focuses on the supervisor MCU, the inter-leg phase-sync mechanism (CAN-FD + SPI sync pulse on PCB), and the packaging of three legs onto a single DCDC-02 board + shared heatsink.
- **Primary-side V_BUS sense (Rev 1.1 divergence).** DS70005603A §4.1 specifies a per-leg PIC16F1764 + TLP2770E optocoupler + RC LPF + MCP6V91 chain to couple V_BUS across the isolation barrier. We **omit this chain on all 3 legs** — all three are bus-paralleled on the same 750 V DC link, and the PFC already measures the bus as its own regulation target. V_BUS is broadcast on intra-module CAN-FD by the PFC dsPIC33AK at 1 kHz and relayed to each leg by the supervisor. Savings: 3× MCU + 3× opto + 3× op-amp + XC8 toolchain retired.
- **Magnetizing current balance.** SPS DAB is sensitive to volt-second asymmetry → transformer saturation. Addressed in DS70005603A by trapezoidal modulation + primary-current sense CT (CST2020-100L, 100:1). Each leg retains this circuit.
- **Per-leg 4 kV isolation.** Reinforced isolation per IEC 62368-1 between primary and secondary on each leg. The three legs share GND_S on the secondary; primary-side GND_P is floating per-leg (DC bus reference only).
- **Inter-leg sync.** Supervisor issues a 100 kHz SYNC signal (SPI CS edge + periodic CAN-FD heartbeat) to align leg PWM clocks at 0°/120°/240°. Failure mode: supervisor loss → legs free-run at their local oscillator (~100 kHz) → triplen cancellation degrades but legs continue supplying current → system FSM alerts and derates.
- **Heatsink thermal coupling.** Three legs share one ~500 × 320 mm aluminum extrusion with PFC-02. Per-leg thermal pockets separated to avoid cross-coupling. ~600 W total DC-DC loss budget (~200 W/leg), well within natural-convection + fan-tray envelope.

## 5. Controller Architecture

### 5.1 Three-Domain Approach

Three partitioned controller domains: PFC (single MCU), DC-DC supervisor (single MCU), DC-DC legs (3 MCUs). All four DC-side MCUs are dsPIC33CK256MP506 so the firmware toolchain and build system are shared. PFC stays on dsPIC33AK.

**PFC Controller — dsPIC33AK DSC (per MSCSICPFC/REF5 DS50002952B):**

Unchanged from Rev 0.9. Single core; dq current loops + SRF-PLL + bus voltage outer loop (new setpoint 750 V) + NP balance + system FSM + CAN-FD master. Reference firmware from Microchip + minor setpoint tweak.

**DC-DC Supervisor — dsPIC33CK256MP506 (single-core):**

| Parameter | Value |
|-----------|-------|
| MCU | dsPIC33CK256MP506 (single-core, 100 MIPS) |
| Role | Coordinates 3 DAB legs; not in power-loop fast path |
| Outer loops | CV regulation (setpoint from PFC/OCPP), CC regulation, leg current-share equalization |
| Phase sync | Distributes 120° phase offset via CAN-FD heartbeats + SPI SYNC edge to each leg |
| Fault aggregation | Aggregates per-leg faults → system FSM; commands leg shutdown / isolate |
| Comms | CAN-FD intra-module master (to 3 leg slaves) + CAN-FD slave (to PFC); SPI SYNC out |

**DC-DC Leg Slave × 3 — dsPIC33CK256MP506 (single-core):**

| Parameter | Value |
|-----------|-------|
| MCU | dsPIC33CK256MP506 (one per leg; identical firmware from DS70005603A) |
| PWM | 4 HS-PWM generators (PG1–PG4) driving 8 gates (primary FB + secondary FB) at 100 kHz |
| ADC | 12-bit, 3.5 Msps: I_P (CT), I_S (CT), V_OUT, I_OUT (MCR1101), T_HS. V_BUS consumed from supervisor CAN-FD broadcast (no local ADC channel) |
| Inner loops | Phase-shift computation from supervisor setpoint, ZVS boundary monitoring, adaptive F_sw |
| Fault | Per-leg OCP (primary + secondary CTs), OVP (via V_OUT), OTP (heatsink RTD), primary DESAT via gate driver |
| Comms | CAN-FD slave to supervisor; SPI SYNC in |

**Primary-side MCU — omitted (Rev 1.1):** No PIC16F1764 or equivalent on the primary side. V_BUS is sourced from the PFC's intra-module CAN-FD broadcast, which reaches each leg slave via the supervisor relay. This diverges from DS70005603A §4.1 but eliminates 3× MCU + 3× optocoupler chain + XC8 toolchain; the shared 750 V bus makes per-leg primary sense redundant. Primary-side UV fault interlock (if retained) is an opto-GPIO from a comparator on a resistor divider, latched into the leg dsPIC33CK IRQ pin.

### 5.2 Control Loops

```
┌───────────────────────────┐    ┌───────────────────────────┐    ┌───────────────┐
│  PFC (dsPIC33AK)          │    │  DC-DC Supervisor         │    │  Leg A/B/C    │
│                           │    │  (dsPIC33CK256MP506)      │    │  (dsPIC33CK × 3)
│  dq current loops (DP-FP) │    │                           │    │               │
│  Bus V outer loop (750 V) │◄──►│  CV outer loop            │◄──►│  SPS phase-   │
│  SRF-PLL, NP balance      │CAN │  CC outer loop            │CAN │  shift calc   │
│  System FSM, CAN master   │    │  Leg share equalization   │+   │  Inner I loop │
│                           │    │  120° phase distribution  │SPI │  ZVS monitor  │
└───────────────────────────┘    │  System FSM aggregation   │    │  Adaptive F_sw│
                                  └───────────────────────────┘    │  CAN slave    │
                                                                   └───────────────┘
```

- **PFC (dsPIC33AK):** Unchanged dq current + DP-FP + 750 V outer loop.
- **DC-DC Supervisor:** Slow outer loops (~1 kHz). Does not run PWM. Commands phase-shift *setpoint* to each leg over CAN-FD; enforces per-leg current-share by trimming leg setpoints. Issues SYNC pulse at 100 kHz for leg PWM alignment.
- **DC-DC Leg Slave:** Fast inner loop (~100 kHz ISR). Takes phase-shift setpoint from supervisor, maps to local PWM phase, closes current loop per DS70005603A reference firmware.

Link to [[16-dsPIC33CK Controller Architecture]] for register allocation and ISR timing analysis.

## 6. Semiconductor Bill of Materials

| Function | Part Number | Spec | Qty/module | Vendor |
|----------|-------------|------|-----|--------|
| PFC MOSFETs | Microchip 700 V mSiC MOSFET (per DS50002952B) | 700 V, TBD R_DS(on) | 6 | Microchip |
| PFC Schottky diodes | Microchip 1200 V mSiC SBD (per DS50002952B) | 1200 V, high-current | 12 | Microchip |
| DC-DC Primary + Secondary MOSFETs | MSC025SMA120B4 | 1200 V, 25 mΩ, TO-247-4 | **24** (8 per leg × 3) | Microchip |
| DC-DC Gate Drivers | MCP14C1SS050 | SiC-compatible, UVLO/DESAT, isolated | **24** (8 per leg × 3) | Microchip |
| DC-DC Current Transformers | CST2020-100L | 1:100, 40 A, 4 kV | **6** (primary + secondary per leg × 3) | Coilcraft |
| DC-DC Output Current Sensor | MCR1101-50-3 | AMR, ±30 A, 1000 V isolation | **3** | ACEINNA |
| DC-DC Main Transformer | Payton 63166 | 20:14, 2 mH primary, 4 kV, 11 kW | **3** | Payton |
| DC-DC Shim Inductor | Payton 63296 | 47 µH, 31 A peak, 4 kV | **3** | Payton |
| PFC Controller | dsPIC33AK DSC | Single-core, DP-FP, HS-PWM, integrated CAN-FD | 1 | Microchip |
| DC-DC Supervisor | dsPIC33CK256MP506 | Single-core, 100 MIPS | 1 | Microchip |
| DC-DC Leg Slave | dsPIC33CK256MP506 | Single-core, 100 MIPS, 4 HS-PWM, 12-bit ADC | **3** | Microchip |
| Per-leg 24 V Flyback | UCC28600 | 200–900 V in, 24 W out (primary-side gate-driver bias) | **3** | TI |
| Per-leg 5 V Buck | MIC2176 | 75 V sync buck, 2 A | **3** | Microchip |
| Per-leg 3V3 LDO | MCP1801 | 3.3 V, 150 mA | **3** | Microchip |
| CAN-FD Transceiver | ATA6563 | CAN-FD 8 Mbps | **5** (1 PFC + 1 supervisor + 3 legs) | Microchip |

> [!note] BOM implication vs Polymorphic
> DC-DC active switches: 4 → **24** (6× increase); gate drivers: 2 dual-ch → **24 single-ch**; magnetics: 1 TX → **3 TX + 3 shim**; MCUs: 1 → **4** (1 supervisor + 3 legs; Rev 1.1 retires the 3× PIC16F1764 primary aux that DS70005603A uses for V_BUS sense — V_BUS now via PFC CAN-FD). DC-DC stage cost rises from ~$363 (Polymorphic @100) to ~$935 (DAB @100 after Rev 1.1 savings). Per-module total ≈ $1,935 @100 (was ~$1,541).
>
> **PFC BOM unchanged** — MSCSICPFC/REF5 (Rev 0.9) retained verbatim.

## 7. Expected Performance

| Metric | Spec | Expected |
|--------|------|----------|
| PFC efficiency | — | >98.5% (MSCSICPFC/REF5: 98.6%) |
| DC-DC efficiency (per leg, 400–900 V out) | — | ~98% peak, >97% across constant-power range |
| System efficiency | >97% | ~96.5–97.5% |
| Power factor | ≥0.99 | >0.995 |
| THDi | ≤5% | <3% |
| Output ripple | <0.5% RMS | <0.3% (triplen-cancelled) |
| Standby power | <8 W | <5 W |
| Soft start time | ≤6 s | ~3–4 s (1 V/ms slew cap) |
| Power density | — | 5.5–6 kW/L (larger envelope vs Polymorphic trade) |

## 8. Risk Assessment

| Risk | Severity | Likelihood | Mitigation |
|------|----------|------------|------------|
| Reference-design integration (DS70005603A per leg) | Medium | Low | Reference design is recent (2025), turnkey hardware + firmware, Microchip FAE support |
| Supervisor firmware is new code | Medium | Medium | Simple role (slow outer loop + phase distribution); no fast-path PWM; use Microchip's ATA6563 + CAN-FD stack |
| 3-leg current imbalance | Medium | Medium | Supervisor CC trim per leg; per-leg over-current protection; tolerance specified ≤5% across legs |
| Leg-to-leg PWM phase jitter | Low | Medium | SPI SYNC pulse on PCB + CAN-FD heartbeat; graceful degradation if SYNC lost |
| 900 V creepage/clearance (secondary) | Medium | Low | IEC 62368-1 (≥6.4 mm at 900 V, pollution degree 2, reinforced). PCB stack + component clearance audit. |
| 24× MSC025SMA120B4 allocation | Medium | Medium | Microchip allocation for volume; Wolfspeed C3M0030120K as drop-in second-source candidate |
| 3× Payton transformer + 3× shim lead time | Medium | Medium | Early long-lead PO; Myrra / Pulse as second-source evaluated |
| DC-DC BOM cost rise | Medium | High | Expected and budgeted; offset by 800 V-class EV market addressable growth |
| V2G scope creep | Low | Medium | V2G explicitly out of firmware scope; hardware leaves door open. Resist premature PFC bidirectional redesign. |
| dsPIC33AK / dsPIC33CK learning curve (from STM32) | Medium | Medium | Microchip reference firmware on both families; MCC code generation; single toolchain (MPLAB X + MCC) |

## 9. Reference Documents

| Resource | Source |
|----------|--------|
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/PFC/01-3-Phase PFC Topology Selection]] | PFC trade study |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/02-DC-DC Topology Trade Study]] | DC-DC trade study (Rev 1.0 reversal to 3-leg DAB) |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/Common/05-Commercial Reference Designs Survey]] | Vendor reference design survey |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/PFC/10-Microchip Vienna PFC Reference Design]] | MSCSICPFC/REF5 analysis |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] | Verdict reversed to 3-leg DAB (Rev 1.0) |
| [[17-Microchip 11kW DAB Reference Design]] | **DS70005603A — authoritative per-leg reference** (NEW, Rev 1.0) |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/Common/03-Microchip SiC Device Selection]] | SiC MOSFET selection rationale |
| [[16-dsPIC33CK Controller Architecture]] | Supervisor + leg controller partitioning |
| [MSCSICPFC/REF5 — Microchip Vienna PFC](https://www.microchip.com/en-us/development-tool/MSCSICPFC-REF5) | Microchip Vienna PFC reference design |
| [DS50002952B — MSCSICPFC/REF5 3-Phase 30 kW Vienna PFC Reference Design](https://ww1.microchip.com/downloads/en/DeviceDoc/3-Phase-30-kW-Vienna-PFC-Reference-Design-DS50002952B.pdf) | Primary PFC reference (discrete SiC + dsPIC33AK) |
| DS70005603A — 11 kW dsPIC33 DAB Demonstration Application User Guide (2025) | **Primary DC-DC per-leg reference** |
| [MSC025SMA120B4 Datasheet](https://www.microchip.com/en-us/product/MSC025SMA120B4) | 1200 V, 25 mΩ SiC MOSFET (TO-247-4) — DC-DC primary + secondary |
| [dsPIC33CK256MP506 Datasheet](https://www.microchip.com/en-us/product/dsPIC33CK256MP506) | Single-core DC-DC controller (supervisor + leg slaves) |

## 10. Next Steps

- [ ] DC-DC magnetics — verify Payton 63166 + 63296 spec maps to 10 kW/leg operating envelope → [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/02-Magnetics Design]]
- [ ] Thermal budget — loss breakdown for 24× MSC025SMA120B4 + 3× TX + 3× shim, ~600 W @ full load, 55 °C ambient → [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]]
- [ ] Firmware partition — supervisor role definition, inter-leg sync mechanism, CAN-FD bandwidth budget → [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]]
- [ ] DCDC-02 PCB — 3-leg tiling, power loop analysis, 900 V creepage/clearance → [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/07-PCB-Layout/DCDC/00-Board Partitioning]]
- [ ] Procurement of Microchip EV66A94A DAB demonstration board for leg-level bring-up → [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-PM/Epics/EP-01 Design Review and Procurement]]
- [ ] BOM + cost refresh for Rev 1.0 DAB migration → [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/07-BOM and Cost Analysis]]

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (Vienna + LLC, ST components) |
| 1.0 | 2026-02-23 | Manas Pradhan | Major rewrite: Microchip SiC + 3-phase interleaved DAB + dsPIC33CH512MP506 |
| 2.0 | 2026-03-12 | Manas Pradhan | Polymorphic DC-DC migration: single-phase asymmetric FB. 150–650 V. dsPIC33CK single-core. V2G dropped. |
| 2.1 | 2026-04-21 | Manas Pradhan | PFC realigned to MSCSICPFC/REF5 (DS50002952B): discrete SiC + dsPIC33AK. DC-DC Polymorphic retained. |
| **3.0** | **2026-04-22** | **Manas Pradhan** | **DC-DC re-migrated to 3-leg interleaved DAB per Microchip 11 kW dsPIC33 DAB Demo (DS70005603A)**. Three single-phase DAB legs, bus-paralleled, 120° phase-shift, ~10 kW/leg. Output 150–650 V → **150–900 V** (covers 800 V EV class). DC bus 700 V → 750 V nominal. Peak system η target 96 % → 97 %. 4× MCU DC-DC controller stack (1 supervisor + 3 leg slaves + 3 primary-aux). V2G reclassified "dropped" → "hardware-capable / firmware-disabled." PFC (Vienna, MSCSICPFC/REF5) unchanged. |
| **3.1** | **2026-04-22** | **Manas Pradhan** | **Removed 3× PIC16F1764 primary-side auxiliary MCUs + associated V_BUS sense chain (TLP2770E opto, MCP6V91, RC LPF).** All three DAB legs share the same 750 V DC bus; V_BUS now sourced from the PFC's intra-module CAN-FD broadcast. DC-DC MCU count 7 → **4** (1 supervisor + 3 leg slaves). Module MCU count 8 → **5**. BOM savings ≈ $12–15/module @ 100 qty. DS70005603A §4.1 primary-sense chain retired on all 3 legs; diverges from reference design but bus topology makes per-leg sense redundant. XC8 toolchain no longer required. UCC28600D primary-side 12 V bias retained (gate-driver bias). Firmware-repo and KiCad updates tracked in [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-PM/Epics/EP-03 Firmware Bring-Up]]. |
