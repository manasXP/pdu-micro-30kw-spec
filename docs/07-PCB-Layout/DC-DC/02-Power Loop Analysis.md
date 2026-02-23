---
tags: [pdu, pcb-layout, dc-dc, dab, power-loop, parasitic-inductance, zvs]
created: 2026-02-22
status: draft
---

# 02 — Power Loop Analysis

## 1. Purpose

This document analyzes the two critical power commutation loops in the DAB (Dual Active Bridge) DC-DC converter: the **primary H-bridge loop** and the **secondary H-bridge loop**. Both loops must be minimized to limit voltage overshoot during any transient loss of ZVS (zero-voltage switching). Under normal phase-shift-controlled operation the DAB achieves ZVS on both bridges, so the overshoot concern applies primarily to startup, load transients, and extreme voltage-ratio mismatch conditions.

> [!note] DAB ZVS Advantage
> Unlike hard-switched topologies, the DAB converter achieves ZVS through the energy stored in the series inductor Ls and the transformer magnetizing inductance. During ZVS transitions the MOSFET body diode (or Coss discharge) clamps the switching node to the rail before turn-on, producing essentially zero voltage overshoot. The loop inductance budget therefore targets the **transient worst case** (loss of ZVS) rather than normal steady-state operation.

## 2. Loop 1: DAB Primary H-Bridge

### 2.1 Circuit Description

Each phase of the DAB converter uses a full H-bridge (four series-paired SiC MOSFETs in two legs) driven from the 920V DC bus. The series inductor Ls connects the midpoints of the two legs through the transformer primary:

```
    DC Bus + (920V)
        │
    ┌───┤───────────────────┐
    │   C_bus               │
    │   │                   │
    │   ├── Q1 ─┐     ┌── Q3 ──┤
    │   │       SW_A   SW_B     │
    │   ├── Q2 ─┘     └── Q4 ──┤
    │   │                       │
    └───┤───────────────────────┘
        DC Bus −

    SW_A ── Ls (47 µH) ── TX Primary ── SW_B
```

Each H-bridge leg (Q1/Q2 and Q3/Q4) commutates independently. The critical commutation loop for **each leg** is:

**Leg A:** C_bus(+) → Q1 drain → Q1 source/Q2 drain (SW_A) → Q2 source → C_bus(−)

**Leg B:** C_bus(+) → Q3 drain → Q3 source/Q4 drain (SW_B) → Q4 source → C_bus(−)

Both loops carry the full switching current during any hard-switched transition (e.g., startup, overload, or transient loss of ZVS).

### 2.2 Inductance Budget

Each H-bridge leg has an identical commutation loop. The budget below applies **per leg**:

| Component | Inductance (nH) | Source | Controllable? |
|-----------|-----------------|--------|---------------|
| High-side MOSFET package (TO-247-4L drain + source) | ~12 | Datasheet, TO-247 lead frame | No |
| Low-side MOSFET package (TO-247-4L drain + source) | ~12 | Datasheet, TO-247 lead frame | No |
| **Package subtotal** | **~24** | — | **No** |
| PCB trace/pour (high-side drain → C_bus+) | 2–4 | Layout dependent | **Yes** |
| PCB trace/pour (low-side source → C_bus−) | 2–4 | Layout dependent | **Yes** |
| PCB trace/pour (high-side source → low-side drain, SW node) | 1–2 | Layout dependent | **Yes** |
| **PCB subtotal** | **5–10 (target ≤8)** | — | **Yes** |
| C_bus ESL (ceramic MLCC, 2× parallel) | 1–2 | Capacitor datasheet | Partially |
| **Total loop inductance (per leg)** | **~30–36 (nominal 34)** | — | — |

> [!note] Package Inductance Dominates
> The TO-247-4L package contributes **~24 nH** out of the ~34 nH total — roughly **70%** of the loop inductance. This is inherent to the through-hole package and cannot be reduced by layout. The only ways to reduce package inductance are: (1) use TO-247-4L (Kelvin source) which saves ~2–3 nH by eliminating shared source inductance from the gate loop, or (2) use a surface-mount package like TO-263-7L or a module. For this design, TO-247-4L (MSC080SMA120B) is assumed.

