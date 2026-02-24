---
tags: [PDU, thermal, cooling, loss-budget, forced-air, SiC, DAB, Microchip, dsPIC33CH]
created: 2026-02-22
status: draft
---

# Thermal Budget — 30 kW PDU

> [!summary] Key Results
> Total system loss at 30 kW: **~1114 W** (96.3% system efficiency). Heat is distributed evenly across 24 DAB MOSFETs — no single-component hotspot. Forced-air cooling with a **single aluminum extrusion heatsink** (~400 x 280 mm) carrying the combined 1054 W semiconductor heat load, and 2-3 front exhaust fans provides adequate margin at 55 deg C ambient. Single heatsink base temperature: **Ths = 91.9 deg C**. The PFC module benefits from the larger shared heatsink (Tj = 100.4 deg C, improved from former 107 deg C on smaller dedicated heatsink). DAB MOSFETs see a small +2.3 deg C penalty from the shared base temperature (Tj = 109.4 deg C vs former 107 deg C), but retain excellent margin (90.6 deg C to Tj_max = 200 deg C). Hottest junction: **DAB MOSFET at ~109 deg C** or PFC module switch position at ~100 deg C. Thermal derating begins at 55 deg C ambient — system maintains full 30 kW output with fan speed boost.

## 1. Design Constraints

From [[__Workspaces/PDU-ST/docs/11-Test-Plan/__init]] and [[01-Topology Selection]]:

| Parameter | Value |
|-----------|-------|
| Rated power | 30 kW |
| Enclosure dimensions | 482 x 320 x 133.5 mm (3U rack) |
| Enclosure volume | 20.6 L |
| Max ambient temperature | 55 deg C (full load) |
| Cooling method | Forced air, rear-to-front |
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
> - **DAB:** 390 W conduction spread across 24 MOSFETs (16.2 W each, Rth_jc = 0.7 deg C/W) -> ~109 deg C max
>
> The DAB also eliminates the resonant capacitor (no Cr losses) but adds series inductor losses and higher gate drive power (24 channels vs 6).

### 2.3 Auxiliary and Miscellaneous

| Component | Loss (W) | Notes |
|-----------|----------|-------|
| Fans (2-3 x 80-92 mm front exhaust) | 20 | 2-3 x 7-10 W at full speed |
| Auxiliary power supply | 10 | Standby + housekeeping |
| CAN transceiver + interface | 2 | SN65HVD230 + opto-isolation |
| Inrush limiter relay | 3 | Coil power when energized |
| Output contactor | 5 | Coil + contact I squared R |
| Wiring harness | 10 | Internal DC cables |
| **Aux Total** | **60** | |

### 2.4 System Loss Summary

| Stage | Loss (W) | Efficiency | % of Total Loss |
|-------|----------|------------|----------------|
| PFC (Vienna) | 363 | 98.8% | 33% |
| DC-DC (DAB x3) | 691 | 97.7% | 62% |
| Auxiliary | 60 | — | 5% |
| **System Total** | **1114** | **96.3%** | 100% |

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

The 482 x 320 x 133.5 mm (3U rack) enclosure uses a **single shared heatsink** carrying the combined PFC and DAB semiconductor heat loads. Rear-to-front forced air passes through the heatsink fin channels and exhausts via front-mounted fans.

```
            482 mm (enclosure width)
+------------------------------------------------------------------+
|                                                                    |
|  FRONT PANEL                                                       |
|  [FAN] [FAN] [FAN]  ◄── 2-3 x 80-92 mm front exhaust fans        |
|  ░░░░░░░░░░░░░░░░░░  hot air out                                  |
|                          │                                         |
|                          ▲                                         |
|  ┌── Controller Board (piggyback on AC-Entry back face) ──┐        |
|  │  dsPIC33CH512MP506, CAN, diagnostics (cool plenum)     │        |
|  └────────────────────────────────────────────────────────┘        |
|                          │ airflow                                  |
|                          ▲                                         |
|  ╔══════════════════════════════════════════════════╗               |
|  ║        SINGLE HEATSINK (~400 x 280 mm)          ║               |
|  ║                                                  ║               |
|  ║   [PFC Module]    [DC-DC Board]                  ║               |
|  ║   baseplate-      24x TO-263-7                    ║               |
|  ║   mounted         via PCB                         ║               |
|  ║                                                  ║               |
|  ║   363 W           691 W                          ║               |
|  ║               1054 W combined                    ║               |
|  ║                                                  ║               |
|  ║   ◄── rear-to-front airflow through fins ───     ║               |
|  ╚══════════════════════════════════════════════════╝               |
|                          │                                         |
|                          ▲                                         |
|  ┌── AC-Entry Board (vertical, acts as air baffle) ──┐             |
|  │  EMI filter, Vienna PFC, DC bus, contactor         │             |
|  └────────────────────────────────────────────────────┘             |
|                                                                    |
|  REAR PANEL (vented intake)                                        |
|  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  ambient air in                                  |
+------------------------------------------------------------------+
```

