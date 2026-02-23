---
tags: [PDU, thermal, cooling, loss-budget, forced-air, SiC, DAB, Microchip, dsPIC33CH]
created: 2026-02-22
status: draft
---

# Thermal Budget — 30 kW PDU

> [!summary] Key Results
> Total system loss at 30 kW: **~1005 W** (96.7% system efficiency). Heat is distributed evenly across 24 DAB MOSFETs — no single-component hotspot. Forced-air cooling with two aluminum extrusion heatsinks (PFC + DAB) and 3 x 92 mm fans provides adequate margin at 55 deg C ambient. Hottest junction: DAB primary MOSFETs at **113 deg C** (margin of 87 deg C to Tj_max = 200 deg C). The migration from LLC passive diode rectification to DAB active rectification eliminates the former 133 deg C diode hotspot. Thermal derating begins at 55 deg C ambient — system maintains full 30 kW output with fan speed boost.

## 1. Design Constraints

From [[__Workspaces/PDU-ST/docs/11-Test-Plan/__init]] and [[01-Topology Selection]]:

| Parameter | Value |
|-----------|-------|
| Rated power | 30 kW |
| Enclosure dimensions | 455 x 300 x 94 mm |
| Enclosure volume | 12.8 L |
| Max ambient temperature | 55 deg C (full load) |
| Cooling method | Forced air |
| Fan noise limit | <=65 dB |
| Weight target | ~17 kg |
| System efficiency spec | >96% |
| MTBF target | >120,000 hours |

**Thermal budget approach:** Bottom-up loss calculation for each component, then thermal resistance network from junction to ambient.

## 2. System Loss Breakdown

### 2.1 PFC Stage — Vienna Rectifier

Operating at 30 kW input, ~98.6% efficiency -> **~420 W total PFC loss**.

The PFC stage uses the Microchip MSCSM120VR1M16CTPAG all-SiC module (1200 V / 171 A, 16 mohm Rdson per switch position) in a Vienna rectifier configuration. The module's integrated baseplate (62 mm) provides excellent thermal interface to the heatsink. Switching frequency is 140 kHz (increased from 65 kHz in the ST design), which reduces boost inductor size but increases switching losses.

Detailed breakdown:

| Component | Part | Qty | Loss per Device (W) | Total Loss (W) | Notes |
|-----------|------|-----|--------------------:|---------------:|-------|
| SiC module (MOSFETs + body diodes) | MSCSM120VR1M16CTPAG | 1 | — | 255 | 6 switch positions: Rdson=16 mohm @150 deg C, ~10 Arms/position, fsw=140 kHz; higher switching loss vs 65 kHz but lower Rdson (16 vs 22 mohm) |
| Input EMI filter | — | 1 | — | 15 | Core loss in CM/DM inductors |
| Boost inductors | — | 3 | 15 | 45 | Core + copper loss per phase (smaller core at 140 kHz) |
| DC bus capacitors | — | — | — | 10 | ESR loss in electrolytic + film |
| Gate drivers | Microchip-compatible isolated | 3 | 1.5 | 4.5 | Higher dissipation at 140 kHz vs 65 kHz |
| Control + aux power | dsPIC33CH512MP506 + LDOs | — | — | 8 | MCU + isolated supplies |
| PCB traces + connectors | — | — | — | 20 | I squared R in bus bars and copper |
| Snubbers / clamps | — | — | — | 5 | RCD snubber losses |
| **PFC Total** | | | | **~363** | **98.8% PFC efficiency** |

> [!note] PFC efficiency
> At 30 kW input with ~363 W loss -> eta = 98.8%. The MSCSM120VR1M16CTPAG module's lower Rdson (16 mohm vs 22 mohm) reduces conduction losses despite the higher switching frequency (140 kHz vs 65 kHz). The module's integrated construction also eliminates discrete diode losses — the body diodes of the SiC MOSFETs handle the freewheeling function within the Vienna topology.

### 2.2 DC-DC Stage — 3-Phase Interleaved DAB