### 2.3 Overshoot Analysis

The DAB H-bridge requires two operating scenarios to be analyzed: normal ZVS operation and transient hard-switching.

#### 2.3.1 Normal Operation — ZVS

During steady-state DAB operation with phase-shift control, ZVS is achieved when the series inductor current is sufficient to fully discharge the MOSFET output capacitance (Coss ~100 pF for MSC080SMA120B) during the dead time:

```
Energy condition for ZVS:
  ½ × Ls × I²_sw > 2 × ½ × Coss × V²_bus
  ½ × 47µH × I²_sw > 100pF × (920)²
  I²_sw > 3.6 A²
  I_sw > 1.9 A (minimum current at switching instant for ZVS)

During ZVS transitions:
  V_peak ≈ V_bus (no overshoot)
  Margin = 1200 - 920 = 280 V (23.3%)
```

> [!tip] ZVS Is the Normal Case
> At rated load (28A per phase) the series inductor current at the switching instant far exceeds the 1.9A ZVS threshold. The 280V (23.3%) margin is maintained throughout normal operation without any snubber.

#### 2.3.2 Transient Hard-Switching — Loss of ZVS

During startup, rapid load transients, or extreme input/output voltage mismatch, the DAB may momentarily lose ZVS. In this case, the overshoot calculation applies:

```
V_overshoot = L_loop × (dI/dt)

Where:
  L_loop = 34 nH (total loop inductance per leg)
  dI/dt  = 8 A/ns (typical SiC MOSFET turn-off at 28A, Rg_off = 1-2Ω)

V_overshoot = 34 × 10⁻⁹ × 8 × 10⁹ = 272 V

V_peak = V_bus + V_overshoot = 920 + 272 = 1192 V

V_rated = 1200 V (MOSFET absolute max)
Margin  = 1200 - 1192 = 8 V (0.67%)
```

> [!warning] Hard-Switching Margin Is Tight During Transients
> If the DAB transiently hard-switches at full current (28A), the overshoot reaches 272V — leaving only 8V margin. However, this is a **transient worst case**, not steady state:
> - During startup, current ramps up gradually (soft-start), so dI/dt is much lower
> - During load transients, the current at the switching instant is typically well below 28A at the moment ZVS is lost
> - The firmware can detect loss-of-ZVS conditions and reduce switching current
>
> **Practical margin is significantly better than the absolute worst case.** An optional TVS clamp is recommended for additional protection.

### 2.4 DAB ZVS Advantage — Snubber Not Required

Unlike the LLC half-bridge operating near boundary conditions, the DAB topology achieves ZVS across a wide operating range through phase-shift control of the series inductor current. This eliminates the need for mandatory RC snubbers:

| Characteristic | DAB with ZVS | Hard-Switched Equivalent |
|---------------|-------------|------------------------|
| Normal V_peak | 920 V (= V_bus) | 1192 V |
| Margin to 1200V | 280 V (23.3%) | 8 V (0.67%) |
| Snubber required? | **No** | Yes (mandatory) |
| Snubber power loss | 0 W | 0.76 W (6 MOSFETs) |

> [!tip] Optional TVS Protection
> For additional protection against transient loss of ZVS, a **bidirectional TVS clamp** (e.g., SMBJ1100CA, 1100V clamping) can be placed across each MOSFET drain-source. The TVS conducts only during transient overshoot events, dissipating negligible average power. This is a **design-for-robustness** measure, not a mandatory requirement.

### 2.5 Primary Loop Layout Rules

To achieve ≤8 nH PCB inductance contribution per leg:

| Rule | Requirement | Rationale |
|------|-------------|-----------|
| **P-1** | Place C_bus within 5 mm of high-side drain and low-side source for each leg | Minimizes trace length in the hottest part of the loop |
| **P-2** | Route DC+ on L1, DC− on L5 (or L6), directly overlapping | Flux cancellation between parallel planes reduces L_PCB |
| **P-3** | Switching node pour ≤1.5 cm² per phase per leg | Limits dV/dt × area → reduces E-field emissions |
| **P-4** | Use ≥3 ceramic MLCCs in parallel per phase for C_bus (shared between both legs) | Paralleling reduces ESL: L_total = L_each / N |
| **P-5** | No vias in the primary commutation loop current path | Vias add 0.5–1 nH each; keep loop on L1 or use via arrays |
| **P-6** | High-side and low-side MOSFETs placed in line with ≤3 mm pad-to-pad gap per leg | Minimizes switching node trace length |
| **P-7** | Series inductor Ls placed between SW_A and transformer, outside the commutation loops | Ls is not in the commutation loop; keep it close but do not let it increase loop area |
| **P-8** | Keep gate driver components outside the power loop area | Prevent coupling of dI/dt into gate circuit |
| **P-9** | Both H-bridge legs (Q1/Q2 and Q3/Q4) placed symmetrically, equal distance from C_bus | Ensures balanced commutation loop inductance between legs; prevents leg-to-leg current imbalance |

### 2.6 Primary Loop Inductance Estimation Method

Use the parallel-plate approximation for overlapping L1/L5 copper pours:

```
L_pour = µ₀ × d × l / w

Where:
  µ₀ = 4π × 10⁻⁷ H/m
  d  = distance between L1 and L5 ≈ 1.0 mm (through L2, L3, L4 cores)
  l  = current path length ≈ 15 mm (high-side drain to C_bus+ via pour)
  w  = pour width ≈ 12 mm

L_pour = 4π × 10⁻⁷ × 1.0e-3 × 15e-3 / 12e-3
       = 4π × 10⁻⁷ × 1.25e-3
       = 1.57 nH (for one segment)

Two such segments (+ side and − side): ~3.1 nH
Plus SW node trace (~1-2 nH): total ~4-5 nH

This is comfortably below the 8 nH target.
```

## 3. Loop 2: Secondary H-Bridge

### 3.1 Circuit Description

Each phase uses an active H-bridge (four SiC MOSFETs) on the transformer secondary. The secondary bridge is phase-shift controlled relative to the primary to regulate power transfer:

```
    TX Secondary Winding
           │              │
    ┌──────┤              ├──────┐
    │      │              │      │
    │   ┌─ Q5 ─┐    ┌─ Q7 ─┐   │
    │   │      SW_C  SW_D   │   │
    │   └─ Q6 ─┘    └─ Q8 ─┘   │
    │      │              │      │
    │      ├──────────────┤      │
    │             │              │
    │          Output −          │
    │                            │
    ├── Output + ── C_out ── Output −
    │                            │
    └────────────────────────────┘

    TX Secondary ── SW_C ─────── SW_D
```

The critical commutation loop for **each secondary leg** is:

**Leg C:** C_out(+) → Q5 drain → Q5 source/Q6 drain (SW_C) → Q6 source → C_out(−)

**Leg D:** C_out(+) → Q7 drain → Q7 source/Q8 drain (SW_D) → Q8 source → C_out(−)

### 3.2 Inductance Budget

The secondary uses the same MSC080SMA120B 1200V SiC MOSFETs as the primary (not 650V devices as in an LLC rectifier). Budget per secondary leg:

| Component | Inductance (nH) | Source |
|-----------|-----------------|--------|
| High-side MOSFET package (TO-247-4L) | ~12 | MSC080SMA120B, same as primary |
| Low-side MOSFET package (TO-247-4L) | ~12 | Same |
| **Package subtotal** | **~24** | — |
| PCB trace/pour (high-side drain → C_out+) | 3–5 | Layout dependent |
| PCB trace/pour (low-side source → C_out−) | 3–5 | Layout dependent |
| PCB trace/pour (SW node) | 1–2 | Layout dependent |
| **PCB subtotal** | **7–12 (target ≤12)** | — |
| C_out ESL (ceramic MLCC parallel bank) | 1–2 | Capacitor datasheet |
| **Total loop inductance (per leg)** | **~32–38 (nominal 36)** | — |

