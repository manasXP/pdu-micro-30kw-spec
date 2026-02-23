---
tags: [pdu, pcb-layout, dc-dc, dab, emi, series-inductor, common-mode, shielding]
created: 2026-02-22
status: draft
---

# 05 — EMI-Aware Layout

## 1. Purpose

This document defines the EMI-aware layout strategies for the DC-DC DAB (Dual Active Bridge) converter board. The DAB topology has inherent EMI advantages — ZVS is achievable on both primary and secondary bridges, and the fixed switching frequency simplifies EMI filter design. However, the 3-phase interleaved architecture introduces unique challenges: the **active secondary bridge** (more switching nodes than a passive rectifier topology), **transformer CM capacitance**, and **inter-phase coupling**. The output cable connecting to the EV battery is also a significant EMI antenna.

## 2. EMI Source Identification

### 2.1 Primary EMI Sources on the DC-DC Board

| Source | Mechanism | Frequency Range | Severity |
|--------|-----------|-----------------|----------|
| Primary H-bridge switching nodes (×6) | dV/dt × C_parasitic → displacement current | 100 kHz – 30 MHz | **High** |
| Secondary H-bridge switching nodes (×6) | dV/dt × C_parasitic → displacement current | 100 kHz – 30 MHz | **High** |
| Transformer CM capacitance (×3) | dV/dt × C_winding → CM current | 100 kHz – 10 MHz | **High** |
| Series inductor Ls (×3) | Carries switched square-wave current; lower EMI than resonant tank circulating current | 100 kHz – 5 MHz | Medium |
| Gate driver switching | Fast edges on gate, DESAT sense | 1–100 MHz | Low–Medium |
| DC bus ripple current | Capacitor ESR/ESL, switching harmonics | 100 kHz – 5 MHz | Medium |
| Output cable radiation | CM current on cable acts as antenna | 150 kHz – 30 MHz | **High** (conducted EMI) |

### 2.2 DAB Topology EMI Characteristics

The Dual Active Bridge converter with phase-shift modulation achieves:

1. **ZVS on both primary and secondary** — DAB achieves ZVS on all 24 MOSFETs through phase-shift control. Both bridges switch at zero voltage during normal operation, producing soft transitions. This eliminates the high-dV/dt edges that dominate EMI in hard-switched converters on both sides of the isolation barrier.

2. **Fixed switching frequency** — Unlike LLC which sweeps frequency (making EMI filter design harder), DAB operates at a fixed 100 kHz. This means EMI energy is concentrated at known harmonics (100 kHz, 200 kHz, 300 kHz...) which are easier to filter with notch/bandpass strategies. Filter design is deterministic rather than worst-case across a frequency range.

3. **More switching nodes than LLC** — DAB has 6 switching nodes per phase side (H-bridge) vs 3 (half-bridge in LLC). This means more potential dV/dt surfaces. Total of 12 switching nodes per phase (6 primary + 6 secondary), requiring careful layout to contain E-field emissions from each node.

4. **Square-wave excitation** — The DAB transformer sees rectangular voltage waveforms (rich in odd harmonics) vs LLC's near-sinusoidal resonant waveforms. Higher harmonic content in transformer CM coupling requires more attention to Faraday shielding and Y-capacitor placement.

> [!tip] DAB EMI Advantage — Quantified
> In a well-designed DAB converter operating under ZVS conditions, the switching node dV/dt is:
> ```
> During ZVS: dV/dt ≈ V_bus / t_dead ≈ 920V / 150ns = 6.1 kV/µs (soft)
> ```
> Compare to hard-switched or loss-of-ZVS conditions:
> ```
> During hard-switching: dV/dt ≈ 920V / 15ns = 61 kV/µs
> ```
> This is a **~10× reduction** in dV/dt during ZVS, translating to ~20 dB lower displacement current EMI. The advantage applies to all 24 MOSFETs (both bridges) during normal phase-shift operation. During startup, light load, or extreme operating points, some switches may lose ZVS and dV/dt increases dramatically.