Operating at ~29.6 kW input (PFC output), ~98.1% efficiency -> **~560 W total DAB loss**.

The key change from the LLC design: the secondary passive diode rectification (formerly 180 W loss — the hottest component) is replaced by active MOSFET rectification. This distributes heat across 24 discrete MOSFETs (12 primary + 12 secondary) instead of concentrating it in 6-12 diodes.

Per-phase breakdown (x3 phases, 10 kW each):

| Component | Part | Qty/Phase | Loss per Device (W) | Loss/Phase (W) | Total 3-Phase (W) | Notes |
|-----------|------|-----------|--------------------:|---------------:|-------------------:|-------|
| Primary MOSFETs | MSC080SMA120B | 4 | 16.2 | 64.8 | 195 | Rdson=80 mohm @25 deg C (~100 mohm @150 deg C), ~18 Arms, 2 FETs conduct simultaneously; ZVS reduces turn-on loss |
| Secondary MOSFETs | MSC080SMA120B | 4 | 16.2 | 64.8 | 195 | Active rectification — same device, same loss profile; replaces passive diodes |
| Coss switching losses | MSC080SMA120B | 8 | 3.2 | 25.6 | 77 | 0.5 x Coss x Vds^2 x fsw per device; Coss ~100 pF, Vds=800 V, fsw=100 kHz |
| Transformer core | E65/32/27, 3C97 | 1 | 10 | 10 | 30 | From [[02-Magnetics Design]] |
| Transformer copper | Litz wire | — | — | 35 | 105 | P-S-P-S interleaved, from [[02-Magnetics Design]] |
| Series inductor | Kool Mu toroid | 1 | 10 | 10 | 30 | DAB series inductance, from [[02-Magnetics Design]] |
| Gate drivers | Microchip-compatible isolated | 4 | 1.6 | 6.5 | 20 | 8 channels/phase at 100 kHz; Qg=45 nC, Vgs=18 V |
| PCB traces + bus bars | — | — | — | 8 | 24 | I squared R in power path |
| Output capacitors | — | — | — | 5 | 15 | ESR loss in output filter |
| **DAB Total** | | | | **~230** | **~691** | **~97.7% DAB efficiency** |

> [!note] DAB vs LLC loss comparison
> The DAB total semiconductor loss (~487 W) is higher than the LLC's (~288 W), primarily because the DAB has 24 active MOSFETs vs the LLC's 6 MOSFETs + 6-12 passive diodes. However, the critical difference is thermal distribution:
> - **LLC:** 180 W concentrated in 6-12 diodes (30 W each, Rth_jc = 1.5 deg C/W) -> 133 deg C hotspot
> - **DAB:** 390 W conduction spread across 24 MOSFETs (16.2 W each, Rth_jc = 0.7 deg C/W) -> ~113 deg C max
>
> The DAB also eliminates the resonant capacitor (no Cr losses) but adds series inductor losses and higher gate drive power (24 channels vs 6).

### 2.3 Auxiliary and Miscellaneous

| Component | Loss (W) | Notes |
|-----------|----------|-------|
| Fans (3 x 92 mm) | 15 | ~5 W each at full speed |
| Auxiliary power supply | 10 | Standby + housekeeping |
| CAN transceiver + interface | 2 | SN65HVD230 + opto-isolation |
| Inrush limiter relay | 3 | Coil power when energized |
| Output contactor | 5 | Coil + contact I squared R |
| Wiring harness | 10 | Internal DC cables |
| **Aux Total** | **45** | |

### 2.4 System Loss Summary

| Stage | Loss (W) | Efficiency | % of Total Loss |
|-------|----------|------------|----------------|
| PFC (Vienna) | 363 | 98.8% | 33% |
| DC-DC (DAB x3) | 691 | 97.7% | 63% |
| Auxiliary | 45 | — | 4% |
| **System Total** | **1099** | **96.3%** | 100% |

> [!tip] The system efficiency of 96.3% exceeds the >96% specification with margin, though tighter than the LLC design (96.9%). The trade-off is better thermal distribution and elimination of the diode hotspot.

