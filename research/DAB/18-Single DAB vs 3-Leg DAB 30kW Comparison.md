---
tags: [pdu-micro, research, DAB, 3-leg-interleave, single-DAB, topology, SiC, trade-study]
created: 2026-04-23
updated: 2026-04-23
status: approved
aliases: [Single vs 3-Leg DAB, 30kW DAB Comparison, 1-phase vs 3-phase DAB]
---

# Single 30 kW DAB vs 3-Leg Interleaved DAB Comparison

> [!success] Verdict (Rev 1.0 — 2026-04-23)
> **3-Leg Interleaved DAB confirmed on first-principles grounds.** The 3-leg design was originally chosen because Microchip DS70005603A (11 kW DAB, 2025) provides a turnkey per-leg building block, not from an explicit benchmark against a single 30 kW DAB. This note closes that gap.
>
> Re-analyzed from scratch, the single-DAB alternative loses on **conduction loss** (switch I²R scales with the square of per-switch current — concentrating 30 kW in one bridge drives ~3× higher conduction loss for the same R_DSon), **capacitor bank stress** (no triplen ripple cancellation on DC bus or output), **fault tolerance** (single-point-of-failure on the transformer; no N-1 degraded mode), and **magnetics sourcing** (no 30 kW off-the-shelf planar; custom tooling required). It wins on **control simplicity** (1 MCU vs 4) and **PCB/mechanical footprint**, but those wins are consumed by the larger capacitor bank and heavier single-point thermal concentration at the transformer.
>
> **What would flip the verdict**: (a) a vendor release of a 30 kW single-stage turnkey DAB reference (Microchip, Wolfspeed, ST, onsemi — none in 2026), (b) a product-scope pivot to 400V-only EV charging (no 800 V coverage), which would be better served by Polymorphic (see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]]) rather than a single-DAB anyway, or (c) a hard cost-reduction target that forces monolithic integration at volumes where custom 30 kW magnetics amortize. None of these apply to PDU-Micro's 2026–2027 programme.

---

## 1. Introduction & Scope

Both designs target **30 kW isolated DC-DC conversion** on the PDU-Micro module. They share:

- **Input**: 750 V nominal DC bus from upstream Vienna PFC (650–920 V tracking).
- **Output**: 150–900 VDC, 0–60 A, constant-power above 500 V.
- **Isolation**: 4 kV reinforced, active primary + active secondary (V2G hardware-ready).
- **Semiconductor platform**: Microchip mSiC (MSC0xxSMA120B4 family, 1200 V, TO-263-7).
- **Control platform**: Microchip dsPIC33CK256MP506 with CAN-FD.
- **Switching frequency**: 100 kHz nominal, SPS modulation baseline.
- **Thermal**: air-cooled on shared ~500 × 320 mm extrusion heatsink, 55 °C ambient full load.

They differ in whether the 30 kW is delivered by **one** single-phase DAB or by **three** 10 kW single-phase DAB "legs" bus-paralleled with 120° interleave.

This note is deliberately narrower than [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/02-DC-DC Topology Trade Study]] (which compared LLC, PSFB, DAB, CLLC, SRC) and [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] (which compared asymmetric single-stage to 3-leg DAB). Here: **DAB vs DAB**, single vs interleaved, apples-to-apples.

---

## 2. Topology & Power Stage

### Design A — 3-Leg Interleaved DAB (current)

Three identical DAB full-bridge pairs, each rated 10 kW, bus-paralleled on input and output, PWM phase-shifted 120° apart. Each leg is a port of Microchip DS70005603A. Primary + secondary bridges both active (SiC MOSFETs). Supervisor MCU arbitrates setpoints and phase synchronization over intra-module CAN-FD + SPI SYNC pulse. See [[17-Microchip 11kW DAB Reference Design]] for per-leg reference details.

### Design B — Single 30 kW DAB (alternative)

One DAB full-bridge pair at 30 kW, single transformer, single shim inductor, single controller. Single-phase-shift (SPS) modulation identical in form to a single DS70005603A leg, but scaled 3× in power. No vendor reference exists at this power rating — custom design required.

| | Design A (3-Leg) | Design B (Single) |
|---|---|---|
| Bridges | 3 primary + 3 secondary | 1 primary + 1 secondary |
| Phase count | 3 (120° offset) | 1 |
| Power per bridge | 10 kW | 30 kW |
| Bus-paralleling | Input & output | N/A |
| Reference | DS70005603A × 3 (turnkey) | None (custom) |