**Single heatsink specifications:**

| Parameter | Value |
|-----------|-------|
| Footprint | ~400 x 280 mm |
| Fin height | 40 mm |
| Fin count | ~65 (6 mm pitch) |
| Material | Aluminum 6063-T5 extrusion |
| Rth_sa (at 3 m/s forced air) | 0.035 deg C/W |
| Heat load | 1054 W (363 W PFC + 691 W DAB) |

> [!note] Single heatsink rationale
> The larger 3U rack enclosure (482 x 320 x 133.5 mm, 20.6 L) provides sufficient footprint for a single heatsink serving the PFC and DC-DC power stages. The Aux PSU board has been eliminated and replaced by a Meanwell WDR-120-24 DIN-rail PSU (not heatsink-mounted) feeding a 24V DC bus with per-board isolated DC-DC modules. This simplifies the mechanical design by eliminating the air baffle, reducing part count, and providing a single thermal reference plane. The PFC module's 62 mm baseplate mounts directly to the heatsink surface; the DC-DC power PCB (carrying 24 TO-263-7 MOSFETs) is thermally coupled via thermal interface material.

> [!note] Thermal coupling trade-off
> A single heatsink means all devices share the same base temperature. The PFC stage benefits significantly (lower Ths than a small dedicated heatsink would provide), while the DAB stage sees a small penalty (~2.3 deg C higher Ths than a dedicated DAB heatsink). The net effect is a healthier overall thermal budget — the former PFC hotspot concern is resolved, and the DAB penalty is well within margin.

### 3.3 Fan Selection

**Front exhaust fans (2-3 x 80-92 mm) — rear-to-front through enclosure:**

| Parameter | Value |
|-----------|-------|
| Fan type | 2-3 x 80 x 80 x 25 mm or 92 x 92 x 25 mm axial, 12 V PWM |
| Airflow per fan | ~60-80 CFM at free air |
| System airflow (with backpressure) | ~80-120 CFM total rear-to-front |
| Airflow path | ~320 mm (enclosure depth, rear to front) |
| Noise at full speed | ~50-52 dBA (per fan) |
| Power per fan | ~7-10 W |
| Speed control | PWM via dsPIC33CH, temperature-proportional |

**Noise budget (2-3 fans):**

| Condition | Fan Duty | Noise |
|-----------|----------|-------|
| All fans at 100% | 100% | ~55 dBA (2-3 fans combined) |
| Typical (40 deg C, 25 kW) | 40-60% | ~42 dBA |

> [!note] Noise budget
> At full fan speed (all fans): ~55 dBA system. Spec allows <=65 dBA — 10 dBA margin. Under typical conditions (Tambient < 40 deg C or output < 25 kW), fans run at reduced speed (~40-60%) for ~42 dBA. Fewer fans than the former 6-fan design simplifies wiring, reduces cost, and lowers acoustic signature.

## 4. Junction Temperature Analysis

### 4.1 Thermal Calculation Method

For each device, the junction temperature is:

$$T_j = T_{ambient} + P_{total,heatsink} \times R_{th,sa} + P_{device} \times (R_{th,jc} + R_{th,cs})$$

Where:
- P_device = power dissipated in the individual device
- P_total,heatsink = total power dissipated on the shared heatsink (1054 W)
- Rth_sa = heatsink-to-ambient thermal resistance (0.035 deg C/W)

### 4.2 Worst-Case Analysis (T_amb = 55 deg C, 30 kW)

**Heatsink surface temperature** (shared, single heatsink):

$$T_{hs} = 55 + 1054 \times 0.035 = 55 + 36.9 = 91.9 \text{ deg C}$$

> [!note] Comparison with former dual-heatsink design
> | Heatsink | Former Ths (deg C) | New Ths (deg C) | Change |
> |----------|-------------------|-----------------|--------|
> | PFC zone | 98.6 (363 W on 0.12 deg C/W) | 91.9 (shared) | **-6.7 deg C** (improved) |
> | DAB zone | 89.6 (691 W on 0.05 deg C/W) | 91.9 (shared) | **+2.3 deg C** (penalty) |
>
> The single heatsink averages the thermal load. The PFC zone benefits substantially; the DAB zone sees a modest penalty.