### 3.3 Overshoot Analysis — Secondary

#### 3.3.1 Normal Operation — ZVS

The secondary H-bridge also achieves ZVS during normal DAB operation. The series inductor current (reflected to the secondary) discharges the secondary MOSFET Coss during the dead time:

```
During ZVS transitions:
  V_peak ≈ V_out (no overshoot)

At maximum output voltage:
  V_out_max = 1000 V
  V_rated   = 1200 V
  Margin    = 1200 - 1000 = 200 V (16.7%)
```

#### 3.3.2 Transient Hard-Switching — Loss of ZVS

```
V_overshoot = L_loop × (dI/dt)

Where:
  L_loop = 36 nH (total loop inductance per secondary leg)
  dI/dt  = 8 A/ns (1200V SiC, same device as primary)

V_overshoot = 36 × 10⁻⁹ × 8 × 10⁹ = 288 V

V_peak = V_out_max + V_overshoot = 1000 + 288 = 1288 V

V_rated = 1200 V
Margin  = 1200 - 1288 = −88 V (EXCEEDS RATING)
```

> [!warning] Secondary Hard-Switching at Full Current Exceeds Rating
> If the secondary hard-switches at maximum output voltage (1000V) and full current (33A), the overshoot exceeds the 1200V device rating. However:
> - ZVS is maintained across the normal operating range — this scenario requires simultaneous worst-case voltage AND loss of ZVS
> - At high output voltages near 1000V, the DAB operating point naturally provides strong ZVS conditions (high circulating energy)
> - Firmware soft-start and slew-rate limiting prevent full-current hard switching
>
> **Recommendation:** Include TVS clamps (e.g., SMBJ1100CA) on secondary MOSFETs as a safety measure. Alternatively, reduce PCB loop inductance target to ≤8 nH (total ~34 nH) for additional margin.

### 3.4 Secondary ZVS Advantage

Under normal phase-shift-controlled operation, the secondary H-bridge achieves ZVS with comfortable margin:

| Condition | V_peak | V_rated | Margin |
|-----------|--------|---------|--------|
| ZVS at V_out = 1000V | 1000 V | 1200 V | 200 V (16.7%) |
| ZVS at V_out = 500V | 500 V | 1200 V | 700 V (58.3%) |
| ZVS at V_out = 150V (minimum) | 150 V | 1200 V | 1050 V (87.5%) |

> [!tip] Optional TVS Protection — Secondary
> A **bidirectional TVS clamp** across each secondary MOSFET drain-source provides insurance against transient loss-of-ZVS events. At 1000V output, the TVS is particularly valuable. Size the TVS clamping voltage at 1100V to stay well below the 1200V absolute maximum while avoiding false triggering during normal 1000V operation.

### 3.5 Secondary Loop Layout Rules

| Rule | Requirement | Rationale |
|------|-------------|-----------|
| **S-1** | Place C_out within 8 mm of high-side drain and low-side source per leg | Minimize commutation loop area |
| **S-2** | Route output+ on L1, output− on L6, overlapping | Flux cancellation |
| **S-3** | Transformer secondary pins directly adjacent to H-bridge SW nodes | Minimize winding-to-bridge trace |
| **S-4** | Use ≥4 ceramic MLCCs per phase for C_out (shared between both legs) | Reduce ESL, provide HF filtering |
| **S-5** | Keep secondary gate drivers outside H-bridge loop | Prevent dI/dt coupling |
| **S-6** | Match layout across all 3 phases | Current sharing depends on matched parasitics |
| **S-7** | Both secondary legs (Q5/Q6 and Q7/Q8) placed symmetrically, equal distance from C_out | Balanced commutation loop inductance between legs |

## 4. Phase Symmetry Requirements

With 3 interleaved phases sharing the output current equally, parasitic mismatches cause current imbalance:

### 4.1 Inductance Matching Target