---

## 3. Semiconductor Selection

### RMS current per switch position

At 750 V bus and 30 kW total:

- **3-Leg**: primary DC-side average current per leg = 10 kW / 750 V = **13.3 A**. Each switch sees this current for half the cycle → I_RMS_per_switch ≈ 13.3 × √0.5 ≈ **9.4 A**.
- **Single**: primary DC-side average = 30 kW / 750 V = **40 A**. I_RMS_per_switch ≈ 40 × √0.5 ≈ **28.3 A**.

### Conduction loss (MSC025SMA120B4, 25 mΩ @ T_j = 100 °C)

| Design | I_RMS / switch | Loss / switch | Switches | **Total conduction** |
|---|---|---|---|---|
| 3-Leg | 9.4 A | 2.2 W | 24 | **~53 W** |
| Single (same R_DSon) | 28.3 A | 20.0 W | 8 | **~160 W** |

**The single-DAB burns ~3× more conduction loss for the same R_DSon**, because I²R scales with the square of per-switch current. 3-leg cuts per-switch current by 3× (9× per-switch loss reduction), then re-multiplies by 3× the device count — net 3× lower system conduction loss.

### Matching 3-Leg conduction in a single-DAB

To equalize system conduction loss, the single-DAB needs ~9× lower R_DSon per switch position (i.e. ~2.8 mΩ effective). Practical options:

| Option | Per-switch | Devices | Board impact |
|---|---|---|---|
| 8× MSC017SMA120B4 (17 mΩ) | 13.3 W | 8 | Still 2× 3-leg loss |
| 16× MSC017SMA120B4 (2 parallel) | 6.6 W | 16 | ~equals 3-leg, same part count as 3-leg |
| 8× MSC006 / custom 6 mΩ die | ~5 W | 8 | Die not in Microchip mSiC catalog |
| 24× MSC025 (3 parallel) | 2.2 W | 24 | **Identical to 3-leg part count** |

> [!note] Key finding
> The intuitive "single-DAB uses fewer switches" advantage **largely disappears under an equal-loss constraint**. Matching 3-leg's conduction budget forces either paralleling to 16–24 devices (same count, plus layout difficulty) or moving to a lower-R mSiC die that Microchip does not currently catalog for this voltage class.

### Switching loss & ZVS

Both designs operate in ZVS range near unity voltage ratio (V_bus/nV_out ≈ 1 with PFC tracking). At extreme voltage ratios (900 V out, 650 V in), ZVS is lost on one bridge and hard-switching penalty applies. Per-device switching loss is ~identical (same V_DS, same f_sw) — the **total** switching loss is therefore dominated by device count. 3-leg (24 devices) sees more aggregate switching loss than single-DAB (8 devices) at the same per-device E_on/E_off. This partially offsets the conduction advantage but not fully at the 30 kW operating point, where conduction dominates.

Rough split at 750 V in / 750 V out, 30 kW:

| | Conduction | Switching | **Total FET loss** |
|---|---|---|---|
| 3-Leg (24× MSC025) | 53 W | ~60 W (2.5 W/device) | **~113 W** |
| Single (8× MSC025) | 160 W | ~20 W (2.5 W/device) | **~180 W** |
| Single (16× MSC017 parallel) | 53 W | ~25 W | **~78 W** |

Single-DAB only "wins" on FET loss if devices are paralleled aggressively — at which point the device-count argument collapses.

---

## 4. Magnetics

### Transformer

| | Design A | Design B |
|---|---|---|
| Count | 3× | 1× |
| Per-unit rating | 11 kW (Payton 63166) | 30 kW (custom) |
| Availability | **Off-the-shelf** Payton planar, catalog part | **Custom tooling required** — no 30 kW planar in Payton, Standex, ICE Components, Premo catalogs |
| Turns ratio | 20:14, Np = 20 | Similar n, higher Np or larger core |
| Leakage | 30 µH (Payton-characterized, tight tolerance) | Custom target, wider tolerance |
| Est. unit cost @100 | $80 × 3 = **$240** | **$280–420** (NRE amortized over low volume) |

A single 30 kW planar transformer hits classical core-vs-copper tradeoff hard: window area must accept 2.3× the primary RMS current, either driving a larger EE/EI core or forcing parallel flat-wire windings. Thermal pockets concentrate — one TX dissipating ~80 W vs three at ~25 W each with independent cooling paths.

### Shim inductor