## 3. Switching Node Area Control

### 3.1 Requirement

Each DAB H-bridge leg switching node must have a copper pour area of **≤1.5 cm²** to limit electric-field (E-field) emissions from the high-dV/dt surface. Each H-bridge has 2 switching nodes: SW_A (between Q1/Q2) and SW_B (between Q3/Q4).

### 3.2 Switching Node Physics

The displacement current radiated from a switching node is:

```
I_displacement = C_parasitic × dV/dt

Where C_parasitic includes:
  - MOSFET C_oss (output capacitance): ~200 pF per device
  - PCB copper-to-GND capacitance: C = ε₀ × εr × A / d
  - Stray capacitance to heatsink, enclosure, etc.

For a 1.5 cm² copper pour on L1, referenced to L2 GND at 0.27 mm distance:
  C_pcb = 8.85e-12 × 4.4 × 1.5e-4 / 0.27e-3 = 21.7 pF

During ZVS (6.1 kV/µs):
  I_disp_pcb = 21.7e-12 × 6.1e9 = 0.13 mA (negligible)

During hard-switching (61 kV/µs, loss of ZVS):
  I_disp_pcb = 21.7e-12 × 61e9 = 1.3 mA (significant at HF)
```

### 3.3 Switching Node Count and Area Budget

The DAB has significantly more switching nodes than an LLC converter:

- **Primary:** 2 switching nodes per H-bridge × 3 phases = **6 switching nodes**
- **Secondary:** 2 switching nodes per H-bridge × 3 phases = **6 switching nodes**
- **Total:** **12 switching nodes** (vs 6 in LLC)

**Area budget per switching node:**

| Element on Switching Node | Area (cm²) | Notes |
|--------------------------|------------|-------|
| Q_hi source / Q_lo drain pad | 0.3 | TO-247 pads (fixed) |
| Connection trace | 0.2 | Keep as short as possible |
| Series inductor Ls connection (primary SW_A only) | 0.3 | Ls connects between SW_A and transformer |
| Guard ring / thermal relief | 0.2 | Necessary for soldering |
| **Subtotal** | **1.0** | Below 1.5 cm² target |
| **Budget remaining** | **0.5** | Margin for routing adjustments |

> [!note] SW_A vs SW_B Connections
> SW_A connects to the series inductor Ls (and then to the transformer primary). SW_B connects to the transformer directly (or via a DC blocking capacitor). The Ls connection pad adds area to SW_A nodes only.

> [!warning] Do Not Expand the Switching Node Pour
> It is tempting to make the switching node copper pour wider for better current handling. **Resist this.** The switching node carries current only during the brief transition; it does not need to handle steady-state DC. Use the minimum copper width per IPC-2152 for the RMS current, and keep the total area under 1.5 cm².

### 3.4 Switching Node Shielding

Place the switching node pour on **L1 only**, with L2 GND plane directly underneath providing an electrostatic shield:

```
  L1:  ┌──SW Node──┐
       │  (1.5 cm²) │  ← dV/dt surface
       └────────────┘
  ─────────────────────── L2: Continuous GND plane (shield)
       No switching node copper on L3, L4, L5, L6
```

The L2 GND plane capacitively couples to the switching node, but the resulting displacement current flows into the GND plane (contained) rather than radiating. The GND plane must be **continuous** under the switching node — no splits, no vias, no trace interruptions.

## 4. Series Inductor Layout

### 4.1 Why Symmetry Matters

The 3-phase interleaved DAB converter depends on balanced current sharing between phases. The series inductor Ls (47 µH) is the primary power transfer element — the DAB power transfer is governed by:

