---
tags: [PDU, magnetics, DAB, transformer, inductor, design, Microchip]
created: 2026-02-21
status: draft
---

# Magnetics Design — 30 kW DAB DC-DC Stage

> [!summary] Key Results
> **Per phase (10 kW):** Series inductance Ls = 47 µH, Transformer: E65/32/27 core (3C97), Np = 20, Ns = 20, n = 1.0. DC blocking capacitor: 2.2 µF film. Total magnetics loss ≈ 40 W/phase (99.6% magnetics efficiency at design center). No resonant capacitor bank required.

## 1. Design Inputs

From [[01-Topology Selection]] §4:

| Parameter | Value |
|-----------|-------|
| Topology | 3-phase interleaved DAB full-bridge |
| Power per phase | 10 kW |
| DC bus input (V1) | 650–920 VDC (from Vienna PFC) |
| Output voltage (V2) | 150–1000 VDC |
| Switching frequency (fs) | 100 kHz (fixed) |
| Turns ratio (n) | 1.0 (1:1) |
| Modulation | Single-phase-shift (SPS) |
| Target efficiency | >98% (DC-DC stage) |

Key difference from LLC: DAB uses square-wave excitation at FIXED frequency. No frequency modulation. The transformer sees rectangular voltage waveforms, not sinusoidal resonant currents.

## 2. Transformer Turns Ratio

### 2.1 Voltage Matching Principle

For DAB, n = N1/N2 sets the voltage matching point. At V1 = n·V2, the DAB operates at unity voltage ratio (d = 1), minimizing circulating current and maximizing efficiency.

### 2.2 Ratio Selection

With V1 (DC bus) = 800 V nominal and V2 (output) spanning 150–1000 V, n = 1.0 optimizes for the 700–900 V output band where most CCS charging occurs.

### 2.3 Voltage Ratio Across Operating Points

| Vo (V) | Vbus (V) | d = V1/(n·V2) | Notes |
|--------|----------|---------------|-------|
| 200 | 650 | 3.25 | Far from unity, high circulating current |
| 400 | 700 | 1.75 | Moderate mismatch |
| 600 | 750 | 1.25 | Acceptable |
| 800 | 800 | 1.00 | Unity — optimal efficiency |
| 1000 | 920 | 0.92 | Near unity — excellent efficiency |

## 3. Series Inductance Design

This is the core design section — replaces the LLC resonant tank. No resonant capacitor.

### 3.1 DAB Power Transfer Equation

$$P = \frac{n \cdot V_1 \cdot V_2 \cdot \varphi \cdot (\pi - |\varphi|)}{2\pi^2 \cdot f_s \cdot L_s}$$

where $\varphi$ is phase shift in radians, $f_s$ is switching frequency, $L_s$ is total series inductance.

### 3.2 Sizing Ls for Rated Power

At rated power (10 kW/phase), V1 = 800 V, V2 = 800 V, n = 1, fs = 100 kHz. Target phase shift $\varphi = \pi/6$ (30°) at rated load for reasonable ZVS margin.

Rearranging for Ls:

$$L_s = \frac{n \cdot V_1 \cdot V_2 \cdot \varphi \cdot (\pi - \varphi)}{2\pi^2 \cdot f_s \cdot P}$$

$$= \frac{1 \times 800 \times 800 \times (\pi/6) \times (\pi - \pi/6)}{2\pi^2 \times 100 \times 10^3 \times 10 \times 10^3}$$

$$= \frac{640{,}000 \times 0.5236 \times 2.618}{19.74 \times 10^6}$$

$$= \frac{640{,}000 \times 1.370}{19.74 \times 10^6} = \frac{877{,}214}{19{,}739{,}209} \approx 44.4 \text{ µH}$$

**Selected: Ls = 47 µH** (includes ~10 µH transformer leakage + 37 µH external inductor).

### 3.3 Phase-Shift Range Across Operating Points

Table showing $\varphi$ required at each V2 point, given Ls = 47 µH:

| V2 (V) | V1 (V) | P (W) | φ (deg) | φ (rad) | ZVS margin |
|--------|--------|-------|---------|---------|------------|
| 200 | 650 | 6,667 | ~38° | 0.66 | Marginal |
| 400 | 700 | 10,000 | ~32° | 0.56 | OK |
| 600 | 750 | 10,000 | ~22° | 0.38 | Good |
| 800 | 800 | 10,000 | ~18° | 0.31 | Excellent |
| 1000 | 920 | 10,000 | ~14° | 0.24 | Excellent |

### 3.4 Integrated vs. Discrete Inductance

**Strategy: ~10 µH from transformer leakage + 37 µH external inductor.**

- External inductor: PQ40/40 or Kool Mµ toroid
- Allows precise control of Ls value
- Same approach as Microchip 11 kW DAB reference design

## 4. Transformer Design

### 4.1 Core Selection

**Core: E65/32/27 (3C97 ferrite)** — same core family as previous LLC design but different operating conditions.