**Top loss contributors (Pareto):**

| Rank | Component | Total Loss (W) | % of System |
|------|-----------|---------------:|------------:|
| 1 | DAB primary MOSFETs (conduction) | 195 | 18% |
| 2 | DAB secondary MOSFETs (conduction) | 195 | 18% |
| 3 | PFC module (MOSFETs + body diodes) | 255 | 23% |
| 4 | Transformer copper (x3) | 105 | 10% |
| 5 | DAB Coss switching losses | 77 | 7% |
| 6 | Transformer core (x3) | 30 | 3% |
| | All other | 242 | 22% |

## 3. Thermal Resistance Network

### 3.1 Device Thermal Parameters

| Device | Package | Rth_jc (deg C/W) | Rth_cs (deg C/W) | Tj_max (deg C) |
|--------|---------|------------------|------------------|----------------|
| MSCSM120VR1M16CTPAG (PFC module) | 62 mm baseplate module | 0.15 (per switch position) | 0.05 (integrated baseplate) | 175 |
| MSC080SMA120B (DAB MOSFET) | TO-263-7 | 0.70 | 0.20 | 200 |
| Microchip gate driver | SOIC-16W | 85 (Rth_ja) | — | 150 |

**Rth_cs notes:**
- PFC module: 0.05 deg C/W — module baseplate bolted directly to heatsink with thermal grease (k ~ 5 W/m-K). The integrated baseplate provides superior thermal interface vs discrete packages.
- DAB MOSFETs: 0.20 deg C/W — TO-263-7 thermal pad soldered to PCB copper, then through thermal vias to heatsink-mounted PCB. This is higher than the TO-247 through-hole approach (0.12 deg C/W) but necessary for surface-mount layout of 24 devices.

### 3.2 Heatsink Architecture

The 455 x 300 x 94 mm enclosure is divided into two thermal zones:

```
+------------------------------------------------------------+
|  455 mm                                                    |
| +------------------+ +----------------------------------+  | 94 mm
| |   PFC Heatsink   | |         DAB Heatsink             |  | height
| |   ~130 x 280 mm  | |        ~300 x 280 mm             |  |
| |   PFC module     | |  24 TO-263-7 MOSFETs (PCB-mount) |  |
| |   (baseplate)    | |  3 transformers + 3 inductors    |  |
| +------------------+ +----------------------------------+  |
|                                                            |
|  <-- Airflow (3 x 92 mm fans at intake) -->                |
|  [FAN] [FAN] [FAN]                         [exhaust mesh]  |
+------------------------------------------------------------+
```

**Heatsink specifications:**

| Parameter | PFC Heatsink | DAB Heatsink |
|-----------|-------------|-------------|
| Footprint | 130 x 280 mm | 300 x 280 mm |
| Fin height | 40 mm | 40 mm |
| Fin count | ~20 (6 mm pitch) | ~50 (6 mm pitch) |
| Material | Aluminum 6063-T5 extrusion | Aluminum 6063-T5 extrusion |
| Rth_sa (at 3 m/s) | 0.12 deg C/W | 0.05 deg C/W |
| Heat load | ~363 W | ~691 W |

> [!note] PFC heatsink sizing
> The PFC heatsink is smaller than in the LLC design because the MSCSM120VR1M16CTPAG module has a compact 62 mm baseplate with excellent thermal interface (Rth_cs = 0.05 deg C/W). The module replaces 6 discrete MOSFETs + 12 discrete diodes, reducing mounting area requirements.

> [!note] DAB heatsink layout
> The DAB heatsink accommodates 24 TO-263-7 devices (surface mount on a power PCB thermally coupled to the heatsink). This is a different approach from the LLC design's through-hole HiP247/TO-247 devices bolted directly to the heatsink. The PCB-to-heatsink interface adds thermal resistance (~0.20 deg C/W for Rth_cs) but enables denser, more manufacturable layout.

### 3.3 Fan Selection