**PFC module junction temperature:**

| Device | P_dev (W) | Rth_jc + Rth_cs | delta_T_jc (deg C) | Tj (deg C) | Tj_max (deg C) | Margin (deg C) |
|--------|----------|----------------|------------|---------|------------|-------------|
| PFC module (per switch position) | 42.5 | 0.20 | 8.5 | 100.4 | 175 | **74.6** |

$$T_{j,PFC} = 91.9 + 42.5 \times 0.20 = 91.9 + 8.5 = 100.4 \text{ deg C}$$

> [!success] PFC junction temperature improved
> The PFC module Tj drops from 107 deg C (former dedicated heatsink at 98.6 deg C) to 100.4 deg C on the shared heatsink at 91.9 deg C. Margin to Tj_max improves from 68 deg C to 74.6 deg C. The larger shared heatsink spreads the PFC heat load more effectively than the former smaller dedicated unit.

**DAB MOSFET junction temperature:**

| Device | P_dev (W) | Rth_jc + Rth_cs | delta_T_jc (deg C) | Tj (deg C) | Tj_max (deg C) | Margin (deg C) |
|--------|----------|----------------|------------|---------|------------|-------------|
| DAB primary MOSFET (each of 12) | 19.4 | 0.90 | 17.5 | 109.4 | 200 | **90.6** |
| DAB secondary MOSFET (each of 12) | 19.4 | 0.90 | 17.5 | 109.4 | 200 | **90.6** |

$$T_{j,DAB} = 91.9 + 19.4 \times 0.90 = 91.9 + 17.5 = 109.4 \text{ deg C}$$

> [!note] DAB junction temperature — small penalty from shared heatsink
> The DAB MOSFET Tj increases from 107 deg C (former dedicated heatsink at 89.6 deg C) to 109.4 deg C on the shared heatsink at 91.9 deg C — a +2.4 deg C penalty. This is because the shared heatsink base is 2.3 deg C warmer than the former dedicated DAB heatsink. The margin to Tj_max remains excellent at 90.6 deg C (was 93 deg C). This is an acceptable trade-off for the simplified mechanical design and improved PFC thermal budget.

**Magnetic components** (mounted on heatsink or separate bracket):

| Component | P_dev (W) | Estimated Rth (deg C/W) | T_surface (deg C) | Notes |
|-----------|----------|---------------------|----------------|-------|
| Transformer (each) | 45 | 1.5 (core-to-ambient, forced air) | 122 | Core + copper at design center; from [[02-Magnetics Design]] |
| Series inductor (each) | 10 | 3.0 (toroid, limited contact) | 120 | Kool Mu toroid |

> [!tip] Thermal summary — single heatsink impact
> | Metric | Former Dual-HS Design | Single-HS Design | Change |
> |--------|----------------------|------------------|--------|
> | Ths (PFC zone) | 98.6 deg C | 91.9 deg C | -6.7 deg C (better) |
> | Ths (DAB zone) | 89.6 deg C | 91.9 deg C | +2.3 deg C (worse) |
> | Tj PFC module | 107 deg C | 100.4 deg C | -6.6 deg C (better) |
> | Tj DAB MOSFET | 107 deg C | 109.4 deg C | +2.4 deg C (worse) |
> | PFC margin to Tj_max | 68 deg C | 74.6 deg C | +6.6 deg C (better) |
> | DAB margin to Tj_max | 93 deg C | 90.6 deg C | -2.4 deg C (worse) |
> | Hottest junction | 107 deg C (tied) | 109.4 deg C (DAB) | +2.4 deg C |
>
> Net assessment: PFC thermal budget significantly improved, DAB sees minor penalty well within margin. Overall thermal design is healthy.

### 4.3 Capacitor Temperature Concern

The shared heatsink reaches 91.9 deg C at worst case — lower than the former PFC-dedicated heatsink (98.6 deg C), which reduces the thermal stress on nearby capacitors.