```
P = (V_pri × V_sec × φ) / (2π × f_sw × Ls)

Where φ is the phase-shift angle between primary and secondary bridges.

If Ls varies between phases:
  - Unequal power sharing (P ∝ 1/Ls)
  - One phase may exceed rated current while others are under-utilized
  - Unequal thermal stress → premature failure of the hottest phase
  - Increased output ripple (imperfect interleaving)
```

### 4.2 Symmetry Targets

| Parameter | Matching Target | Impact of Mismatch |
|-----------|----------------|-------------------|
| Ls (series inductor) | ±1% between phases | 1% Ls variation → ~1% power variation |
| PCB parasitic inductance (Ls path) | ±0.5 nH between phases | Small fraction of 47 µH — less critical than LLC resonant matching |
| Transformer leakage inductance | ±2% between phases | Contributes to total effective Ls |

### 4.3 Layout Strategy for Series Inductor Symmetry

| Rule | Requirement | Rationale |
|------|-------------|-----------|
| **R-1** | Place Ls at identical positions relative to MOSFETs in each phase | Equal trace lengths → equal parasitic inductance |
| **R-2** | Use identical trace routing for Ls connections across all 3 phases | Replicate layout exactly |
| **R-3** | Keep Ls traces on the same layer (L1) for all phases | Avoids layer-dependent parasitic variation |
| **R-4** | Ls placed between the primary H-bridge output (SW_A) and the transformer | Natural signal flow: bus → H-bridge → Ls → TX |
| **R-5** | Optional DC blocking capacitor (2.2 µF film) in series with Ls | Place near Ls, identical position in each phase |
| **R-6** | Symmetry less critical than LLC resonant matching | 47 µH absorbs PCB parasitic variations easily, but still match for current balance |

### 4.4 Series Inductor Physical Layout

```
  Per Phase (replicated ×3):

  Q1─┐      ┌─Q3
     SW_A    SW_B
  Q2─┘      └─Q4
      │          │
      └── Ls ── TX Primary
      │← 15mm →│←10mm→│

  Total SW_A-to-TX primary path: ~25 mm
  Must be identical (±1 mm) across all 3 phases
```

### 4.5 Series Inductor Current

The series inductor carries the full phase current with a trapezoidal/rectangular waveform:

```
I_Ls_peak ≈ 28 A (primary side, per phase)
I_Ls_rms ≈ I_Ls_peak × duty_factor ≈ 28 × 0.85 ≈ 24 A RMS (per phase)
```

Unlike an LLC resonant tank, the DAB series inductor does not carry high circulating current beyond the load current. The current waveform is trapezoidal rather than sinusoidal, with a simpler EMI spectrum (no resonant ringing). However, the abrupt current transitions at phase-shift boundaries produce broadband noise that must be contained by the power loop layout.

> [!note] Power Transfer Loop vs. Commutation Loop
> Do not confuse the DAB power transfer loop with the commutation loop. The **commutation loop** (analyzed in [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/02-Power Loop Analysis|Power Loop Analysis]]) is the high-frequency path during switching transitions and must be minimized to <8 nH. The **power transfer loop** (C_bus → H-bridge → Ls → TX primary → return) carries the trapezoidal load current and can tolerate more inductance — the extra PCB inductance adds a negligible fraction to the 47 µH series inductor.

## 5. Transformer Common-Mode Current

### 5.1 CM Current Generation

The transformer is the primary source of common-mode (CM) noise coupling between the primary and secondary domains. CM current flows through the inter-winding capacitance (C_winding) driven by the dV/dt across the transformer:

```
I_CM = C_winding × dV/dt

For 3 transformers:
  C_winding ≈ 30 pF per transformer (typical for 10 kW wound transformer)

During ZVS (DAB square-wave excitation):
  dV/dt ≈ 6 kV/µs
  I_CM = 3 × 30e-12 × 6e9 = 0.54 mA (total, 3 phases)

During loss of ZVS:
  dV/dt ≈ 60 kV/µs
  I_CM = 3 × 30e-12 × 60e9 = 5.4 mA (worst case)
```

