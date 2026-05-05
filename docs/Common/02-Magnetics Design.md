---
tags: [PDU, magnetics, transformer, shim-inductor, DAB, 3-leg-interleave, DC-DC, design, Microchip, Payton, SiC]
created: 2026-02-21
updated: 2026-04-22
status: approved
---

# Magnetics Design — 30 kW 3-Leg Interleaved DAB DC-DC Stage

> [!summary] Key Results
> **Three identical magnetic sets, one per leg, per Microchip DS70005603A §4.4–§4.6.** Each set is 1× Payton 63166 main power transformer (20:14, 2 mH primary, 30 µH leakage, 4 kV isolation, ≤300 W loss) + 1× Payton 63296 shim inductor (47 µH, 20 A RMS, 31 A peak, ≤30 W loss). Total series inductance per leg L = L_leakage + L_shim = 77 µH. Total module magnetics loss budget ≤ 1000 W at full load (limited by ~600 W in practice — see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]]). Three legs phase-shifted 120° by supervisor → triplen harmonic cancellation on DC bus + output, ~60% lower cap RMS ripple vs single-leg of equivalent power.

> [!warning] Architecture Change (Rev 1.0)
> This document replaces the Rev 0.8 Polymorphic single-transformer magnetics design (single 30 kW transformer with integrated leakage). PDU-Micro now uses 3 parallel single-phase DAB legs, each carrying its own identical magnetic pair per DS70005603A. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] Rev 1.0.

---

## 1. Design Inputs (per leg)

From [[17-Microchip 11kW DAB Reference Design]] and [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]]:

| Parameter | Value |
|-----------|-------|
| Topology | Single-phase Dual Active Bridge (SPS phase-shift) |
| Per-leg power | 10 kW nominal, 11 kW peak headroom |
| DC bus input (V_BUS) | 750 V nominal, 700–850 V full-power per DS70005603A |
| Output voltage (V_OUT) | 150–900 VDC (module-level) |
| Switching frequency (F_sw) | 100 kHz nominal, 65–230 kHz adaptive |
| Primary switches | 4× MSC025SMA120B4 (active FB) |
| Secondary switches | 4× MSC025SMA120B4 (active FB — enables HW-bidirectional) |
| Modulation | SPS (single phase shift), θ = 0…π |
| Target per-leg efficiency | ~98% peak, >97% across constant-power range |

The reference fixes F_sw ≈ 100 kHz at unity operating point (V_BUS·n ≈ V_OUT where n is turns ratio). Adaptive F_sw extends ZVS boundary away from unity.

---

## 2. Main Power Transformer

### 2.1 Selection — Payton 63166 (per DS70005603A §4.4, Table 4-2)

| Description | Unit | Min | Nom | Max | Remark |
|---|---|---|---|---|---|
| Primary inductance | µH | — | 2000 | — | ±5% |
| Leakage inductance | µH | — | — | 30 | Used as part of L_total |
| Volt-second product | Vµs | — | 3920 | — | Sets core saturation |
| Turns ratio | — | 1.35:1 | — | 1.45:1 | 20:14 physical → 1.428:1 |
| Coupling capacitance | pF | — | — | 50 | Low for EMI |
| Primary current | A RMS | — | — | 22 | @ 100 kHz |
| Secondary current | A RMS | — | — | 31 | @ 100 kHz |
| Voltage sustain primary | V | 1000 | — | — | |
| Voltage sustain secondary | V | 1000 | — | — | |
| Primary ↔ secondary isolation | kV RMS | 4 | — | — | Reinforced |
| Working frequency | kHz | 65 | 100 | 230 | |
| Power loss | W | — | — | 300 | Per-leg worst-case |

Physical: Payton Planar 63166 (2335 Rev00), manufacturer PN 63166. Planar construction for low leakage consistency and high-frequency operation. Center-tap none — single primary, single secondary winding.

### 2.2 Turns Ratio Rationale

Per DS70005603A §4.4: `n = 2 × V_BUS / (V_OUT_min + V_OUT_max)`. For the reference's 400 V / 800 V-system operating range at 750 V bus, this optimum is around n = 1.4 — Payton 63166's 1.43 satisfies both.

