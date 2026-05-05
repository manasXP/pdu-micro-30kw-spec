---
tags: [PDU, EMI, EMC, filter, Vienna, DAB, 3-leg-interleave, conducted-emissions, EN-55032, Microchip]
created: 2026-02-22
updated: 2026-04-22
status: approved
---

# EMI Filter Design — 30 kW PDU Input Stage

> [!summary] Key Results
> Two-stage LC filter: CM choke 1 (3.3 mH nanocrystalline) + CM choke 2 (1.0 mH MnZn ferrite) + DM capacitors (2.2 µF X2 per phase) + Y-caps (10 nF Y2 per line). Total filter attenuation >50 dB at 150 kHz. Estimated filter volume ~0.8 L, mass ~2.5 kg. Meets EN 55032 Class B with ≥6 dB design margin.
>
> **Two favourable properties of the Rev 1.0 architecture:**
> 1. The 140 kHz PFC (3-level) pushes the fundamental ripple to 280 kHz — well above the 150 kHz EN 55032 band start.
> 2. The **3-leg DAB** with 120° PWM phase-shift cancels 1st + 2nd harmonics on the DC bus, so the DC-DC stage *no longer* back-injects significant 100 kHz content to the PFC bus. This reduces a CM path that existed in the Rev 0.8 Polymorphic design.

> [!note] AC-Entry Board Orientation
> The AC-Entry board (AC-ENTRY-02) mounts vertically behind the rear panel in the 3U rack enclosure. The EMI filter (Zone A) sits on this vertical board, with the P1b bus bar (~80-120mm) connecting to the PFC board on the heatsink. The vertical orientation and P1b interconnect should be considered for EMI current path analysis -- the bus bar adds ~5-8 nH parasitic inductance between the filter output and the PFC switching stage.

## 1. EMC Requirements

### 1.1 Applicable Standards

| Standard | Scope | Applies to |
|----------|-------|-----------|
| **EN 55032 (CISPR 32) Class B** | Conducted emissions, 150 kHz -- 30 MHz | Primary EMC target for CE marking |
| **EN 61000-3-12** | Harmonic currents (16--75 A/phase) | Input current distortion |
| **EN 61000-4-2/3/4/5/6/8/11** | Immunity (ESD, surge, EFT, RF, dips) | Via IEC 61851-21-2 for EVSE |
| IEC 61851-21-2 | EMC for EV charging equipment | Master standard referencing EN 61000 series |

### 1.2 EN 55032 Class B Conducted Emission Limits

| Frequency Range | Quasi-Peak Limit (dBuV) | Average Limit (dBuV) |
|----------------|------------------------|---------------------|
| 150 kHz -- 500 kHz | 66 -> 56 (log-linear) | 56 -> 46 (log-linear) |
| 500 kHz -- 5 MHz | 56 | 46 |
| 5 MHz -- 30 MHz | 60 | 50 |

> [!note] With the 140 kHz PFC switching frequency, the fundamental switching harmonic falls just below the 150 kHz band edge. The effective ripple frequency (280 kHz, due to 3-level doubling) is well inside the band but benefits from the higher limit at 150 kHz that slopes down to 56 dBuV at 500 kHz. Compared to a lower fsw design where 3rd/4th harmonics land at 150 kHz, this is a more favorable situation.

### 1.3 EN 61000-3-12 Harmonic Current Limits

For 3-phase balanced equipment at Rsce = 33 (typical public grid):

| Harmonic | Limit (% of Iref) | Absolute at 43 A ref (A) |
|----------|-------------------|--------------------------|
| 5th | 10.7% | 4.6 |
| 7th | 7.2% | 3.1 |
| 11th | 3.1% | 1.3 |
| 13th | 2.0% | 0.9 |
| THC | 13% | 5.6 |

The Vienna PFC with dq-frame current control achieves THDi < 3% at full load (per [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] Section 7). Harmonic compliance is met by the active PFC -- no passive harmonic filter needed.

### 1.4 Immunity Test Levels (IEC 61851-21-2)