```
For ≤2% current imbalance:
  ΔL/L_total < 2% → ΔL < 0.02 × 34 nH = 0.68 nH

This means the PCB inductance variation between phases must be < 0.68 nH.
At ~1 nH/mm of trace, this allows only ~0.7 mm variation in trace length between phases.

Note: Each phase has 8 MOSFETs total (4 primary + 4 secondary).
All 3 phases must be matched → 24 MOSFETs with matched loop parasitics.
```

### 4.2 Layout Approach for Symmetry

1. **Design Phase A completely** — place all 8 MOSFETs (Q1–Q8), both H-bridges, series inductor Ls, transformer, and all decoupling
2. **Copy Phase A layout to Phase B and Phase C** using KiCad "Replicate Layout" or manual mirroring
3. **Verify inductance matching** using a 2D field solver (e.g., Ansys Q3D, FastHenry) or measure on prototype with impedance analyzer
4. **Bus bar connections** to each phase must be equal length (use a star topology from the main bus bar)

### 4.3 Bus Bar Star Topology

```
         P2 (920V DC Bus Input)
              │
         ┌────┴────┐
         │ Main    │
         │ Bus Bar │
         └────┬────┘
              │
     ┌────────┼────────┐
     │        │        │
  ┌──┴──┐ ┌──┴──┐ ┌──┴──┐
  │Ph A │ │Ph B │ │Ph C │
  │     │ │     │ │     │
  └─────┘ └─────┘ └─────┘

  Equal trace/pour length from bus bar split point to each phase
```

## 5. Decoupling Capacitor Strategy

### 5.1 Primary Bus Decoupling (per phase)

Each phase has two H-bridge legs sharing a common C_bus decoupling bank. Place Tier 0 caps to serve both legs:

| Tier | Component | Qty | ESL (each) | ESL (parallel) | Purpose |
|------|-----------|-----|-----------|-----------------|---------|
| Tier 0 | 100 nF / 1kV MLCC (0805) | 4 | 0.6 nH | 0.15 nH | Directly at MOSFET pads, dI/dt sinking (2 per leg) |
| Tier 1 | 1 µF / 1kV MLCC (1210) | 4 | 0.8 nH | 0.2 nH | Within 10 mm, bulk HF energy |
| Tier 2 | 10 µF / 1kV film | 2 | 5 nH | 2.5 nH | Within 30 mm, sustained switching energy |
| Bulk | Electrolytic (shared) | 4–6 | 15 nH | 3 nH | On bus bar, bus voltage stability |

> [!note] H-Bridge Leg Decoupling
> Each H-bridge leg (Q1/Q2 and Q3/Q4) should have at least 2 Tier 0 MLCCs placed directly at its own high-side drain / low-side source pads. The Tier 1 and higher caps can be shared between both legs of a phase since the switching events of the two legs are offset by the phase-shift angle.

### 5.2 Secondary Output Decoupling (per phase)

The secondary uses 1200V-rated devices (same as primary), so decoupling capacitors must also be rated for the full output voltage range:

| Tier | Component | Qty | ESL (each) | ESL (parallel) | Purpose |
|------|-----------|-----|-----------|-----------------|---------|
| Tier 0 | 100 nF / 1.2kV MLCC (0805) | 4 | 0.6 nH | 0.15 nH | At H-bridge leg D-S pads (2 per leg) |
| Tier 1 | 1 µF / 1.2kV MLCC (1210) | 4 | 0.8 nH | 0.2 nH | Within 10 mm |
| Tier 2 | 10 µF / 1kV film | 2 | 5 nH | 2.5 nH | Output filter, bulk |
| Bulk | Electrolytic (shared) | 4–6 | 15 nH | 3 nH | Output bus, combined 3 phases |

> [!tip] Capacitor Placement Priority
> Always place Tier 0 caps first, as close to the MOSFETs as physically possible. Then place Tier 1 caps radiating outward. The diminishing-returns curve is steep: the first nanohenry of ESL reduction (from Tier 0 placement) prevents far more overshoot than the last nanohenry from Tier 2 optimization.