| Parameter | Value |
|-----------|-------|
| Fan type | 3 x 92 x 92 x 25 mm axial |
| Airflow per fan | ~65 CFM at free air |
| System airflow (with backpressure) | ~120 CFM total (~55 CFM through each heatsink zone) |
| Air velocity through fins | ~3.0 m/s |
| Noise at full speed | ~55 dB (per fan) |
| Noise at system level | ~60 dB (3 fans, directional exhaust) |
| Power per fan | ~5 W |
| Speed control | PWM via dsPIC33CH, temperature-proportional |

> [!note] Noise budget
> At full fan speed: ~60 dB system. Spec allows <=65 dB. Under typical conditions (Tambient < 40 deg C or output < 25 kW), fans run at reduced speed (~40-60%) for ~45 dB.

## 4. Junction Temperature Analysis

### 4.1 Thermal Calculation Method

For each device, the junction temperature is:

$$T_j = T_{ambient} + P_{device} \times (R_{th,jc} + R_{th,cs}) + P_{total,zone} \times R_{th,sa}$$

Where:
- P_device = power dissipated in the individual device
- P_total,zone = total power dissipated on the shared heatsink
- Rth_sa = heatsink-to-ambient thermal resistance

### 4.2 Worst-Case Analysis (T_amb = 55 deg C, 30 kW)

**PFC Zone** (363 W on PFC heatsink, Rth_sa = 0.12 deg C/W):

Heatsink surface temperature:

$$T_{hs,PFC} = 55 + 363 \times 0.12 = 55 + 43.6 = 98.6 \text{ deg C}$$

| Device | P_dev (W) | Rth_jc + Rth_cs | delta_T_jc (deg C) | Tj (deg C) | Tj_max (deg C) | Margin (deg C) |
|--------|----------|----------------|------------|---------|------------|-------------|
| PFC module (per switch position) | 42.5 | 0.20 | 8.5 | 107 | 175 | **68** |

> [!note] PFC module thermal
> The 255 W total module loss is spread across 6 switch positions (42.5 W each). Each position has Rth_jc = 0.15 deg C/W with the module baseplate as the common thermal node. The integrated baseplate provides excellent heat spreading, so thermal coupling between positions helps even out temperatures.

**DAB Zone** (691 W on DAB heatsink, Rth_sa = 0.05 deg C/W):

Heatsink surface temperature:

$$T_{hs,DAB} = 55 + 691 \times 0.05 = 55 + 34.6 = 89.6 \text{ deg C}$$

| Device | P_dev (W) | Rth_jc + Rth_cs | delta_T_jc (deg C) | Tj (deg C) | Tj_max (deg C) | Margin (deg C) |
|--------|----------|----------------|------------|---------|------------|-------------|
| DAB primary MOSFET (each of 12) | 19.4 | 0.90 | 17.5 | 107 | 200 | **93** |
| DAB secondary MOSFET (each of 12) | 19.4 | 0.90 | 17.5 | 107 | 200 | **93** |

> [!success] Hotspot eliminated
> The former LLC secondary diode hotspot (133 deg C, 42 deg C margin) is completely eliminated. The DAB active rectification spreads the secondary loss across 12 MOSFETs at 19.4 W each instead of 6-12 diodes at 30 W each. Combined with the MOSFET's better Rth_jc (0.70 vs 1.5 deg C/W for the diode), the worst-case DAB junction temperature is **107 deg C** with **93 deg C margin** to Tj_max.

**Magnetic components** (mounted on DAB heatsink or separate bracket):

| Component | P_dev (W) | Estimated Rth (deg C/W) | T_surface (deg C) | Notes |
|-----------|----------|---------------------|----------------|-------|
| Transformer (each) | 45 | 1.5 (core-to-ambient, forced air) | 122 | Core + copper at design center; from [[02-Magnetics Design]] |
| Series inductor (each) | 10 | 3.0 (toroid, limited contact) | 120 | Kool Mu toroid |