| Parameter | Value |
|-----------|-------|
| Core type | E65/32/27 |
| Material | 3C97 (Ferroxcube) or N97 (TDK) |
| Effective area (Ae) | 535 mm² |
| Effective volume (Ve) | 79,400 mm³ |
| Effective length (le) | 148 mm |
| Window area (Aw) | ~530 mm² |
| Saturation (Bsat at 100°C) | ~350 mT |

DAB uses square-wave excitation at fixed 100 kHz. For a full-bridge DAB with SPS modulation, each bridge applies ±Vdc for half the switching period. The peak flux density is:

$$B_{pk} = \frac{V_1}{4 \cdot N_p \cdot f_s \cdot A_e}$$

**Turns calculation at target Bpk:**

For Bpk ≈ 200 mT (well below 350 mT saturation):

$$N_p = \frac{V_1}{4 \cdot B_{pk} \cdot f_s \cdot A_e} = \frac{800}{4 \times 0.2 \times 100 \times 10^3 \times 535 \times 10^{-6}} = \frac{800}{42.8} = 18.7 \rightarrow 20$$

**Verification at Np = 20:**

- At V1 = 800 V (nominal): Bpk = 800 / (4 × 20 × 100e3 × 535e-6) = 800 / 4.28 = **187 mT**
- At V1 = 920 V (worst case): Bpk = 920 / 4.28 = **215 mT**

Saturation margin: 350 / 215 = 1.63:1 at worst case. Acceptable for 100°C operation.

**Selected: Np = Ns = 20, n = 1.0. Bpk = 187–215 mT across operating range.**

### 4.2 Winding Design

DAB carries both load current and circulating current. The current waveform is trapezoidal (not sinusoidal as in LLC near resonance).

**Primary RMS current at 10 kW / 800 V:**

$$I_{1,rms} \approx \frac{P}{V_1} \times \text{waveform factor} \approx 15\text{–}18 \text{ A}$$

**Wire selection:**
- Litz wire: 44 AWG × 600 strands (1.5 mm² equivalent cross-section)
- Current density: ~12 A/mm² at 18 A

**Winding arrangement options:**
- Interleaved P-S-P-S for minimum leakage (but some leakage is desired for Ls contribution)
- P-S sandwich with controlled insulation spacing to achieve ~10 µH leakage inductance

### 4.3 DC Blocking Capacitor

A small film capacitor in series with the transformer primary prevents DC bias and transformer saturation due to bridge switching asymmetry.

| Parameter | Value |
|-----------|-------|
| Capacitance | 2.2 µF |
| Type | Polypropylene film |
| Voltage rating | 1000 V |
| Purpose | DC blocking (NOT a resonant element) |
| ESR loss | <0.5 W (negligible) |

> [!note] DC Blocking vs. Resonant Capacitor
> This capacitor is strictly a safety measure to prevent transformer DC saturation. It is NOT part of a resonant tank. Its impedance at 100 kHz is ~0.72 Ω — negligible compared to the series inductance impedance (~29.5 Ω). The elimination of the LLC resonant capacitor bank (72× C0G MLCCs per phase) is a major simplification.

### 4.4 Core Loss Estimate

Using Steinmetz equation for 3C97 at 100 kHz, ~190 mT:

From manufacturer loss curves: ~150 kW/m³ at this operating point.

$$P_{core} = 150 \times 10^3 \times 79.4 \times 10^{-6} = 11.9 \text{ W}$$

**Transformer core loss: 10–15 W** depending on operating point (187–215 mT range).

### 4.5 Copper Loss Estimate

The trapezoidal current waveform in a DAB has higher harmonic content than the near-sinusoidal LLC waveform, increasing high-frequency winding losses.

**Primary copper loss:** ~15–20 W at design center (800 V, 10 kW)

**Secondary copper loss:** ~10–15 W at design center

> [!note] Load dependence
> Copper losses scale with current squared. At low output voltage (high current), losses increase significantly. At the 800 V design center, total copper loss is moderate (~25–35 W). At 300 V worst case, copper loss can reach 45–50 W.

### 4.6 Thermal

Total transformer loss at design center: ~40 W per phase. Forced-air cooling required (>3 m/s airflow over core surfaces).

## 5. External Series Inductor

### 5.1 Requirements

| Parameter | Value |
|-----------|-------|
| Inductance | 37 µH |
| RMS current | 15–18 A (design center), up to ~25 A (worst case) |
| Frequency | 100 kHz (fixed) |
| Core | PQ40/40 or Kool Mµ toroid |

### 5.2 Core Selection

**Recommendation: Kool Mµ or XFlux toroid (Magnetics Inc.)**

Powder cores handle DC bias gracefully with soft saturation characteristics. No discrete air gap needed (distributed gap inherent in powder core structure). Better EMI performance than gapped ferrite (no fringing flux).

### 5.3 Inductor Loss Estimate

- Core loss: ~4 W
- Copper loss: ~6 W
- **Total inductor loss: ~10 W**

## 6. Loss Budget Summary (Per Phase, 10 kW)