> [!warning] DC bus capacitors
> Electrolytic capacitors near the heatsink will see ~85-92 deg C ambient (improved from former ~90-99 deg C). Standard 105 deg C-rated electrolytics still have insufficient margin. Mitigation:
> - Use 125 deg C-rated low-ESR electrolytic capacitors (e.g., Nichicon UBY or Nippon Chemi-con KMZ)
> - Place bus capacitors away from the heatsink fins, in a lower-temperature zone
> - Add thermal isolation (air gap or insulating spacer) between capacitors and heatsink
>
> The lower heatsink surface temperature (91.9 vs 98.6 deg C) makes this easier to manage than in the former dual-heatsink design.

## 5. Operating Scenarios

### 5.1 Temperature vs. Output Power

| Condition | T_amb (deg C) | Output (kW) | P_loss (W) | T_hs (deg C) | Tj,PFC (deg C) | Tj,DAB (deg C) | Fan Speed |
|-----------|-----------|-------------|-----------|------------|-------------|-------------|-----------|
| Full load, hot | 55 | 30 | 1114 | 91.9 | 100.4 | 109.4 | 100% |
| Full load, typical | 40 | 30 | 1114 | 76.9 | 85.4 | 94.4 | 75% |
| Full load, cool | 25 | 30 | 1114 | 61.9 | 70.4 | 79.4 | 50% |
| Half load, hot | 55 | 15 | ~420 | 69.7 | 78.2 | 87.2 | 60% |
| Light load | 40 | 5 | ~140 | 44.9 | 53.4 | 62.4 | 30% |
| Standby | 40 | 0 | <8 | 40.3 | — | — | Off |

> [!note] Loss scaling
> Conduction losses scale as I squared (quadratic with load). Switching losses scale roughly linearly. Core losses are roughly constant. At half load (15 kW), total loss drops to ~420 W (not half of 1114 W — fixed losses dominate at light load).

### 5.2 Thermal Derating

The spec requires full 30 kW at 55 deg C. The analysis shows this is achievable with 90.6 deg C margin on the hottest junction (DAB MOSFET) — significantly improved from the LLC design's 42 deg C margin.

**Derating schedule (safety margin for prototype):**

| Ambient (deg C) | Max Output (kW) | Limiting Factor |
|-------------|----------------|-----------------|
| <=55 | 30 | Full rated |
| 55-65 | 25 (linear derate) | Heatsink temperature; bus cap life |
| 65-70 | 20 | Electrolytic cap life |
| >70 | Shutdown (OTP) | Protection trip |

> [!note] The derating is now limited by passive component temperatures (capacitors, magnetics) rather than semiconductor junctions. This is a healthier thermal design — semiconductors have generous margin.

## 6. Airflow Design

### 6.1 Rear-to-Front Single-Zone Architecture

The cooling system uses a single rear-to-front airflow path through the entire enclosure:

```
        482 mm (enclosure width)
+------------------------------------------------------------------+
|                                                                    |
|  FRONT PANEL                                                       |
|  [FAN 1] [FAN 2] [FAN 3]  ◄── 2-3 x 80-92 mm exhaust fans        |
|  ░░░░░░░░░░░░░░░░░░░░░░░  hot air out                             |
|                          │                                         |
|                          ▲                                         |
|  (Aux PSU eliminated — WDR-120-24 DIN-rail PSU near rear panel)    |
|                          │                                         |
|                          ▲                                         |
|  ╔══════════════════════════════════════════════════════╗           |
|  ║                                                      ║           |
|  ║        SINGLE HEATSINK (~400 x 280 mm)               ║           |
|  ║        1054 W combined heat load                     ║           |
|  ║        Rth_sa = 0.035 deg C/W                        ║           |
|  ║                                                      ║           |
|  ║   ◄── airflow through fin channels (280 mm) ───     ║           |
|  ║                                                      ║           |
|  ╚══════════════════════════════════════════════════════╝           |
|                          │                                         |
|                          ▲ (air slightly warmed, ~2-3 deg C)       |
|  ┌── AC-Entry Board (vertical, air baffle function) ──┐            |
|  │  Components face airflow; convective pre-cooling    │            |
|  │  EMI filter → Vienna PFC → DC bus → contactor       │            |
|  └────────────────────────────────────────────────────┘            |
|                          │                                         |
|                          ▲                                         |
|  REAR PANEL (vented intake grille)                                 |
|  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  ambient air in                             |
+------------------------------------------------------------------+
```

Air enters through the rear panel vented grille, passes over the vertically-mounted AC-Entry board (which acts as a natural air baffle separating the intake plenum from the heatsink zone), flows through the heatsink fin channels, and exits through the front-mounted exhaust fans.

### 6.2 Pressure Drop Budget

**Rear-to-front path (320 mm total depth):**