## 6. Loop Inductance Verification

### 6.1 Pre-Fabrication (Simulation)

| Tool | Method | Accuracy |
|------|--------|----------|
| Ansys Q3D Extractor | Import KiCad layout → 3D field solve | ±10% |
| FastHenry (open source) | Define conductor segments → L matrix | ±15% |
| KiCad + FreePDK SPICE | Estimate from trace geometry rules of thumb | ±30% |

### 6.2 Post-Fabrication (Measurement)

| Method | Equipment | Frequency |
|--------|-----------|-----------|
| VNA (S21 shunt-through) | Vector Network Analyzer, SMA probe points | 1–500 MHz |
| Time-domain (dV/dt) | Oscilloscope + high-BW differential probe at SW node | During operation |
| Impedance analyzer | Keysight E4990A or similar | 100 kHz – 100 MHz |

> [!tip] Prototype Measurement Points
> Include **test pads** on the PCB for VNA probing:
> - Across each MOSFET D-S (all 8 per phase, primary and secondary)
> - Across each decoupling capacitor bank
> - At all four switching nodes (SW_A, SW_B, SW_C, SW_D) for dV/dt scope measurement
> Use 0 Ω resistor footprints (0603) in series with the loop for easy insertion of a current probe.

## 7. Summary of Voltage Margins

### 7.1 Normal Operation (ZVS Maintained)

| Bridge | V_bus/V_out | V_peak | V_rated | Margin | Snubber |
|--------|-------------|--------|---------|--------|---------|
| **Primary** | **920 V** | **920 V** | **1200 V** | **280 V (23.3%)** | **Not required** |
| **Secondary (V_out = 1000V)** | **1000 V** | **1000 V** | **1200 V** | **200 V (16.7%)** | **Not required** |
| Secondary (V_out = 500V) | 500 V | 500 V | 1200 V | 700 V (58.3%) | Not required |
| Secondary (V_out = 150V) | 150 V | 150 V | 1200 V | 1050 V (87.5%) | Not required |

### 7.2 Transient Hard-Switching (Loss of ZVS — Worst Case)

| Bridge | V_bus/V_out | L_total | dI/dt | V_overshoot | V_peak | V_rated | Margin | Protection |
|--------|-------------|---------|-------|-------------|--------|---------|--------|------------|
| Primary (hard-switch) | 920 V | 34 nH | 8 A/ns | 272 V | 1192 V | 1200 V | 8 V (0.67%) | TVS recommended |
| Secondary (hard-switch, 1000V) | 1000 V | 36 nH | 8 A/ns | 288 V | 1288 V | 1200 V | −88 V (EXCEEDS) | TVS mandatory at V_out > ~900V |
| Secondary (hard-switch, 500V) | 500 V | 36 nH | 8 A/ns | 288 V | 788 V | 1200 V | 412 V (34.3%) | Optional |

> [!warning] Secondary Protection at High Output Voltage
> The secondary hard-switching scenario at V_out > 900V exceeds the device rating. While this condition requires simultaneous loss of ZVS at full current and maximum voltage (an unlikely transient), **TVS clamps on secondary MOSFETs are strongly recommended** for production robustness. Firmware-level ZVS monitoring and current limiting provide the primary line of defense.

## 8. Cross-References

- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/__init|DC-DC Board Overview]] — Board-level design targets
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/01-Stack-Up and Layer Assignment|Stack-Up and Layer Assignment]] — Layer usage for power loop routing
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/03-Gate Driver Layout|Gate Driver Layout]] — Gate loop interaction with power loop
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/05-EMI-Aware Layout|EMI-Aware Layout]] — Switching node area limits derived from this analysis
- [[01-Topology Selection]] — DAB topology choice and operating conditions
- [[04-SiC Device Thermal Parameters]] — MOSFET switching characteristics (dI/dt, C_oss)

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated from LLC half-bridge to DAB H-bridge: updated loop topology (4 MOSFETs/bridge), removed mandatory snubber (ZVS), updated voltage margins, 1200V secondary devices |