| Component | Loss (W) | Notes |
|-----------|----------|-------|
| Transformer core | 10–15 | 3C97, E65/32/27, 187–215 mT |
| Transformer copper | 18–30 | Litz wire, trapezoidal current |
| Series inductor | 10 | Kool Mµ toroid, 37 µH |
| DC blocking capacitor | <1 | Film cap, negligible ESR |
| **Total magnetics** | **39–56** | Range: 800 V nom to 300 V worst case |

At 800 V design point: ~39 W → **99.6% magnetics efficiency**
At 600 V typical: ~45 W → **99.55% magnetics efficiency**
At 300 V worst case: ~56 W → **99.4% magnetics efficiency**

> [!tip] Component count reduction
> No resonant capacitor losses — eliminated 72× C0G MLCCs per phase and their ~5 W ESR loss. The DC blocking film cap adds <1 W.

## 7. Comparison with Previous LLC Magnetics

| Parameter | LLC (previous) | DAB (current) |
|-----------|---------------|---------------|
| Resonant inductor | 43 µH (Lr) | 47 µH (Ls) — similar |
| Resonant capacitor | 26 nF (72× MLCCs/phase) | None |
| Magnetizing inductance | 258 µH (Lm) | N/A (not a design parameter) |
| Transformer excitation | Sinusoidal (near resonance) | Square-wave (fixed frequency) |
| Core flux | 57–72 mT | 187–215 mT (higher, but OK) |
| Transformer turns | Np = 21, Ns = 42 (n = 2) | Np = 20, Ns = 20 (n = 1) |
| Total magnetics loss | ~52 W/phase | ~45 W/phase (slightly better due to no Cr ESR) |
| Component count | Core + Lr core + 72 MLCCs | Core + Ls core + 1 film cap |

## 8. Bill of Materials — Magnetics (Per Phase)

| Component | Part / Specification | Qty | Notes |
|-----------|---------------------|-----|-------|
| Transformer core | E65/32/27, 3C97 (Ferroxcube) | 1 set | Core pair |
| Transformer bobbin | B65/32 (Ferroxcube) | 1 | With pin header |
| Primary winding | Litz 44 AWG × 600 strands, 20 turns | — | P-S sandwich, ~10 µH leakage |
| Secondary winding | Litz 44 AWG × 600 strands, 20 turns | — | Matched to primary (n = 1) |
| Interlayer insulation | Kapton tape, 0.05 mm × 3 layers | — | 5 kV isolation class |
| Series inductor | Kool Mµ toroid + litz wire, 37 µH | 1 | Magnetics Inc., distributed gap |
| DC blocking capacitor | 2.2 µF polypropylene film, 1000 V | 1 | Series with primary winding |

**× 3 phases for the complete 30 kW module.**

## 9. Design Risks and Open Items

| Risk / Item | Status | Mitigation |
|-------------|--------|------------|
| Higher Bpk in DAB transformer (215 mT vs. 72 mT in LLC) — closer to saturation | Open | Margin 1.63:1 at worst case; monitor temperature-dependent Bsat; consider Np = 22 if margin insufficient |
| DC blocking cap failure could saturate transformer | Open | Use high-reliability film cap; add DC current monitoring on primary; firmware fault detection |
| Trapezoidal current waveform increases high-frequency winding losses | Open | Litz wire mitigates; verify with prototype impedance analyzer measurement |
| ZVS at low output voltage (high d ratio) | Open | Verify with [[03-DAB Power Transfer Analysis]]; may require extended-phase-shift modulation at V2 < 300 V |
| Litz wire sourcing (44 AWG × 600) | Open | Confirm availability; 46 AWG × 800 is an alternative |
| Core thermal interface to heatsink | Open | Thermal pad between core and chassis; include in thermal design |

## 10. Next Steps

- [ ] DAB power transfer analysis and ZVS verification → [[03-DAB Power Transfer Analysis]]
- [ ] Thermal simulation with updated losses → [[04-Thermal Budget]]
- [ ] Prototype winding — build one transformer, measure Ls (leakage inductance)

## 11. References

- [[01-Topology Selection]] — Architecture and DAB specifications
- Microchip 11 kW DAB reference design (AN5522) — series inductance sizing methodology
- Ferroxcube E65/32/27 datasheet — core dimensions and material properties
- Magnetics Inc. Kool Mµ powder core catalog — toroid selection guide
- R. W. De Doncker, D. M. Divan, M. H. Kheraluwala, "A Three-Phase Soft-Switched High-Power-Density DC/DC Converter for High-Power Applications," IEEE Trans. Industry Applications, 1991
- R. Erickson & D. Maksimović, *Fundamentals of Power Electronics*, 3rd ed.
- F. Krismer, J. W. Kolar, "Efficiency-Optimized High-Current Dual Active Bridge Converter for Automotive Applications," IEEE Trans. Industrial Electronics, 2012

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (LLC resonant tank design) |
| 1.0 | 2026-02-23 | Manas Pradhan | Complete rewrite for DAB topology — replaced LLC resonant tank with DAB series inductance, removed resonant capacitor, updated turns ratio to n=1, added DC blocking capacitor |