| Test | Standard | Level | Specification |
|------|----------|-------|--------------|
| ESD | EN 61000-4-2 | 3 | +/-6 kV contact, +/-8 kV air |
| Radiated RF | EN 61000-4-3 | 3 | 10 V/m, 80 MHz -- 1 GHz |
| EFT/Burst | EN 61000-4-4 | 3 / 2 | 2 kV (power) / 1 kV (signal) |
| Surge | EN 61000-4-5 | 3 | 2 kV L-E, 1 kV L-L |
| Conducted RF | EN 61000-4-6 | 3 | 10 Vrms, 150 kHz -- 80 MHz |
| Voltage dips | EN 61000-4-11 | Per table | 0%, 40%, 70% dip; 250-cycle interruption |

The input EMI filter also provides surge attenuation. A dedicated metal-oxide varistor (MOV) stage handles the 2 kV surge per EN 61000-4-5.

## 2. Noise Source Analysis

### 2.1 Vienna Rectifier Switching Noise

From [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] Section 3.3 and the [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/PFC/10-Microchip Vienna PFC Reference Design]] (MSCSICPFC/REF5):
- Switching frequency: **140 kHz** per switch cell
- 3-level topology -> effective ripple frequency **280 kHz** (double the switching frequency)
- SiC MOSFETs (Microchip MSCSM120VR1M16CTPAG module): dV/dt ~ 20--35 kV/us

**Differential-mode (DM) noise spectrum:**

The Vienna rectifier produces a 3-level PWM voltage at each phase. With fsw = 140 kHz:

| Harmonic | Frequency (kHz) | In EN 55032 band? |
|----------|-----------------|-------------------|
| 1st | 140 | Marginal (just below 150 kHz start) |
| **2nd (effective ripple)** | **280** | **Yes** |
| 3rd | 420 | Yes |
| 4th | 560 | Yes |
| 5th | 700 | Yes |

> [!tip] 280 kHz effective ripple is favorable for EMI filtering
> Because the 3-level effective ripple frequency (280 kHz) is well above the 150 kHz band start, the first significant in-band harmonic avoids the most critical corner of the EN 55032 limit curve. The limit at 280 kHz is approximately 60 dBuV QP (interpolated on the log-linear slope), which is 6 dB more relaxed than the 500 kHz floor. Additionally, unfiltered DM noise at 280 kHz is naturally lower than at 150 kHz due to the 1/f rolloff of the switching noise envelope.

The 3-level switching reduces DM noise compared to 2-level by ~6 dB (halved voltage step). Based on MSCSICPFC/REF5 measured noise data, unfiltered DM noise at the effective ripple frequency (280 kHz) is estimated at **95--105 dBuV**.

Required DM attenuation at 280 kHz (worst-case in-band harmonic):

$$A_{DM,req} = 105 - 60 + 6 = 51 \text{ dB (with 6 dB margin)}$$

At 150 kHz itself, the fundamental (140 kHz) is just below the band edge. Any residual sideband energy at 150 kHz is estimated at ~90 dBuV, requiring:

$$A_{DM,req,150k} = 90 - 66 + 6 = 30 \text{ dB (with 6 dB margin)}$$

This is significantly less demanding than the previous 50 dB requirement at 150 kHz, giving the filter design more headroom.

### 2.2 Common-Mode (CM) Noise Sources

| CM Parasitic | Typical Value | Impact |
|-------------|--------------|--------|
| SiC MOSFET drain-to-heatsink (Cdh) | 30--80 pF per module (MSCSM120VR1M16CTPAG) | Dominant below 5 MHz |
| DC-DC transformer interwinding (Cw) | 10--50 pF (litz wire) | Significant 1--10 MHz; less impactful with passive secondary (no secondary switching dV/dt) |
| Heatsink-to-PE chassis (Chp) | 10--100 pF | Path to LISN measurement |
| Gate driver isolation (Cio) | 2--5 pF | Negligible |