> [!note] DAB Square-Wave CM Considerations
> The DAB applies rectangular voltage waveforms to the transformer (rich in odd harmonics), unlike LLC's near-sinusoidal excitation. While the peak dV/dt during ZVS is comparable, the abrupt voltage transitions may produce higher average CM current over each switching cycle. The Faraday shield and Y-capacitor design should account for this wider harmonic content.

> [!warning] CM Current Path
> The 0.54–5.4 mA CM current must have a defined, low-impedance return path. If no return path is provided, the CM current flows through parasitic capacitances to the chassis/PE, through the mains earth, and back — radiating along the way. The defined return path is provided by **Y-capacitors** between primary GND and secondary GND, placed at the isolation barrier.

### 5.2 CM Current Mitigation Layout

| Strategy | Implementation | Effectiveness |
|----------|---------------|---------------|
| **Y-capacitors** | 2× 4.7 nF / 3 kV safety-rated (Y1 class) between primary and secondary GND, at isolation barrier | High — provides low-Z return path |
| **Faraday shield** | Grounded copper foil between primary and secondary windings in transformer | High — shunts CM current to primary GND before it reaches secondary |
| **Balanced winding** | Symmetric winding structure reduces net CM voltage | Medium — depends on transformer construction |
| **CM choke on output** | Nanocrystalline CM choke on output cables | High — blocks CM current on output leads |
| **Stitching via fence** | Dense vias around transformer cutout, connecting L1 to L2 GND | Medium — reduces PCB-level coupling |

### 5.3 Y-Capacitor Placement

```
  Primary GND ───┬─── [Y-cap 4.7nF] ───┬─── Secondary GND
                  │                      │
  (at isolation   └─── [Y-cap 4.7nF] ───┘   (at isolation
   barrier, pri         (redundant)           barrier, sec
   side)                                      side)
```

| Parameter | Specification |
|-----------|--------------|
| Capacitance | 4.7 nF each (2 in parallel for redundancy) |
| Voltage rating | ≥3 kV (Y1 safety class) |
| Placement | At isolation barrier, shortest possible path across the slot |
| Leakage current | Total: 2 × 4.7e-9 × 920 × 2π × 150e3 = 8.2 mA (check against safety limit of 10 mA for Class I equipment) |

> [!warning] Y-Capacitor Leakage Current
> The Y-capacitor leakage current at full bus voltage and switching frequency approaches the 10 mA safety limit. Verify with the actual switching waveform (not a continuous sine wave). If needed, reduce to 2.2 nF per capacitor to halve the leakage current. See [[09-Protection and Safety]] for earth leakage requirements.

## 6. Inter-Phase Isolation

### 6.1 Stitching Via Fences Between Phases

Although the three DAB phases share the same primary and secondary voltage domains, they must be isolated from each other to prevent:
- Magnetic coupling between series inductors
- Capacitive coupling between switching nodes
- Conducted noise from one phase's high-dI/dt loop coupling into another phase's gate driver

| Boundary | Via Fence Specification |
|----------|----------------------|
| Phase A ↔ Phase B | Double row of stitching vias (L1 to L2), 2.5 mm pitch, spanning full primary zone height |
| Phase B ↔ Phase C | Same as above |
| Around each transformer cutout | Single row of stitching vias, 3 mm pitch, full perimeter of cutout |
| Board perimeter | Single row, 5 mm pitch |

### 6.2 Via Fence Physical Implementation

```
  Phase A      │ Via Fence │     Phase B      │ Via Fence │     Phase C
               │ ○ ○ ○ ○  │                   │ ○ ○ ○ ○  │
  [Q1-Q4 A]   │ ○ ○ ○ ○  │   [Q1-Q4 B]      │ ○ ○ ○ ○  │   [Q1-Q4 C]
               │ ○ ○ ○ ○  │                   │ ○ ○ ○ ○  │
  [Ls_A]       │ ○ ○ ○ ○  │   [Ls_B]         │ ○ ○ ○ ○  │   [Ls_C]
               │ ○ ○ ○ ○  │                   │ ○ ○ ○ ○  │

  ○ = stitching via (0.3mm, L1 GND pad to L2 GND plane)
  Double row, 2.5mm pitch, staggered
```