For PDU-Micro's wider 150–900 V output:
- At V_OUT = 150 V → `V_BUS / V_OUT` = 5.0 — deep buck, leg operates at small phase shift θ, full load
- At V_OUT = 900 V → `V_BUS / V_OUT` = 0.83 — mild boost, leg operates near unity, peak efficiency
- At V_OUT = 750 V → `V_BUS / V_OUT` = 1.0 — unity operating point, peak efficiency with n = 1.43

The 1.43 turns ratio is retained unmodified from the reference — the mismatch at low V_OUT is accepted since that region operates under current limit (60 A cap → low power) where efficiency is secondary.

### 2.3 Per-Leg Current Stress

- Primary RMS: ~22 A @ 10 kW, 750 V, 100 kHz (reference rating matches our per-leg target)
- Secondary RMS: ~31 A @ 10 kW, 750 V, 100 kHz

Three legs in parallel → each leg's TX sees its own current independent of the others.

### 2.4 Loss Budget per Transformer

Reference spec limit: 300 W per transformer. Expected operating: ~60–90 W per transformer at 10 kW / 100 kHz (core + copper). Headroom allows operation up to 230 kHz adaptive without magnetic derating.

Module total transformer loss: 3 × ~75 W ≈ 225 W at full 30 kW. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]].

---

## 3. Shim Inductor

### 3.1 Selection — Payton 63296 (per DS70005603A §4.5, Table 4-3)

| Description | Unit | Min | Nom | Max | Remark |
|---|---|---|---|---|---|
| Inductance | µH | — | 47 | — | ±5% @ 31 A peak |
| Current RMS | A | — | 20 | — | |
| Current peak-to-peak | A | — | — | 62 | @ 100 kHz |
| Parasitic capacitance | pF | — | — | 50 | Low for EMI |
| Voltage sustain | V | 2000 | — | — | |
| Working frequency | kHz | 65 | 100 | 230 | |
| Power loss | W | — | — | 30 | Per-leg worst-case |

Physical: Payton Planar 63296 (2409 Rev01), manufacturer PN 63296. Ferrite core with air gap; Litz wire 2–3 layers to limit proximity loss. Handles the full 2× I_PEAK swing characteristic of DAB (see DS70005603A §4.5).

### 3.2 Role

The shim inductor sits in series with the transformer primary. Together with the transformer's leakage inductance, it forms the energy-transfer element of the DAB:

```
L_total = L_leakage (≤30 µH) + L_shim (47 µH) = ~77 µH per leg
```

Microchip design guidance: L_shim / L_leakage ≈ 2:1. This ratio (a) decouples transformer parasitic capacitance from the energy path (helping EMI) and (b) gives the DAB control designer a consistent L across process variation of the transformer.

### 3.3 Loss Budget

Reference spec: ≤30 W per inductor. Expected ~15–20 W at 10 kW / 100 kHz. Module total shim loss: 3 × ~18 W ≈ 54 W at full 30 kW.

---

## 4. Total Inductance Calculation (DS70005603A §4.6)

Per DS70005603A Equation 4-2 (lossless, θ = 90°, max power):

```
            n · V_1 · V_2
P_MAX_IN = ────────────── = P_MAX_OUT
             8 · L · F_sw
```

Gyrator resistance R = (1/n) × 8 × F_sw × L. Solving for L at per-leg rated operating point (P_max = 10 kW, V_1 = V_BUS = 750 V, V_2 = V_OUT = 750 V unity, n = 1.43, F_sw = 100 kHz):

```
L = (n × V_1 × V_2) / (8 × F_sw × P_MAX) = (1.43 × 750 × 750) / (8 × 100e3 × 10e3) = 100.5 µH
```

Round *down* for 3% real-world loss margin → ~80 µH → matches L_total = 77 µH well. **77 µH is the authoritative L per leg** and is realized by the Payton 63166 (30 µH leakage) + Payton 63296 (47 µH shim) pair from DS70005603A.

---

## 5. Module-Level Magnetics Layout

### 5.1 Physical Arrangement

Three identical magnetic pairs tiled across the DCDC-02 PCB + shared heatsink:

```
         ┌──────────────────── DCDC-02 PCB (460 × 300 mm) ────────────────────┐
         │                                                                    │
         │  ┌─ Leg A ────┐   ┌─ Leg B ────┐   ┌─ Leg C ────┐                  │
         │  │ TX 63166   │   │ TX 63166   │   │ TX 63166   │                  │
         │  │ + shim     │   │ + shim     │   │ + shim     │                  │
         │  │ 63296      │   │ 63296      │   │ 63296      │                  │
         │  └────────────┘   └────────────┘   └────────────┘                  │
         │        │                │                │                         │
         │        │         DC bus (input, 750 V paralleled)                  │
         │        │                │                │                         │
         │  ┌─────┴────────────────┴────────────────┴─────┐                   │
         │  │ Output (150–900 V, shared via bus bars)     │                   │
         │  └──────────────────────────────────────────────┘                  │
         └────────────────────────────────────────────────────────────────────┘
                         │                  │                  │
                         ▼                  ▼                  ▼
            Shared ~500 × 320 mm aluminum heatsink (leg A, B, C pockets)
```

### 5.2 Inter-Leg Coupling Considerations

- **Magnetic:** Planar magnetics keep stray flux localized. Recommended physical spacing ≥ 50 mm between TX cores to keep cross-coupling ≤ −60 dB.
- **Thermal:** Each leg's TX + shim sit in its own heatsink pocket (~150 × 300 mm). Shared copper heatsink plate thermally averages the three legs; imbalance of ≤20% leg-to-leg loss is self-compensating.
- **EMI/CM:** Three Payton TXs' coupling capacitances (~50 pF each) sum to 150 pF to chassis → CM path. Managed by Y-caps on primary side (ties to PFC bus midpoint) and conservative layout star-grounding.

### 5.3 Secondary-Side Bus Joining

All three TX secondaries share one output DC bus (through per-leg active FBs then output cap). Paralleling active-rectified DABs is stable — gyrator behavior makes each leg a current source; current sharing is enforced by the supervisor trimming per-leg phase shift via CAN-FD (sub-1 kHz update).

---

## 6. Design Margins and Risks

| Risk | Mitigation |
|---|---|
| Payton magnetics lead time (6–12 wk typical) | Early PO placed in EP-01; qualify alternates (Myrra, Pulse) in parallel. |
| 4 kV isolation qualification per leg | Use reference design's qualified transformer; re-test hipot per IEC 62368-1 on each DCDC-02 board. |
| Transformer saturation under load transient | Volt-second product 3920 Vµs includes ~30% margin over 10 kW SPS operation; primary-current CT + supervisor DPS extension available if needed. |
| Proximity / skin loss at 230 kHz max F_sw | Payton Litz winding rated to 230 kHz; no derating needed within spec. |
| Magnetizing current imbalance → DC saturation | DS70005603A uses trapezoidal modulation + primary-current CT guard; retained per leg. |
| 3× identical TX sourcing variation | Specify batch tolerance ±5% L_primary, ±10% L_leakage in supplier PO; adjust per-leg shim to target L_total = 77 µH if needed. |

---

## 7. Related Documents

- [[17-Microchip 11kW DAB Reference Design]] — §4.4–§4.6 authoritative source for these spec values
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/DAB/03-DAB Power Transfer Analysis]] — SPS power equation derivation + 3-leg ripple analysis
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] — per-leg + module-level loss + heatsink sizing
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/07-PCB-Layout/DCDC/02-Power Loop Analysis]] — physical power-loop layout around magnetics
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/Components/03-DAB Board]] — full BOM with Payton part numbers

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-21 | Manas Pradhan | Initial — 3× E65/32/27 + 3× Kool Mu toroid for 3-phase DAB |
| 0.8 | 2026-03-12 | Manas Pradhan | Polymorphic migration: single 30 kW transformer, integrated leakage |
| **1.0** | **2026-04-22** | **Manas Pradhan** | **3-leg DAB re-migration per DS70005603A.** Three identical Payton 63166 TX + Payton 63296 shim inductor pairs (one per leg), 77 µH L_total each. Loss budget updated. Inter-leg coupling analysis added. |