> [!note] Integrated SiC module parasitic capacitance
> The Microchip MSCSM120VR1M16CTPAG SiC power module has an integrated baseplate design that may exhibit lower drain-to-heatsink capacitance (Cdh) compared to discrete TO-247 devices mounted on a separate heatsink. The module's internal insulation layer is optimized for thermal and electrical performance. Estimated Cdh is 30--80 pF per module vs. 50--100 pF per discrete device. This is a favorable change for CM noise.

At dV/dt = 35 kV/us and Cdh = 80 pF per module (3 PFC half-bridge modules):

$$I_{CM,peak} = C_{total} \times \frac{dV}{dt} = 240 \times 10^{-12} \times 35 \times 10^{9} = 8.4 \text{ A peak (impulse)}$$

This is a reduction from the discrete-device estimate of 21 A peak. The CM current impulse is very short-lived but produces broadband noise extending to 30+ MHz. Estimated unfiltered CM noise: **85--95 dBuV** in the 150 kHz -- 5 MHz range.

Required CM attenuation at 150 kHz:

$$A_{CM,req} = 95 - 66 + 6 = 35 \text{ dB (with 6 dB margin)}$$

### 2.3 DC-DC Stage Noise

The single-phase full-bridge DC-DC stage operates at a **fixed 140 kHz** switching frequency. The fixed frequency produces a discrete, predictable emission spectrum.

**Key noise characteristics of the DC-DC stage:**

- **Fixed frequency = narrower emission spectrum:** The 140 kHz fundamental and its harmonics (280, 420, 560 kHz...) are sharply defined lines rather than a smeared band. This makes filtering more predictable and allows tighter notch-style output filtering if needed.
- **Primary-side active switching only:** The primary full-bridge uses 4x MSC025SMA120B4 SiC MOSFETs. The secondary uses passive SiC Schottky diode rectification, which does not generate switching-induced CM noise through the transformer interwinding capacitance — a significant EMI advantage over an active secondary bridge.
- **Single-phase output ripple:** Unlike the former 3-phase interleaved design where interleaving cancelled output ripple harmonics, the single-phase converter produces the full switching ripple at 140 kHz and its harmonics on the DC output. This may require a slightly larger output filter (LC) to meet output-side conducted emission limits.

**Impact on input-side EMI:**

The DC-DC noise reaches the AC input through the DC bus -> PFC -> input path, attenuated by at least 40 dB by the PFC control loop and bus capacitors. The fixed-frequency nature means any residual noise at the AC input appears as discrete spectral lines at 140 kHz multiples, which are well-handled by the two-stage LC filter.

> [!warning] DC-DC output ripple — no interleaving cancellation
> The single-phase converter produces full output voltage and current ripple at 140 kHz (and harmonics). The former 3-phase interleaved design benefited from ripple cancellation at the fundamental, with residual ripple appearing at 3x the switching frequency (300 kHz). The output filter capacitor bank and/or an additional LC stage may need to be larger to achieve equivalent output ripple performance. This is addressed in the DC output filter design, not in this AC input filter document.

## 3. Filter Topology

### 3.1 Two-Stage CM/DM Filter

```
AC Input    +--------+    +------+    +--------+    +------+    To PFC
  L1 -------|        |----| Cx1  |----|        |----| Cx2  |---- L1'
  L2 -------|  CM    |----| (DM) |----|  CM    |----| (DM) |---- L2'
  L3 -------|Choke 1 |----| (DM) |----|Choke 2 |----| (DM) |---- L3'
  PE ---+---|        |--+-|      |--+-|        |--+-|      |---- PE
        |   +--------+  | +------+  | +--------+  | +------+
        |               |           |              |
       MOV             Cy1         Cy2            Cy3
       (surge)       (Y-caps)    (Y-caps)       (Y-caps)
```

**Stage 1 (grid-facing):** Large CM choke (Lcm1) + X-capacitors (Cx1) + Y-capacitors (Cy1)
- Primary attenuation at 150--500 kHz
- Handles bulk energy of conducted noise
- Nanocrystalline core for high impedance at low frequency

**Stage 2 (PFC-facing):** Smaller CM choke (Lcm2) + X-capacitors (Cx2) + Y-capacitors (Cy2/Cy3)
- High-frequency attenuation (1--30 MHz)
- MnZn ferrite core for stable impedance at high frequency
- Cleans up residual noise and CM ringing