### 6.3 Via Fence Shielding Effectiveness

```
For a via fence with pitch p at frequency f:

Shielding effectiveness degrades when:
  p > λ/20

At 200 MHz (highest concern frequency):
  λ = c / f = 3e8 / 200e6 = 1.5 m
  λ/20 = 75 mm

At 2.5 mm pitch, the fence is effective well beyond 200 MHz.
Actual shielding effectiveness: >40 dB up to several GHz.
```

## 7. L2 GND Plane Management

### 7.1 Continuity Rules

The L2 GND plane is the foundation of the EMI strategy. Its continuity must be preserved:

| Zone | L2 GND Plane Rule |
|------|-------------------|
| DC bus input zone | Continuous, no splits |
| Primary bridge zone | Continuous under all gate drivers and sense circuits |
| Isolation barrier | Split into primary GND and secondary GND (only split on the board) |
| Transformer cutout | GND plane removed at cutout; surround with stitching vias |
| Secondary bridge zone | Secondary GND continuous |
| Output zone | Secondary GND continuous |
| Phase boundaries | GND plane continuous across phases (not split between phases) |

> [!warning] GND Plane Splits — Only at Isolation Barrier
> The L2 GND plane may **only** be split at the primary-secondary isolation barrier. Do NOT split the GND plane between phases, between power and signal, or for any other reason. A split GND plane forces return currents to find alternative paths, dramatically increasing loop area and EMI.

### 7.2 GND Plane Voiding Strategy

Where copper must be removed from L2 (e.g., for high-voltage clearance around mounting holes or transformer cutouts):

| Situation | Voiding Strategy |
|-----------|-----------------|
| TO-247 mounting hole | 0.5 mm clearance from M3 hole (insulated bushing provides isolation) |
| Transformer cutout | L2 copper removed 2 mm beyond cutout edge; stitching vias on perimeter |
| High-voltage trace crossing on L3 | Allowed over unbroken L2 (L2 acts as shield, not signal return for HV) |
| Bus bar mounting holes | 1 mm clearance from bolt hole |

## 8. Output Cable EMI

### 8.1 The Output Cable as an Antenna

The output cables connecting the PDU to the EV carry up to 100 A DC. Any CM noise current on these cables radiates efficiently because the cable length (typically 2–5 m) is comparable to λ/4 at EMI frequencies of interest:

```
At 30 MHz: λ = 10 m, λ/4 = 2.5 m → cable is a quarter-wave antenna
At 150 kHz (start of conducted EMI band): λ = 2000 m → cable is electrically short
```

> [!note] DAB Fixed-Frequency Advantage for Output Filtering
> Because DAB operates at a fixed 100 kHz, the output EMI spectrum has energy concentrated at predictable harmonics (100 kHz, 200 kHz, 300 kHz...). This makes output filter design more tractable than LLC, where frequency sweep spreads EMI energy across a wider band.

### 8.2 Output EMI Mitigation

| Strategy | Implementation | Location |
|----------|---------------|----------|
| CM choke | Nanocrystalline toroid, both output conductors through core | At P3 output connector, on-board or external |
| Output filter capacitors | Additional MLCC bank at P3 connector pads | Output zone, last component before connector |
| Cable shielding | Shielded output cable with shield grounded at PDU end | External (cable specification) |
| Ferrite clamp | Snap-on ferrite on output cable | External (field fix if needed) |

### 8.3 Output CM Choke Sizing