```
Component                  Pressure Drop (mm H2O)
-----------------------    ----------------------
Rear panel grille                 0.3
AC-Entry board obstruction        0.8
Heatsink fins (~65 fins,          3.5
  40 mm tall, 6 mm pitch,
  280 mm long, at 3 m/s)
Controller shelf gap              0.3
Front fan grille                  0.3
----------------------------------------------
Total                             5.2 mm H2O
```

At 5.2 mm H2O backpressure, 80-92 mm front fans deliver ~35-45 CFM each. With 2-3 fans: ~80-120 CFM total, corresponding to ~3 m/s average velocity through heatsink fin channels.

### 6.3 Single-Zone Benefits

1. **Simplified mechanical design** — no internal air baffle, no sidewall fan cutouts, no fin-channel fans
2. **Industry-standard panel layout** — AC-rear/DC-front follows the convention for EV charging power modules, with rear-to-front airflow ensuring DC output connectors are on the accessible front panel
3. **Fewer fans** — 2-3 front fans vs former 6 fans (4 sidewall + 2 fin-channel), reducing cost, wiring, and failure modes
4. **Lower noise** — ~55 dBA max vs former ~59 dBA, with 10 dBA margin to spec
5. **Natural air staging** — AC-Entry board at the rear provides convective pre-cooling of EMI filter and PFC passives before air reaches the main heatsink

## 7. Component-Level Thermal Summary

| Component | Qty | Loss/Unit (W) | Total (W) | Tj or Tsurf (deg C) | Limit (deg C) | Margin (deg C) | Status |
|-----------|-----|--------------|----------|-----------------|-----------|------------|--------|
| PFC module (per position) | 6 pos | 42.5 | 255 | 100.4 | 175 | 74.6 | OK |
| DAB primary MOSFET | 12 | 19.4 | 233 | 109.4 | 200 | 90.6 | OK |
| DAB secondary MOSFET | 12 | 19.4 | 233 | 109.4 | 200 | 90.6 | OK |
| Transformer (x3) | 3 | 45 | 135 | 122 | 180 (ferrite Curie) | 58 | OK |
| Series inductor (x3) | 3 | 10 | 30 | 120 | 200 (Kool Mu) | 80 | OK |
| DC bus capacitor | — | 10 | 10 | 85-92 | 125 (rated) | 33-40 | OK |
| Gate drivers (Microchip) | 15 | 1.3 | 20 | ~95 | 150 | 55 | OK |
| dsPIC33CH512MP506 | 1 | 2 | 2 | ~80 | 125 | 45 | OK |

## 8. Reliability Impact

### 8.1 Capacitor Life

Electrolytic capacitor life follows the Arrhenius equation (halving rule):

$$L = L_0 \times 2^{(T_{rated} - T_{actual})/10}$$

For a 125 deg C-rated, 10,000-hour capacitor at Tcap = 90 deg C (improved from former ~95 deg C due to lower heatsink temperature):

$$L = 10000 \times 2^{(125-90)/10} = 10000 \times 2^{3.5} = 10000 \times 11.3 = 113{,}000 \text{ hours}$$

This approaches the 120,000-hour MTBF target. With careful capacitor placement (keeping Tcap at or below 88 deg C), the target is met comfortably.

> [!tip] The single heatsink's lower surface temperature (91.9 deg C vs former PFC heatsink at 98.6 deg C) directly benefits capacitor life. The 6.7 deg C reduction translates to ~1.5x longer capacitor life via the Arrhenius halving rule. Use 125 deg C-rated electrolytic capacitors and place bus capacitors away from the hottest heatsink zones.

### 8.2 Fan Life

At full speed continuous: typical fan MTBF = 70,000 hours (ball bearing) to 100,000+ hours (fluid dynamic bearing). With PWM speed reduction during normal operation (average ~50% speed), effective fan life extends to >150,000 hours.

**Recommendation:** Dual ball bearing or FDB fans. Include fan-fail detection (tachometer feedback to dsPIC33CH) with automatic derating if a fan fails. With only 2-3 fans (vs former 6), each fan is more critical — N+1 redundancy (3 fans where 2 suffice) is recommended.

### 8.3 Semiconductor Life

All SiC devices operate well within their Tj_max limits. The worst-case junction temperature is 109.4 deg C (DAB MOSFET), which is 90.6 deg C below Tj_max = 200 deg C. At these temperatures, SiC MOSFETs have effectively unlimited life with no significant wear-out mechanism for at least 20 years.