### 3.2 DM Filtering

The DM filter relies on:
1. **Leakage inductance of CM chokes** -- typically 0.5--2% of Lcm -> provides ~15--50 uH of DM inductance per stage
2. **X-capacitors** between phases
3. **PFC boost inductors** (external to the EMI filter) provide additional DM attenuation -- typically 100--300 uH per phase, giving >40 dB DM rejection at 150 kHz

> [!tip] The Vienna PFC boost inductors are part of the DM filter
> Each boost inductor (~150 uH per phase) combined with the DC bus capacitors forms a low-pass filter with a corner frequency well below 150 kHz. This provides >=40 dB of DM attenuation at the first in-band harmonic. With the 140 kHz switching frequency pushing the effective ripple to 280 kHz, the boost inductors provide even more attenuation at the critical frequencies (~46 dB at 280 kHz vs. ~40 dB at 150 kHz). The dedicated DM filter only needs to contribute an additional ~5--10 dB.

## 4. Component Selection

### 4.1 CM Choke 1 — Nanocrystalline (Grid-Side)

| Parameter | Value |
|-----------|-------|
| Inductance (CM) | 3.3 mH |
| Core material | Nanocrystalline (VITROPERM 500F, Vacuumschmelze) |
| Core size | W914 toroid (OD ~ 80 mm) or equivalent |
| Winding | 3-phase, 15--20 turns per winding |
| Rated current | 60 A |
| Leakage inductance (DM) | ~30--50 uH (1--1.5% of Lcm) |
| Impedance at 150 kHz | >2 kohm |
| Impedance at 1 MHz | >5 kohm |
| Saturation current | >80 A (peak, including inrush) |
| Temperature rating | 130 degC |

> [!note] Why nanocrystalline
> Nanocrystalline cores (ur ~ 30,000--80,000) provide 3--5x higher CM inductance per unit volume compared to MnZn ferrite. They maintain high impedance from 10 kHz to 1 MHz -- ideal for the first-stage CM choke where the 150--500 kHz band needs maximum attenuation. The Vacuumschmelze VITROPERM W914 or Magnetec M-403 are common choices for 30 kW PFC filters.

**Candidate parts:**
- Vacuumschmelze T60006-L2080-W914 (VITROPERM 500F, 80 mm OD)
- Magnetec M-403-A (nanocrystalline, 3-phase, 60 A rated)
- Schaffner RD3132-80 (complete 3-phase CM choke module)

### 4.2 CM Choke 2 — MnZn Ferrite (PFC-Side)

| Parameter | Value |
|-----------|-------|
| Inductance (CM) | 1.0 mH |
| Core material | MnZn ferrite (TDK PC95 or Ferroxcube 3E6) |
| Core size | 2x stacked R42 toroids (OD ~ 42 mm) |
| Winding | 3-phase, 8--10 turns per winding |
| Rated current | 60 A |
| Leakage inductance (DM) | ~10--20 uH |
| Impedance at 1 MHz | >3 kohm |
| Impedance at 10 MHz | >1 kohm |

MnZn ferrite excels at high frequency (1--30 MHz) where nanocrystalline cores lose effectiveness due to winding capacitance.

### 4.3 X-Capacitors (DM)

| Parameter | Stage 1 (Cx1) | Stage 2 (Cx2) |
|-----------|---------------|---------------|
| Capacitance | 2.2 uF per phase pair | 1.0 uF per phase pair |
| Voltage | 310 VAC (X2 rated) | 310 VAC (X2 rated) |
| Quantity | 3 (L1-L2, L2-L3, L3-L1) | 3 |
| Type | Metallized polypropylene film | Metallized polypropylene film |
| Self-discharge | <1 s to 34 V (per EN 60384-14) | <1 s |

**Candidate:** EPCOS/TDK B32924 series (2.2 uF, 310 VAC, X2, 27.5 mm pitch).

Total X-capacitance per phase pair: 3.2 uF. This provides DM filtering corner frequency with the CM choke leakage:

$$f_{DM} = \frac{1}{2\pi\sqrt{L_{leak} \times C_x}} = \frac{1}{2\pi\sqrt{40 \times 10^{-6} \times 3.2 \times 10^{-6}}} = 14 \text{ kHz}$$

At 280 kHz (20x the corner), DM attenuation is ~52 dB per stage. At 150 kHz (10.7x the corner), DM attenuation is ~41 dB per stage.

### 4.4 Y-Capacitors (CM)

| Parameter | Value |
|-----------|-------|
| Capacitance | 10 nF per line (L-to-PE) |
| Voltage | 250 VAC (Y2 rated) |
| Quantity | 6 total (2 per line, distributed at Cy1 and Cy2 positions) |
| Type | Ceramic disc, Y2 safety rated |
| Leakage current | <3.5 mA total (per IEC 61140, <10 mA for fixed equipment) |

**Leakage current check:**

$$I_{leak} = 2\pi f \times C_{total} \times V_{line} = 2\pi \times 50 \times (6 \times 10 \times 10^{-9}) \times 400 = 7.5 \text{ mA}$$

Leakage current of 7.5 mA meets the IEC 61140 / EN 55032 protective-earth current limit of 10 mA for Class I equipment with 25% margin.

### 4.5 Surge Protection (MOV)

| Parameter | Value |
|-----------|-------|
| Type | Metal-oxide varistor (MOV) |
| Placement | Input side (before CM choke 1) |
| Configuration | 3 x L-PE + 3 x L-L (delta + star) |
| L-PE varistor | 680 VAC (e.g., EPCOS B72220S0681K101) |
| L-L varistor | 680 VAC |
| Surge rating | 2 kV / 1.2/50 us (per EN 61000-4-5 Level 3) |
| Clamping voltage | <1.8 kV at 500 A |

## 5. Filter Attenuation Verification

### 5.1 CM Attenuation

Each CM stage provides attenuation based on the LC resonance:

**Stage 1:** Lcm1 = 3.3 mH, Cy1 = 30 nF (3 x 10 nF)

$$f_{CM1} = \frac{1}{2\pi\sqrt{3.3 \times 10^{-3} \times 30 \times 10^{-9}}} = 16 \text{ kHz}$$

At 150 kHz (~10x corner): attenuation = -40 dB (2nd order LC).
At 280 kHz (~18x corner): attenuation = -50 dB.

**Stage 2:** Lcm2 = 1.0 mH, Cy2 = 30 nF

$$f_{CM2} = \frac{1}{2\pi\sqrt{1.0 \times 10^{-3} \times 30 \times 10^{-9}}} = 29 \text{ kHz}$$

At 150 kHz (~5x corner): attenuation = -28 dB.
At 280 kHz (~10x corner): attenuation = -40 dB.

**Total CM attenuation at 150 kHz: ~68 dB** (both stages cascaded, with ~10 dB deduction for non-ideal coupling -> **~58 dB effective**).

**Total CM attenuation at 280 kHz: ~90 dB** (cascaded), derated to **~70 dB effective**.

Required: 35 dB at 150 kHz. **Margin: ~23 dB.** Required at 280 kHz: ~35 dB. **Margin: ~35 dB.**

### 5.2 DM Attenuation

**EMI filter DM path:** Lleakage (40 uH per stage) + X-caps (3.2 uF per stage) + PFC boost inductor (~150 uH).

DM attenuation from EMI filter alone:

At 150 kHz:
- Stage 1: -41 dB (fcorner = 14 kHz, x10.7)
- Stage 2: -34 dB (fcorner = 20 kHz, x7.5)

At 280 kHz:
- Stage 1: -52 dB (fcorner = 14 kHz, x20)
- Stage 2: -45 dB (fcorner = 20 kHz, x14)

Subtotal from EMI filter at 280 kHz: -97 dB (theoretical), derate to **~65 dB effective** for parasitic coupling.

PFC boost inductor adds another **~24 dB** at 280 kHz (~20 dB at 150 kHz).

**Total DM attenuation at 150 kHz: ~75 dB effective.**
**Total DM attenuation at 280 kHz: ~89 dB effective.**