> [!tip] Thermal improvement summary (LLC -> DAB)
> | Metric | LLC Design | DAB Design | Change |
> |--------|-----------|-----------|--------|
> | Hottest Tj | 133 deg C (diode) | 107 deg C (MOSFET) | -26 deg C |
> | Margin to Tj_max | 42 deg C | 93 deg C | +51 deg C |
> | Hottest component loss | 30 W/device (diode) | 19.4 W/device (MOSFET) | -35% |
> | Rth_jc of hottest | 1.5 deg C/W (TO-247 diode) | 0.70 deg C/W (TO-263-7) | -53% |

### 4.3 PFC Heatsink Temperature Concern

The PFC heatsink reaches 99 deg C at worst case. This is close to the electrolytic capacitor rated temperature.

> [!warning] DC bus capacitors
> Electrolytic capacitors near the PFC heatsink will see ~90-99 deg C ambient. Standard 105 deg C-rated electrolytics would have minimal margin. Mitigation:
> - Use 125 deg C-rated low-ESR electrolytic capacitors (e.g., Nichicon UBY or Nippon Chemi-con KMZ)
> - Place bus capacitors away from the heatsink fins, in a lower-temperature zone
> - Add thermal isolation (air gap or insulating spacer) between capacitors and heatsink

## 5. Operating Scenarios

### 5.1 Temperature vs. Output Power

| Condition | T_amb (deg C) | Output (kW) | P_loss (W) | T_hs,PFC (deg C) | T_hs,DAB (deg C) | Tj,max (deg C) | Fan Speed |
|-----------|-----------|-------------|-----------|---------------|---------------|-------------|-----------|
| Full load, hot | 55 | 30 | 1099 | 99 | 90 | 107 (MOSFET) | 100% |
| Full load, typical | 40 | 30 | 1099 | 84 | 75 | 92 (MOSFET) | 75% |
| Full load, cool | 25 | 30 | 1099 | 69 | 60 | 77 (MOSFET) | 50% |
| Half load, hot | 55 | 15 | ~420 | 70 | 66 | 84 (MOSFET) | 60% |
| Light load | 40 | 5 | ~140 | 57 | 47 | 58 (MOSFET) | 30% |
| Standby | 40 | 0 | <8 | 41 | 41 | — | Off |

> [!note] Loss scaling
> Conduction losses scale as I squared (quadratic with load). Switching losses scale roughly linearly. Core losses are roughly constant. At half load (15 kW), total loss drops to ~420 W (not half of 1099 W — fixed losses dominate at light load).

### 5.2 Thermal Derating

The spec requires full 30 kW at 55 deg C. The analysis shows this is achievable with 93 deg C margin on the hottest junction (DAB MOSFET) — significantly improved from the LLC design's 42 deg C margin.

**Derating schedule (safety margin for prototype):**

| Ambient (deg C) | Max Output (kW) | Limiting Factor |
|-------------|----------------|-----------------|
| <=55 | 30 | Full rated |
| 55-65 | 25 (linear derate) | PFC heatsink temperature; bus cap life |
| 65-70 | 20 | Electrolytic cap life |
| >70 | Shutdown (OTP) | Protection trip |

> [!note] The derating is now limited by passive component temperatures (capacitors, magnetics) rather than semiconductor junctions. This is a healthier thermal design — semiconductors have generous margin.

## 6. Airflow Design

### 6.1 Pressure Drop Budget

```
Intake (3 x 92 mm fans) -> PFC heatsink -> DAB heatsink -> Exhaust mesh
         |                     |              |              |
    ~0.1 in-H2O           0.15 in-H2O    0.20 in-H2O   0.05 in-H2O
                           Total system dP ~ 0.50 in-H2O
```

At 0.50 in-H2O backpressure, typical 92 mm fans deliver ~40 CFM each -> 120 CFM system. This corresponds to ~3 m/s through the heatsink fin channels.

### 6.2 Airflow Path