| | Design A | Design B |
|---|---|---|
| Per-unit | Payton 63296 (47 µH, 31 A pk) | Custom ~16 µH, 95 A pk |
| Count | 3× | 1× |
| Est. cost | $25 × 3 = **$75** | **$60–90** |

Single-shim inductor must carry ~3× the peak current — larger Kool Mu or distributed-gap ferrite, larger wire gauge, higher copper loss.

### Sourcing risk

Payton 63166 + 63296 are Microchip-characterized for DS70005603A — vendor-supported, drop-in proven. A custom 30 kW planar adds 8–12 weeks of magnetics NRE and creates a single-vendor supply dependency. **Significant schedule risk against pilot build targets**.

---

## 5. Capacitor / Filter Sizing

### DC bus input capacitor

Triplen harmonic cancellation at 120° phase-shift cancels the 1st, 2nd harmonics of the switching ripple on the DC bus — the residual input cap current is concentrated at 3×f_sw (300 kHz) with ~1/3 the amplitude.

Typical DC bus RMS cap current @ 750 V, 30 kW, SPS, unity ratio:

| Design | Cap RMS current | Film cap bank @ 500 V/30 A-class | Est. cost |
|---|---|---|---|
| 3-Leg | ~6–8 A_RMS | 2× B32778 (or similar) | **~$30** |
| Single | ~18–22 A_RMS | 5–6× B32778 | **~$75–90** |

Single-DAB needs **roughly 3× the input capacitor bank** to carry un-cancelled ripple current within rated life.

### Output capacitor

Same story: 3-leg delivers 3×f_sw output ripple at reduced amplitude; single-DAB delivers 2×f_sw ripple at full amplitude.

| Design | Output cap bank | Est. cost |
|---|---|---|
| 3-Leg | ~3× 2.2 µF film + 2× 220 µF electrolytic | **~$55** |
| Single | ~5× 2.2 µF film + 4× 220 µF electrolytic | **~$115** |

### Filter cost delta

**Single-DAB pays ~$130 more** in capacitor bank @100 qty. This largely cancels the magnetics savings.

---

## 6. Efficiency & Thermal

### System efficiency estimate (750 V in / 750 V out, full load)