Required at 150 kHz: 30 dB. **Margin: ~45 dB.**
Required at 280 kHz: 51 dB. **Margin: ~38 dB.**

### 5.3 Attenuation Summary

| Frequency | CM Noise (dBuV) | CM Atten. (dB) | CM at LISN | DM Noise (dBuV) | DM Atten. (dB) | DM at LISN | Limit QP (dBuV) | Margin (dB) |
|-----------|----------------|---------------|-----------|----------------|---------------|-----------|----------------|------------|
| 150 kHz | 95 | 58 | 37 | 90 | 75 | 15 | 66 | >29 |
| 280 kHz | 90 | 70 | 20 | 105 | 89 | 16 | 60 | >40 |
| 500 kHz | 80 | 72 | 8 | 85 | 92 | 0 | 56 | >48 |
| 1 MHz | 75 | 80 | 0 | 70 | 95 | 0 | 56 | >56 |
| 5 MHz | 65 | 60 | 5 | 50 | 95 | 0 | 56 | >51 |
| 10 MHz | 55 | 45 | 10 | 35 | 95 | 0 | 60 | >50 |

> [!success] All operating points meet EN 55032 Class B with >=6 dB margin. The 280 kHz effective ripple frequency point shows ~40 dB margin. The 150 kHz point -- previously the tightest constraint -- now has ~29 dB margin because the fundamental switching harmonic (140 kHz) falls just below the band edge and only sideband energy appears at 150 kHz. The higher switching frequency of the MSCSICPFC/REF5 design is a net positive for EMI compliance.

## 6. Physical Implementation

### 6.1 Filter Layout

```
AC input     [MOV]  [CM1]   [Cx1]  [Cy1]  [CM2]   [Cx2]  [Cy2]   To PFC
connector    stage   3.3mH   2.2uF  10nF   1.0mH   1.0uF  10nF    stage
   |          |       |       |      |       |       |      |
 +--+      +--+   +------+ +--+  +--+   +------+ +--+  +--+
 |  |      |  |   |      | |  |  |  |   |      | |  |  |  |
 +--+      +--+   +------+ +--+  +--+   +------+ +--+  +--+
  30mm      25mm    80mm     30mm  15mm    45mm     25mm  15mm
                     ^                      ^
              Nanocrystalline         MnZn ferrite
               toroid core           stacked toroids
```

> [!note] PCB Location
> The EMI filter components are located in **Zone A** of the [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry Board]] (AC-ENTRY-01). Zone A occupies ~45 mm of board length between the Power Entry zone (Zone P) and the Vienna PFC power stage (Zone B). A ≥20 mm gap plus double-row stitching via fence separates Zone A from Zone B. See [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/05-EMI-Aware Layout|AC-Entry EMI-Aware Layout]] for detailed placement rules.

### 6.2 Volume and Weight Estimate

| Component | Volume (cm3) | Weight (g) | Qty |
|-----------|-------------|-----------|-----|
| CM choke 1 (3.3 mH nanocrystalline) | 250 | 800 | 1 |
| CM choke 2 (1.0 mH MnZn) | 80 | 250 | 1 |
| X-capacitors (all) | 120 | 200 | 6 |
| Y-capacitors (all) | 15 | 30 | 6 |
| MOV array | 40 | 100 | 6 |
| PCB + mounting | 100 | 200 | 1 |
| Wiring / bus bars | 50 | 150 | -- |
| **Total EMI filter** | **~655** | **~1730** | |

**Volume: ~0.66 L** (~5% of 12.8 L enclosure volume)
**Weight: ~1.7 kg** (~10% of 17 kg target)

> [!tip] The 3-level Vienna topology at 140 kHz pays off here -- the effective ripple at 280 kHz is above the critical 150 kHz band start, and the higher frequency means smaller DM filter magnetics would suffice if needed. A 2-level PFC at the same power would require ~40% larger DM filter components, adding ~0.3 L and ~0.7 kg.

### 6.3 Thermal Considerations