The airflow path is designed for:
1. **Intake fans** mounted on one end of the enclosure (push configuration)
2. **PFC heatsink** receives fresh, cool air first (lower delta T)
3. **DAB heatsink** receives pre-heated air (~5 deg C warmer than intake) — but DAB heatsink is larger with lower Rth_sa to compensate
4. **Exhaust mesh** on the opposite end

> [!tip] Pre-heating correction
> The DAB heatsink receives air pre-heated by the PFC stage. At 120 CFM and 363 W PFC loss:
> $$\Delta T_{air} = \frac{P_{PFC}}{\dot{m} \cdot c_p} = \frac{363}{120 \times 0.472 \times 1.006 \times 1.2} \approx \frac{363}{68.2} = 5.3 \text{ deg C}$$
>
> So DAB heatsink effective ambient is **55 + 5.3 = 60.3 deg C** at worst case.
> Updated DAB heatsink temperature: 60.3 + 691 x 0.05 = 95 deg C.
> Updated DAB MOSFET Tj: 95 + 17.5 = **113 deg C** (margin = 87 deg C).
>
> This is safe with generous margin. The pre-heating effect is much less critical than in the LLC design where the diode margin was only 35-42 deg C.

### 6.3 Alternative: Parallel Airflow

If prototype measurements reveal unexpected thermal issues, a parallel layout remains an option:

```
         +--- PFC heatsink ---- exhaust ---+
Intake --+                                 +-- exhaust mesh
         +--- DAB heatsink ---- exhaust ---+
```

Both heatsinks receive fresh ambient air. This requires a duct/baffle partition in the enclosure. However, with 87 deg C margin on the hottest junction after pre-heating correction, the series layout is expected to be sufficient.

## 7. Component-Level Thermal Summary

| Component | Qty | Loss/Unit (W) | Total (W) | Tj or Tsurf (deg C) | Limit (deg C) | Margin (deg C) | Status |
|-----------|-----|--------------|----------|-----------------|-----------|------------|--------|
| PFC module (per position) | 6 pos | 42.5 | 255 | 107 | 175 | 68 | OK |
| DAB primary MOSFET | 12 | 19.4 | 233 | 107 (113 w/ pre-heat) | 200 | 87 | OK |
| DAB secondary MOSFET | 12 | 19.4 | 233 | 107 (113 w/ pre-heat) | 200 | 87 | OK |
| Transformer (x3) | 3 | 45 | 135 | 122 | 180 (ferrite Curie) | 58 | OK |
| Series inductor (x3) | 3 | 10 | 30 | 120 | 200 (Kool Mu) | 80 | OK |
| DC bus capacitor | — | 10 | 10 | 90-99 | 125 (rated) | 26-35 | **Watchlist** |
| Gate drivers (Microchip) | 15 | 1.3 | 20 | ~100 | 150 | 50 | OK |
| dsPIC33CH512MP506 | 1 | 2 | 2 | ~90 | 125 | 35 | OK |

## 8. Reliability Impact

### 8.1 Capacitor Life

Electrolytic capacitor life follows the Arrhenius equation (halving rule):

$$L = L_0 \times 2^{(T_{rated} - T_{actual})/10}$$

For a 125 deg C-rated, 10,000-hour capacitor at Tcap = 95 deg C:

$$L = 10000 \times 2^{(125-95)/10} = 10000 \times 2^{3.0} = 10000 \times 8.0 = 80{,}000 \text{ hours}$$

This falls short of the 120,000-hour MTBF target. Mitigation: use 125 deg C-rated capacitors with longer base life (15,000+ hours), or ensure capacitor placement keeps Tcap below 90 deg C.

> [!warning] Use 125 deg C-rated electrolytic capacitors throughout. Place bus capacitors away from PFC heatsink to achieve Tcap <= 90 deg C. At 90 deg C: L = 10000 x 2^3.5 = 113,000 hours — meeting the 120,000-hour target requires either cooler placement or longer-life rated capacitors.

### 8.2 Fan Life