> [!success] The migration from LLC passive diodes to DAB active MOSFETs, combined with the single-heatsink rear-to-front cooling architecture, provides excellent semiconductor reliability margins. The former 42 deg C margin (LLC diode at 133 deg C) is now 90.6 deg C (DAB MOSFET at 109.4 deg C). The PFC module margin improves to 74.6 deg C (was 68 deg C with dedicated heatsink).

## 9. Design Risks and Open Items

| Risk / Item | Severity | Status | Mitigation |
|-------------|----------|--------|------------|
| 24 TO-263-7 thermal management on PCB | Medium | Open | Power PCB must have adequate thermal vias and copper planes; validate Rth_cs = 0.20 deg C/W assumption with prototype measurement |
| PFC module thermal interface reliability | Medium | Open | Validate baseplate-to-heatsink interface with thermal cycling; torque spec for mounting screws |
| Heatsink temperature vs. bus caps | Medium | Watchlist | Use 125 deg C electrolytics; thermal isolation between heatsink and caps; lower Ths (91.9 vs 98.6 deg C) reduces risk vs former design |
| Single heatsink thermal coupling | Medium | Open | PFC and DAB share heatsink base temperature — localized hot zones on heatsink could cause cross-stage thermal influence; validate with CFD that heatsink spreading resistance keeps temperature gradients <5 deg C across surface |
| Front fan redundancy | Medium | Planned | With 2-3 fans, loss of one fan reduces airflow by 33-50%; specify N+1 (3 fans) and include tach monitoring with automatic derating on fan failure |
| Altitude derating (air density drops) | Low | Open | Add altitude-aware derating table if deployed above 2000 m |
| Transformer core temperature measurement | Low | Open | Add NTC on one transformer per module for OTP |
| DAB higher total loss vs LLC | Low | Accepted | 1114 W vs 941 W (+18%); offset by much better thermal distribution and elimination of hotspot |
| Rear-to-front air path obstruction | Low | Open | AC-Entry board acts as partial obstruction; ensure adequate vent area (>60% open) in board mounting to maintain airflow |

## 10. Next Steps

- [ ] CFD simulation of enclosure airflow — validate rear-to-front single heatsink, 3 m/s through fin channels, temperature gradients across heatsink surface
- [ ] Prototype heatsink procurement (~400 x 280 mm extrusion) and thermal impedance measurement
- [ ] Validate TO-263-7 PCB thermal via design (target Rth_cs <= 0.20 deg C/W)
- [ ] PFC module mounting and thermal interface validation on shared heatsink
- [ ] Front fan curve characterization at system backpressure (5.2 mm H2O)
- [ ] Select specific 125 deg C electrolytic capacitors for DC bus (BOM update)
- [ ] Heatsink spreading resistance measurement — verify <5 deg C gradient between PFC and DAB mounting zones
- [ ] Add NTC placement for OTP sensing (heatsink center, heatsink edges, transformer, ambient)
- [ ] Validate AC-Entry board airflow obstruction (>60% open area through vertical mounting)

## 11. References

- [[01-Topology Selection]] — Architecture, semiconductor BOM, efficiency targets
- [[02-Magnetics Design]] — Transformer and inductor loss budgets
- [[03-DAB Power Transfer Analysis]] — DAB operating points, phase-shift modulation, and ZVS boundaries
- [[03-Microchip SiC Device Selection]] — Device selection rationale and thermal parameters
- [[10-Mechanical Integration - Layout Options]] — Enclosure and board layout architecture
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
| 1.1 | 2026-02-24 | Manas Pradhan | Cooling redesign: dual heatsink + 6-fan push-pull cross-flow architecture — replace 3x92mm series-flow fans with 4x80mm sidewall + 2 fin-channel fans, add air baffle, eliminate +5.3 deg C pre-heating penalty, DAB Tj reduced from 113 to 107 deg C, fan power 15W→30W, updated airflow design and pressure drop budgets |
| 1.2 | 2026-02-24 | Manas Pradhan | Single-heatsink redesign for 3U rack enclosure (482x320x133.5mm): replace dual heatsinks + air baffle with single ~400x280mm shared heatsink (Rth_sa=0.035 deg C/W), rear-to-front airflow with 2-3 front exhaust fans replacing 6-fan cross-flow, Ths=91.9 deg C shared — PFC Tj improved 107→100.4 deg C, DAB Tj slightly higher 107→109.4 deg C, fan power 30W→20W, noise 59→55 dBA |