From [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]]:
- EMI filter estimated loss: 15 W (CM choke core loss + capacitor ESR)
- Filter is located near the AC input, upstream of the PFC heatsink
- Receives fresh ambient air from fans -> component temperatures stay below 80 degC
- Nanocrystalline cores are rated to 130 degC -- ample margin

## 7. Inrush Current Limiting

The EMI filter X-capacitors (total ~9.6 uF across 3 phase pairs) and DC bus capacitors create a large inrush current at power-on.

### 7.1 Pre-Charge Circuit

| Parameter | Value |
|-----------|-------|
| Method | NTC + bypass relay |
| NTC resistance (cold) | 10 ohm per phase |
| NTC steady-state resistance | <0.1 ohm (self-heated) |
| Bypass relay | 60 A rated, engages after soft-start complete |
| Soft-start time | ~3 s (NTC phase) + ~3 s (PFC ramp) = <=6 s total |

Alternative: active pre-charge using the PFC MOSFETs in linear mode during startup. This eliminates the NTC but requires firmware support -- available in the Microchip MSCSICPFC/REF5 reference firmware for the dsPIC33CH controller.

> [!note] NTC and bypass relay are in Zone P of the [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry Board]], upstream of the EMI filter zone (Zone A). See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/08-Power-On Sequence and Inrush Management]] for the complete startup sequence.

> [!info] For detailed inrush current calculations, NTC sizing, bypass relay selection, output contactor specification, and complete startup/shutdown timing, see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/08-Power-On Sequence and Inrush Management]].

## 8. Design for Immunity

### 8.1 Surge (EN 61000-4-5)

- 2 kV L-E, 1 kV L-L handled by the MOV array (Section 4.5)
- CM choke 1 provides additional surge impedance
- DC bus capacitors absorb residual energy

### 8.2 EFT/Burst (EN 61000-4-4)

- 2 kV on power lines
- The CM chokes and X-capacitors attenuate EFT pulses (5 ns rise, 50 ns duration)
- Y-capacitors divert CM EFT energy to PE

### 8.3 Conducted RF Immunity (EN 61000-4-6)

- 10 Vrms, 150 kHz -- 80 MHz
- The two-stage EMI filter provides >40 dB rejection across this band
- Additional decoupling at the MCU and CAN interface

### 8.4 ESD (EN 61000-4-2)

- Not an EMI filter issue -- handled by enclosure design (metal chassis, grounded connectors)
- TVS diodes on signal interfaces (CAN, UART)

## 9. Bill of Materials — EMI Filter

| Component | Part / Specification | Qty | Notes |
|-----------|---------------------|-----|-------|
| CM Choke 1 | VITROPERM W914, 3.3 mH, 60 A, 3-phase | 1 | Nanocrystalline toroid |
| CM Choke 2 | MnZn ferrite R42 stacked, 1.0 mH, 60 A | 1 | TDK PC95 or 3E6 |
| X-capacitor (Cx1) | 2.2 uF, 310 VAC, X2 (EPCOS B32924) | 3 | L-L, delta config |
| X-capacitor (Cx2) | 1.0 uF, 310 VAC, X2 | 3 | L-L, delta config |
| Y-capacitor (Cy) | 10 nF, 250 VAC, Y2 ceramic disc | 6 | L-PE, distributed |
| MOV (L-PE) | 680 VAC, 20 kA surge (EPCOS B72220S0681K101) | 3 | Star to PE |
| MOV (L-L) | 680 VAC, 20 kA surge | 3 | Delta between phases |
| NTC thermistor | 10 ohm cold, 60 A bypass relay | 3 | Inrush limiting |
| Bypass relay | 60 A, 600 VAC, normally open | 1 | Engages after soft-start |
| Discharge resistors | 1 Mohm across each X-cap | 6 | IEC 60384-14 compliance |

## 10. Design Risks and Open Items