| Loss source | 3-Leg | Single (8× MSC025) | Single (16× MSC017 //) |
|---|---|---|---|
| FET conduction | 53 W | 160 W | 53 W |
| FET switching | 60 W | 20 W | 25 W |
| TX core + copper | 75 × 3 = 225 W | ~210 W | ~210 W |
| Shim inductor | 18 × 3 = 54 W | ~45 W | ~45 W |
| Cap ESR | ~10 W | ~25 W | ~25 W |
| Gate drive / aux | 10 W | 6 W | 8 W |
| **Total DC-DC loss** | **~412 W** | **~466 W** | **~366 W** |
| **DC-DC efficiency @ 30 kW** | **98.63 %** | **98.47 %** | **98.80 %** |

- Single-DAB at MSC025 parity loses **~0.16 pp** efficiency to concentrated conduction — measurable, meaningful over a cabinet-year of operation (thousands of kWh lost).
- Single-DAB with paralleled MSC017 beats 3-leg on paper by ~0.17 pp, **but erases the part-count savings and adds layout burden** — marginal return for the risk.

### Thermal distribution

- **3-Leg**: 24 FETs + 3 TX + 3 shims spread across the ~500 × 320 mm heatsink. Per-FET heatsink dissipation ~4.7 W. Per-TX ~75 W concentrated over a 110 × 100 mm footprint → manageable local hot spot.
- **Single**: 8 FETs + 1 TX + 1 shim concentrated on a smaller area. Per-FET dissipation ~22 W (same device) — approaches TO-263-7 package thermal limit without aggressive heatsink contact. Per-TX ~210 W concentrated over a 150 × 130 mm footprint → higher peak core temperature, tighter margin to ferrite Curie.

**3-leg offers better loss spreading and lower peak component temperatures** at the same heatsink.

---

## 7. Reliability & Fault Tolerance

### Naive parts-count MTBF

More parts = lower predicted MTBF (series-reliability assumption). Telcordia-style arithmetic:

| | 3-Leg | Single |
|---|---|---|
| Active devices | 24 FETs + 3 TX + 3 shim + 4 MCU = 34 | 8 FETs + 1 TX + 1 shim + 1 MCU = 11 |
| Naive relative FIT | ~3× higher | baseline |

### But: graceful degradation

| Failure mode | 3-Leg response | Single response |
|---|---|---|
| 1 FET short | Isolate leg (fuse + host FET) → module runs at 20 kW, 2/3 output | **Module shuts down** |
| 1 TX winding fault | Isolate leg → 20 kW | **Module shuts down** |
| 1 MCU leg slave fault | Supervisor parks leg → 20 kW | **Module shuts down** |
| Supervisor MCU fault | Safe-state, module down | N/A (no supervisor) |

**N-1 availability at 20 kW** (66% of rated) is a meaningful operational advantage for fleet charging — a cabinet stack can continue delivering ~140 kW instead of 120 kW on a 5-module deployment with one degraded module. See [[__Workspaces/Energy/PDU/PDU-Micro-50KW/research/13-Architecture A Trade Study]] for the cabinet-level availability calculus.

### Fault containment

3-leg's leg-isolation reduces the blast radius of a single SiC failure: gate-driver desat + host FET isolation prevents bus shoot-through propagating into the other two legs. A single-DAB failure typically escalates to a bus short and primary-side arc unless per-device fusing is used (adds cost, degrades efficiency).

**Fault tolerance decisively favors 3-leg.**

---

## 8. Control Complexity & Firmware

| | 3-Leg | Single |
|---|---|---|
| MCU count | 4× dsPIC33CK256MP506 | 1× dsPIC33CK256MP506 |
| PWM channels needed | 4 per leg × 3 = 12 | 4 |
| Phase-sync mechanism | 120° skew across 3 legs via SPI SYNC + CAN-FD setpoint | None |
| Control loop | Supervisor CC/CV outer + 3 inner SPS; leg firmware 3× reuse of DS70005603A | Single CC/CV + SPS, single MCU |
| Firmware LOC estimate | ~8 kLOC (leg, ported) + 3 kLOC (supervisor) = 11 kLOC | ~6 kLOC (scratch or ported) |
| Firmware risk | **Low** on legs (reference port); moderate on supervisor | Moderate overall (no turnkey scratch ref at 30 kW) |

Single-DAB wins on architectural simplicity (1 loop, 1 MCU, no phase sync). 3-leg wins on **firmware reuse**: the per-leg firmware is an unmodified DS70005603A port with primary-side V_BUS sense stripped (consumed via CAN-FD from supervisor). The supervisor adds a well-scoped new component (setpoint arbitration + phase-offset scheduling), not a full control loop rewrite.

See [[16-dsPIC33CK Controller Architecture]] for per-MCU resource budgeting.

---

## 9. EMI

### Conducted EMI on DC bus

| | 3-Leg | Single |
|---|---|---|
| Fundamental ripple frequency on bus | 3 × f_sw = 300 kHz | 2 × f_sw = 200 kHz |
| Fundamental amplitude (relative) | ~1/3 | 1 |
| 1st & 2nd harmonics | Cancelled (120° interleave) | Present |
| CISPR 11 Class A margin | Easier (lower amplitude, higher frequency) | Tighter (larger input filter needed) |

Single-DAB needs a **larger common-mode choke + DM L-C filter** to hit the same CISPR 11 limits. This further closes the cost/area gap.

### Radiated EMI

Per-device switch-node dV/dt is unchanged (same SiC, same gate drive). 3-leg has 3× more switch nodes on the PCB — more potential radiators, but each at lower current and phase-shifted (partial cancellation). Net: roughly equivalent radiated performance with proper guard-ring and snubber design.

---

## 10. PCB Area & Mechanical

| | 3-Leg | Single |
|---|---|---|
| Board area est. | ~460 × 300 mm (6L) | ~300 × 240 mm (6L) |
| Board cost @100 | ~$230 | ~$130 |
| Primary power-loop layout | 3× identical cells, predictable | Single concentrated high-current loop, harder to route |
| Heatsink interface | Distributed TIM contact, easier | Concentrated, requires precise flatness and TIM stack-up |
| Current density peak | Moderate | **High** — 40 A average, ~80 A peak on single primary loop |
| Mechanical complexity | Repeated sub-assembly | Simpler, single assembly |

Single-DAB wins on board area (**~$100 PCB cost saving**) and mechanical simplicity, but loses on high-current layout difficulty. 3-leg's repeated-cell layout is easier to validate (once-per-leg) and gives better impedance matching in the power loops.

---

## 11. BOM & Cost (Per Module)

Rolled up from §3–§10, pilot-quantity pricing (qty 10–50):

| Category | 3-Leg (current) | Single (MSC025 baseline) | Single (16× MSC017 //) |
|---|---|---|---|
| SiC MOSFETs | $720 (24× MSC025) | $240 (8× MSC025) | $560 (16× MSC017) |
| Gate drivers | $72 (24×) | $24 (8×) | $48 (16×) |
| Transformer | $240 (3× Payton 63166) | $280–420 (custom) | $280–420 |
| Shim inductor | $75 (3× Payton 63296) | $60–90 | $60–90 |
| DC bus caps | ~$30 | ~$85 | ~$85 |
| Output caps | ~$55 | ~$115 | ~$115 |
| EMI filter | ~$35 | ~$65 | ~$65 |
| Current sensing | $54 (6× CST + 3× MCR1101) | $25 | $25 |
| Controllers (MCU) | $24 (4×) | $6 (1×) | $6 (1×) |
| Aux supplies | $30 | $18 | $18 |
| PCB @100 | $230 | $130 | $130 |
| Assembly @100 | (absorbed) | (absorbed) | (absorbed) |
| **DC-DC BOM total** | **~$1,565** | **~$1,048–1,228** | **~$1,392–1,572** |

- **MSC025 baseline single-DAB saves ~$340–520** but eats **0.16 pp efficiency + loses N-1 fault tolerance + adds 8–12 weeks of magnetics NRE**.
- **Paralleled MSC017 single-DAB** nets roughly break-even on cost but still loses N-1 fault tolerance, 800 V margin, and adds custom magnetics NRE.

Volume pricing (@500): differential compresses further — SiC device pricing falls faster than custom magnetics, narrowing the single-DAB savings toward $200–300.

Reference: [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/07-BOM and Cost Analysis]].

---

## 12. Time-to-Market & Design Risk

| Factor | 3-Leg | Single |
|---|---|---|
| Per-leg reference | DS70005603A (2025), hardware + firmware characterized | **None** |
| Firmware reuse | 3× port of reference with V_BUS sense stripped | Scratch design |
| Magnetics NRE | Catalog Payton, 2–4 weeks lead | Custom planar, **8–12 weeks NRE + tooling** |
| Pilot build schedule | Q3 2026 achievable | Q4 2026 earliest |
| First-article yield risk | Low (reference-proven) | Moderate–high (new layout, new magnetics) |

**Single-DAB carries ~2 months schedule risk and higher first-article rework probability** against a 2026 pilot target.

---

## 13. Market-Standard Comparison

No commercial 30 kW **single-stage** DAB reference exists from major SiC vendors as of 2026. Precedent for 30 kW+ isolated DC-DC in EV charging and energy storage:

| Vendor | Reference | Topology | Phase count |
|---|---|---|---|
| Wolfspeed | CRD30DD12N-K | LLC | **3-phase interleaved** |
| ST Microelectronics | STDES-30KWLLC | LLC | **3-phase interleaved** |
| onsemi | NCD57201 / BRDGFT33CS12N065 | DAB | Modular/interleaved |
| Microchip | DS70005603A | DAB | 1-phase (**11 kW leg**, intended for stacking) |
| Infineon | CoolSiC 30kW demo (AN_2110) | LLC | 3-phase interleaved |

**Industry practice at ≥30 kW isolated is multi-phase interleaving**, for exactly the reasons enumerated in §3–§7: conduction loss, capacitor stress, thermal distribution, fault tolerance. There is no single-stage 30 kW DAB in commercial EV charging — absence of evidence is not proof, but the pattern is strong.

---

## 14. Summary Matrix

| Criterion | 3-Leg | Single | Winner | Delta |
|---|---|---|---|---|
| FET conduction loss | 53 W | 160 W (MSC025) / 53 W (MSC017//) | **3-Leg** | Same-die: 3× better |
| Efficiency @ 30 kW | 98.63 % | 98.47 % / 98.80 % | **3-Leg** (at parity cost) | 0.16 pp |
| Peak component temp | Distributed | Concentrated (TX + FET) | **3-Leg** | Meaningful margin |
| Input cap bank cost | $30 | $85 | **3-Leg** | $55 |
| Output cap bank cost | $55 | $115 | **3-Leg** | $60 |
| EMI filter cost | $35 | $65 | **3-Leg** | $30 |
| SiC FET cost (equal loss) | $720 | $560 (16×MSC017) | Single | $160 |
| Magnetics cost | $315 (catalog) | $340–510 (custom) | **3-Leg** | $25–195 |
| Controllers cost | $24 | $6 | Single | $18 |
| PCB area cost | $230 | $130 | Single | $100 |
| **Total BOM @100** | **$1,565** | **$1,048–1,572** | **Tie-to-Single** | $0–520 |
| Control simplicity | 4 MCU, phase-sync | 1 MCU, no sync | **Single** | Architectural |
| Firmware reuse | 3× DS70005603A port | Scratch | **3-Leg** | ~50% LOC reuse |
| Fault tolerance (N-1) | 20 kW degraded | All-or-nothing | **3-Leg** | Decisive |
| EMI / ripple | Triplen cancellation | None | **3-Leg** | Meaningful |
| Time-to-market | Q3 2026 (ref-proven) | Q4 2026 (custom mag NRE) | **3-Leg** | ~2 months |
| First-article risk | Low | Moderate–high | **3-Leg** | Decisive |
| 800 V EV coverage | Yes (900 V out) | Yes (same design target) | **Tie** | — |
| V2G hardware-ready | Yes | Yes | **Tie** | — |
| Industry precedent | Yes (Wolfspeed, ST, Infineon) | **None at 30 kW** | **3-Leg** | Material |

**Scoreboard: 11 criteria favor 3-Leg, 3 favor Single, 2 tie.**

---

## 15. Verdict & Flipping Conditions

### Verdict

**Keep the 3-Leg Interleaved DAB design.** The original DS70005603A-driven choice is confirmed on first-principles grounds independent of the reference availability: conduction loss, capacitor bank stress, fault tolerance, and magnetics sourcing all favor multi-phase interleaving at this power point. The single-DAB's wins (control simplicity, board area, FET count at the nominal MSC025 design point) are either (a) erased when conduction loss is equalized, or (b) consumed by the larger capacitor and filter banks.

### Flipping conditions

The verdict would be revisited if any of the following occur:

1. **Vendor-published 30 kW single-stage DAB turnkey reference** — e.g., a Microchip DS700xxxxx successor to DS70005603A at 30 kW, or Wolfspeed / Infineon / onsemi equivalent. Would eliminate the magnetics NRE and firmware-scratch risk. Not currently in any roadmap we have visibility into.
2. **Product-scope pivot to 400V-only EV charging** — drops the 800 V output requirement. In that case, the better alternative is **not** a single-DAB, it's the **Polymorphic single-stage asymmetric FB** already evaluated in [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] Rev 0.8. Single-DAB has no cost or performance advantage over Polymorphic for 400V-class targets.
3. **Cost-down pressure at high volume (>5,000 modules/yr)** — amortizes custom 30 kW magnetics NRE. Even at this volume, the single-DAB's cap-bank and conduction losses persist as recurring costs; the break-even vs 3-leg still likely favors 3-leg.
4. **Lower-R_DSon mSiC die available in 1200 V class** — e.g., MSC010SMA120B4 or equivalent <15 mΩ single die. Would make 8-device single-DAB competitive on conduction. Would not restore fault tolerance or ripple cancellation.

None of these conditions apply to the PDU-Micro 2026–2027 programme. **No design change recommended.**

---

## 16. References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/02-DC-DC Topology Trade Study]] — broader LLC/PSFB/DAB/CLLC/SRC comparison
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] — polymorphic single-stage alternative (separate trade study)
- [[17-Microchip 11kW DAB Reference Design]] — DS70005603A per-leg reference
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/08-Microchip DAB Reference Design]] — earlier 10 kW DAB reference (DS00005741A context)
- [[__Workspaces/Energy/PDU/PDU-Micro-50KW/research/13-Architecture A Trade Study]] — cabinet-level availability math, N-1 module framing
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] — authoritative topology choice
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] — DC-DC loss budget baseline
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/07-BOM and Cost Analysis]] — cost baseline
- Microchip DS70005603A — 11 kW dsPIC33 DAB Demonstration Application User Guide (2025)
- Wolfspeed CRD30DD12N-K product brief — 3-phase interleaved LLC 30 kW reference
- ST STDES-30KWLLC application note — 3-phase interleaved LLC 30 kW reference
- Infineon AN_2110_PL52_2110_152319 — 30 kW 3-phase interleaved LLC with CoolSiC

---

## Revision History

| Rev | Date | Author | Changes |
|---|---|---|---|
| 1.0 | 2026-04-23 | Manas Pradhan | Initial trade study. First-principles comparison of single 30 kW DAB vs 3-leg interleaved DAB, holding input/output/SiC/MCU platform constant. Verdict: 3-leg confirmed. §15 lists explicit flipping conditions. |