```
For conducted EMI compliance (EN 61000-6-3 / CISPR 11 Class B):
  Required attenuation at 150 kHz: ~40 dB (typical)
  Required impedance: Z_CM = 50 × 10^(40/20) = 5 kΩ at 150 kHz

  L_CM = Z_CM / (2πf) = 5000 / (2π × 150e3) = 5.3 mH

  Core: Nanocrystalline toroid (e.g., Vacuumschmelze W424 or equivalent)
  Turns: 8–12 turns of both output conductors
  Current rating: 100 A DC (core must not saturate — nanocrystalline has high B_sat)
```

> [!tip] CM Choke Placement
> Mount the CM choke as close to the output connector P3 as possible. Any PCB trace between the choke and the connector adds parasitic capacitance that bypasses the choke at high frequency. Ideally, the choke is the last component in the signal path before the connector.

## 9. EMI-Critical Component Placement Summary

| Component | EMI Constraint | Placement Rule |
|-----------|---------------|----------------|
| Primary switching nodes (×6) | ≤1.5 cm² area each | L1 only, L2 GND shield underneath |
| Secondary switching nodes (×6) | ≤2.0 cm² area each (more margin) | L1 only, L2 GND shield underneath; active dV/dt from DAB secondary H-bridge |
| Series inductor Ls | Magnetic coupling risk | ≥15 mm from adjacent phase Ls, oriented perpendicular or shielded |
| Transformer | CM capacitance source | Faraday shield in winding, Y-caps at barrier |
| Gate driver signals | Susceptible to dV/dt coupling | Route on L3 under L2 GND shield, away from SW nodes |
| Current sense traces | Susceptible to dI/dt coupling | Kelvin connection, differential pair, L3 |
| Voltage sense traces | Susceptible to dV/dt coupling | High-impedance; route away from switching nodes |
| Y-capacitors | CM return path | At isolation barrier, shortest path |
| Output CM choke | Last filter element | Adjacent to P3 connector |
| Bus decoupling caps | Contain HF current | Directly at MOSFET pads (Tier 0) |

## 10. EMI Testing Considerations

### 10.1 Test Points for Pre-Compliance

Include the following test provisions on the PCB:

| Test Point | Location | Purpose |
|------------|----------|---------|
| SMA connector (50 Ω) at primary SW node | Phase A, L1 | Measure switching waveform with oscilloscope |
| SMA connector at secondary SW node | Phase A, L1 | Secondary switching waveform |
| Current probe loop (0603 0Ω) in DC bus path | Phase A, L1 | Insert Rogowski or clip-on current probe |
| Current probe loop in output path | Output zone | Output ripple current measurement |
| GND test point near isolation barrier | L1, both sides | Measure CM voltage across barrier |

### 10.2 Pre-Compliance EMI Scan Frequencies

| Standard | Frequency Range | Measurement |
|----------|----------------|-------------|
| CISPR 11 Class B (conducted) | 150 kHz – 30 MHz | LISN on input and output |
| CISPR 11 Class B (radiated) | 30 MHz – 1 GHz | Antenna measurement (3 m or 10 m) |
| EN 61000-6-3 | 150 kHz – 30 MHz | Conducted emissions limit |

## 11. Cross-References

- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/__init|DC-DC Board Overview]] — Board summary
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/02-Power Loop Analysis|Power Loop Analysis]] — Commutation loop inductance (drives dV/dt)
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/03-Gate Driver Layout|Gate Driver Layout]] — Isolation barrier, signal routing
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DC-DC/06-Creepage and Clearance|Creepage and Clearance]] — Isolation barrier physical dimensions
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/05-EMI-Aware Layout|AC-Entry EMI-Aware Layout]] — Input-side EMI strategies
- [[09-Protection and Safety]] — EMC compliance requirements, earth leakage limits

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated from LLC to DAB: replaced resonant tank with series inductor, updated switching node count (12 vs 6), DAB ZVS + fixed frequency EMI characteristics, active secondary bridge EMI |