| Risk / Item | Severity | Status | Mitigation |
|-------------|----------|--------|------------|
| CM choke saturation during surge | Medium | Open | Verify surge current vs. nanocrystalline core saturation; add gap if needed |
| Y-cap leakage current margin (7.5 mA vs. 10 mA limit) | Low | Acceptable | 25% margin; use split-Y to midpoint if needed |
| PCB layout coupling between filter stages | Medium | Open | Maintain >=20 mm separation between stage 1 and stage 2; shield partition |
| CM choke resonance with Y-caps | Low | Open | Verify no resonance peak in 150 kHz -- 30 MHz band; add damping resistor if needed |
| NTC cold start at -30 degC ambient | Low | Open | NTC resistance higher when cold -- verify inrush stays within breaker trip curve |
| Filter insertion loss vs. frequency -- prototype measurement | Medium | Planned | Measure with network analyzer before compliance testing |
| DC-DC single-phase output ripple (no interleaving cancellation) | Medium | Open | May need larger output filter LC; single-phase produces full 140 kHz ripple vs former 3-phase cancellation. Assess during prototype testing |

## 11. Next Steps

- [ ] Procure CM choke samples (nanocrystalline + MnZn) and measure impedance vs. frequency
- [ ] Network analyzer measurement of filter insertion loss (CM and DM)
- [ ] Pre-compliance conducted emissions scan on prototype
- [ ] Verify surge withstand with MOV array (EN 61000-4-5 Level 3)
- [ ] EFT and conducted RF immunity testing per IEC 61851-21-2
- [ ] Finalize NTC + relay sizing for -30 degC cold start
- [ ] Verify DC bus + output capacitor RMS currents with triplen-cancelled 3-leg DAB load profile
- [ ] Extend conducted emission sweep to 900 V output operating point (800 V-class EV charging)

## 12. References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] -- Vienna PFC switching frequency, DC-DC topology, semiconductor BOM
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/PFC/10-Microchip Vienna PFC Reference Design]] -- MSCSICPFC/REF5 30 kW SiC Vienna PFC (140 kHz fsw, measured noise data)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] -- EMI filter loss allocation (15 W)
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry Board]] -- PCB layout for the merged AC-Entry board; EMI filter in Zone A, NTC/relay in Zone P
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/05-EMI-Aware Layout|AC-Entry EMI-Aware Layout]] -- EMI zone separation, stitching via fences, switching node containment
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/07-EMC-EMI Limits and Filter Design]] -- Detailed limits tables and design references
- EN 55032:2015+A11:2020 -- Conducted emission limits for multimedia equipment
- IEC 61851-21-2 -- EMC requirements for EV charging equipment
- EN 61000-3-12 -- Harmonic current limits for >16 A equipment
- Vacuumschmelze VITROPERM 500F -- Nanocrystalline core datasheet and selection guide
- EPCOS/TDK B32924 -- X2 capacitor datasheet
- Microchip MSCSICPFC/REF5 -- 30 kW SiC Vienna PFC reference design (EMI filter section)
- Wolfspeed PRD-08907 -- Mitigating EMI with SiC in grid-connected converters

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 1.0 | 2026-02-23 | Manas Pradhan | Updated for 140 kHz PFC switching (MSCSICPFC/REF5), DAB DC-DC noise analysis, Microchip SiC module parasitics, recalculated attenuation requirements |
| 1.1 | 2026-03-12 | Manas Pradhan | DC-DC stage updated: 100 kHz→140 kHz switching, single-phase (no interleaving ripple cancellation), passive diode secondary eliminates secondary CM switching noise, added output ripple note |
| **2.0** | **2026-04-22** | **Manas Pradhan** | **Rev 1.0 architecture update.** DC-DC stage re-migrated to **3-leg interleaved DAB per DS70005603A × 3** (100 kHz nominal, 120° phase-shift). Triplen cancellation on DC bus and output reduces capacitor RMS current ~60% and eliminates the 100 kHz CM back-injection path that existed with the Rev 0.8 Polymorphic load. Active-secondary FETs (vs Rev 0.8 Schottky diodes) re-introduce secondary switching noise but are confined to each leg's secondary loop by per-leg Y-caps. DM/CM choke sizing unchanged — 6 dB margin retained. Output operating range extended to 900 V; conducted emission verification test point added at 800 V/30 kW. |