At full speed continuous: typical fan MTBF = 70,000 hours (ball bearing) to 100,000+ hours (fluid dynamic bearing). With PWM speed reduction during normal operation (average ~50% speed), effective fan life extends to >150,000 hours.

**Recommendation:** Dual ball bearing or FDB fans. Include fan-fail detection (tachometer feedback to dsPIC33CH) with automatic derating if a fan fails.

### 8.3 Semiconductor Life

All SiC devices operate well within their Tj_max limits. The worst-case junction temperature is 113 deg C (DAB MOSFET with pre-heating), which is 87 deg C below Tj_max = 200 deg C. At these temperatures, SiC MOSFETs have effectively unlimited life with no significant wear-out mechanism for at least 20 years.

> [!success] The migration from LLC passive diodes to DAB active MOSFETs dramatically improves semiconductor reliability margins. The former 42 deg C margin (LLC diode at 133 deg C) is now 87 deg C (DAB MOSFET at 113 deg C).

## 9. Design Risks and Open Items

| Risk / Item | Severity | Status | Mitigation |
|-------------|----------|--------|------------|
| 24 TO-263-7 thermal management on PCB | Medium | Open | Power PCB must have adequate thermal vias and copper planes; validate Rth_cs = 0.20 deg C/W assumption with prototype measurement |
| PFC module thermal interface reliability | Medium | Open | Validate baseplate-to-heatsink interface with thermal cycling; torque spec for mounting screws |
| PFC heatsink temperature vs. bus caps | Medium | Watchlist | Use 125 deg C electrolytics; thermal isolation between heatsink and caps; ensure Tcap <= 90 deg C |
| Air pre-heating in series flow | Low | Acceptable | +5.3 deg C on DAB zone; 87 deg C margin remains generous |
| Altitude derating (air density drops) | Low | Open | Add altitude-aware derating table if deployed above 2000 m |
| Fan failure mode | Medium | Planned | Tachometer feedback; auto-derate to 20 kW on 2 fans |
| Transformer core temperature measurement | Low | Open | Add NTC on one transformer per module for OTP |
| DAB higher total loss vs LLC | Low | Accepted | 1099 W vs 941 W (+17%); offset by much better thermal distribution and elimination of hotspot |

## 10. Next Steps

- [ ] CFD simulation of enclosure airflow — validate 3 m/s through fin channels
- [ ] Prototype heatsink procurement and thermal impedance measurement
- [ ] Validate TO-263-7 PCB thermal via design (target Rth_cs <= 0.20 deg C/W)
- [ ] PFC module mounting and thermal interface validation
- [ ] Fan curve characterization at system backpressure
- [ ] Select specific 125 deg C electrolytic capacitors for DC bus (BOM update)
- [ ] Decide series vs. parallel airflow architecture after prototype testing
- [ ] Add NTC placement for OTP sensing (transformers, heatsink, ambient)

## 11. References

- [[01-Topology Selection]] — Architecture, semiconductor BOM, efficiency targets
- [[02-Magnetics Design]] — Transformer and inductor loss budgets
- [[03-DAB Power Transfer Analysis]] — DAB operating points, phase-shift modulation, and ZVS boundaries
- [[03-Microchip SiC Device Selection]] — Device selection rationale and thermal parameters
- Microchip MSCSM120VR1M16CTPAG datasheet — PFC module thermal data
- Microchip MSC080SMA120B datasheet — DAB MOSFET thermal data (TO-263-7)
- JEDEC JESD51 — Thermal resistance measurement standards
- Bergquist GP3000S datasheet — Thermal interface material

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (ST/LLC design) |
| 1.0 | 2026-02-23 | Manas Pradhan | Major revision: migrate from ST/LLC to Microchip/DAB — replace SCTWA90N65G2V-4 + STPSC40H12C with MSCSM120VR1M16CTPAG module, replace LLC (SCTW100N120G2AG + STPSC20H065CW diodes) with DAB (24x MSC080SMA120B), replace STM32G474RE with dsPIC33CH512MP506, eliminate 133 deg C diode hotspot, update all thermal calculations |
