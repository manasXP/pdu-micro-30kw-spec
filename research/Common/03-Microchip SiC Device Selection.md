---
tags: [pdu, SiC, Microchip, MOSFET, device-selection, thermal]
created: 2026-02-23
aliases: [Microchip SiC Selection, SiC Device Comparison, Microchip SiC Device Selection]
---

# Microchip SiC Device Selection

> [!warning] §3 + §4 superseded by Rev 1.0 (2026-04-22)
> Rev 1.0 reverses the Rev 0.8 Polymorphic DC-DC migration in favor of a **3-leg interleaved DAB per Microchip 11 kW DAB DS70005603A × 3** with active-secondary rectification. The DC-DC sections below describe the superseded Rev 0.8 selection (4× MSC025SMA120B4 primary + 4× SiC Schottky secondary, single H-bridge); the current selection is **24× MSC025SMA120B4 (8 per leg × 3 legs: 4 primary + 4 active-secondary)** with **no SiC Schottky diodes on the DC-DC secondary**. The PFC sections (Vienna module / discrete SiC) are also stale post-Rev 0.9 — current PFC uses discrete 700 V mSiC MOSFETs + 1200 V mSiC Schottky diodes per **MSCSICPFC/REF5 (DS50002952B)**, not the prior MSCSM120VR1M16CTPAG triple module. Authoritative device list lives in [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/07-BOM and Cost Analysis]] §1 (Rev 1.0). Treat the analysis below as historical trade-study record.

This note documents the SiC semiconductor device selection for the 30 kW PDU, migrating from the previous ST Microelectronics-based design to an all-Microchip SiC component set. The migration consolidates the supply chain under a single SiC vendor and takes advantage of Microchip's integrated power module offerings.

Related: [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] · [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] · [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/07-BOM and Cost Analysis]] · [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/04-SiC Device Thermal Parameters]]

---

## 1. Microchip SiC Portfolio Overview

Microchip entered the SiC market through its acquisition of Microsemi, which had established SiC wafer fabrication and device technology. The portfolio now spans discrete devices, bare die, and power modules targeting industrial, automotive, and energy applications.

### Product Lines

- **Discrete MOSFETs (MSC series):** Individual SiC MOSFETs in standard packages. Part numbers follow the convention `MSCxxxSMAyyyB` where `xxx` is Rdson in mΩ and `yyy` is voltage class.
- **SiC Schottky Diodes:** Standalone barrier diodes for rectification and freewheeling, available in 650V through 1700V ratings.
- **Power Modules (MSCSM series):** Multi-chip modules integrating MOSFETs and diodes into application-specific topologies (half-bridge, full-bridge, Vienna rectifier, three-phase inverter).

### Voltage Classes

| Class | Typical Applications |
|-------|---------------------|
| 700V | Single-phase PFC, low-voltage DC-DC |
| 1200V | Three-phase PFC, EV charging, solar inverters |
| 1700V | Medium-voltage drives, traction |

### Package Options

| Package | Type | Typical Use |
|---------|------|-------------|
| TO-247-4 | Through-hole, 4-pin (Kelvin source) | Discrete prototyping, low-volume |
| TO-263-7 (D2PAK-7) | Surface-mount, 7-pin | Production DAB bridges, high-density PCB |
| SOT-227 | Bolt-down | High-current discrete mounting |
| 62mm standard module | Baseplate module | PFC stages, inverter bridges |

The 62mm module platform is particularly relevant for this project as it provides a single-package solution for the entire Vienna rectifier PFC stage.

---

## 2. PFC Stage: MSCSM120VR1M16CTPAG (Selected)

The PFC stage uses a **triple Vienna rectifier topology** implemented in a single 62mm power module. This is the centerpiece of the Microchip migration strategy.

### Key Parameters

| Parameter | Value |
|-----------|-------|
| Part Number | MSCSM120VR1M16CTPAG |
| Topology | Triple Vienna rectifier (3-phase) |
| VDS | 1200V |
| ID (continuous, Tc = 25°C) | 171A |
| Rdson (typical, per switch position) | 16 mΩ |
| Internal devices | 6× SiC MOSFETs + 12× SiC Schottky diodes |
| Package | 62mm standard module |
| Rth_jc (per MOSFET) | ~0.15 °C/W |
| Rth_jc (per diode) | ~0.3 °C/W |
| Gate charge Qg (per switch) | ~100 nC typical |
| Integrated thermistor | NTC (pins available) |
| Tj_max | 175°C |

### Internal Architecture

The module contains a complete three-phase Vienna rectifier:

- **6 SiC MOSFETs** arranged as the bidirectional switch pairs (2 per phase, back-to-back)
- **12 SiC Schottky diodes** forming the outer bridge rectifier (4 per phase: 2 high-side, 2 low-side)
- **NTC thermistor** bonded to the substrate for real-time temperature monitoring

Each phase leg has two gate drive inputs (one per MOSFET in the bidirectional pair), requiring **6 isolated gate drive channels** total for the PFC stage.

### Selection Rationale

1. **Component consolidation:** A single module replaces 18 discrete devices (6 MOSFETs + 12 diodes), dramatically reducing assembly complexity and PCB area.
2. **Matched characteristics:** All SiC die within the module are from the same wafer lot, ensuring matched Rdson, Vth, and thermal properties — critical for current sharing in the Vienna topology.
3. **Proven reference design:** Microchip provides the MSCSICPFC/REF5 reference design based on this exact module. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/PFC/10-Microchip Vienna PFC Reference Design]].
4. **Thermal performance:** The 62mm baseplate provides excellent thermal spreading and a well-characterized interface to standard heatsink profiles.
5. **1200V headroom:** Moving from 650V (ST design) to 1200V devices provides substantial voltage margin for the 530 VAC input (peak ~750V) plus transients.

---

## 3. DC-DC Primary Bridge: MSC025SMA120B4 (Selected — Polymorphic)

> [!important] Rev 0.8 Update
> The DC-DC stage migrated from a 3-phase interleaved DAB (24× MSC080SMA120B) to the Microchip Polymorphic 30 kW reference design (DS00005741A). The primary bridge now uses 4× MSC025SMA120B4 low-Rds(on) MOSFETs. The secondary uses passive SiC Schottky diode rectification. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] for the trade study.

### Key Parameters

| Parameter | Value |
|-----------|-------|
| Part Number | MSC025SMA120B4 |
| VDS | 1200V |
| Rdson (typical) | 25 mΩ |
| ID (continuous, Tc = 25°C) | 103A |
| Qg (total) | ~180 nC |
| Coss (at 800V) | ~400 pF |
| Rth_jc | ~0.3 °C/W |
| Tj_max | 175°C |
| Package | TO-263-7 (D2PAK-7) |
| Body diode VF | ~3.5V (SiC intrinsic) |

### Device Count

- **4 MOSFETs** total (single full-bridge primary)

### Current Analysis

At 30 kW with a nominal DC link voltage of 700V (PFC bus):

$$I_{RMS,primary} \approx \frac{P}{V_{DC}} = \frac{30\,000}{700} \approx 43\,\text{A RMS}$$

This is well within the 103A continuous rating, providing substantial margin for transient loading and thermal derating. The low 25 mΩ Rds(on) keeps conduction loss manageable: P_cond = 43² × 0.025 = ~46 W total across 4 devices.

### Package Considerations

The TO-263-7 (D2PAK-7) is a surface-mount package with a Kelvin source pin, enabling:

- Automated assembly (reflow soldering)
- Compact PCB layout with short gate loops
- Good thermal path through the exposed pad to PCB copper and heatsink

---

## 4. DC-DC Secondary Rectifier: SiC Schottky Diodes (Polymorphic)

The Polymorphic DC-DC uses **passive SiC Schottky diode rectification** on the secondary side. This is a deliberate design choice — the diode secondary eliminates 24 MOSFETs and 12 gate drivers from the former DAB design at the cost of unidirectional-only operation (V2G dropped from scope).

### Devices Used (per Microchip DS00005741A reference)

| Device | Function | Qty | VR | IF(avg) | Vf (typ) | Package |
|--------|----------|-----|-----|---------|-----------|---------|
| MSC050SDA120BCT | Main output rectifier (dual) | 2 | 1200V | 2×25A | ~1.4V | TO-247-3 |
| MSC010SDA120B | Snubber / clamp diode | 2 | 1200V | 10A | ~1.5V | TO-220-2 |

### Current Analysis

At 30 kW and 400V output (typical 400V-class EV):

$$I_{out} = \frac{30\,000}{400} = 75\,\text{A}$$

The dual-diode packages (MSC050SDA120BCT) share the rectified current. At 650V output (max):

$$I_{out} = \frac{30\,000}{650} \approx 46\,\text{A}$$

### Rectifier Losses

Diode conduction loss is dominated by forward voltage drop:
- At 75A output, 400V: P_diode ≈ 75 × 1.4 ≈ 105W (total secondary rectifier)
- At 46A output, 650V: P_diode ≈ 46 × 1.4 ≈ 65W

These losses are higher than active MOSFET rectification (~30-50W equivalent) but are an accepted trade-off for the cost/complexity reduction. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] §7 for efficiency comparison.

---

## 5. Device Comparison Table

| Parameter | MSCSM120VR1M16CTPAG | MSC025SMA120B4 | MSC050SDA120BCT | MSC010SDA120B |
|-----------|---------------------|----------------|-----------------|---------------|
| **Function** | PFC module | DC-DC primary bridge | DC-DC secondary rectifier (dual) | DC-DC clamp diode |
| **VDS / VR** | 1200V | 1200V | 1200V | 1200V |
| **Rdson / Vf** | 16 mΩ/pos | 25 mΩ | ~1.4V (Vf) | ~1.5V (Vf) |
| **ID / IF (cont.)** | 171A | 103A | 2×25A | 10A |
| **Qg** | ~100 nC | ~180 nC | — | — |
| **Coss** | — | ~400 pF | — | — |
| **Rth_jc** | ~0.15 °C/W | ~0.3 °C/W | ~0.8 °C/W | ~1.5 °C/W |
| **Tj_max** | 175°C | 175°C | 175°C | 175°C |
| **Package** | 62mm module | TO-263-7 | TO-247-3 | TO-220-2 |
| **Est. Price** | ~$80–120 | ~$40–60 | ~$15–25 | ~$5–8 |
| **Qty per PDU** | 1 | 4 | 2 | 2 |

> [!tip] Cost Estimate
> Total SiC semiconductor cost per PDU (Polymorphic DC-DC):
> - PFC module: ~$80–120
> - DC-DC primary (4× MSC025SMA120B4): ~$160–240
> - DC-DC secondary diodes (2× MSC050SDA120BCT + 2× MSC010SDA120B): ~$40–66
> - **Total: ~$280–426**

See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/07-BOM and Cost Analysis]] for full system-level costing.

---

## 6. Comparison with Previous ST Devices

The table below summarizes the migration from the ST-based design to the Microchip-based design:

| Parameter | Old (ST) | New (Microchip) |
|-----------|----------|-----------------|
| **PFC switches** | 6× SCTWA90N65G2V-4 (650V, 18 mΩ, HiP247) | MSCSM120VR1M16CTPAG module (1200V, 16 mΩ/pos) |
| **PFC diodes** | 12× STPSC40H12C (1200V, TO-247) | Integrated in module |
| **DC-DC primary** | 6× SCTW100N120G2AG (1200V, 30 mΩ, HiP247) | 4× MSC025SMA120B4 (1200V, 25 mΩ, TO-263-7) |
| **DC-DC secondary** | 9× SiC Schottky diodes (passive rectification) | 2× MSC050SDA120BCT + 2× MSC010SDA120B (passive SiC Schottky) |
| **Gate drivers** | 6× STGAP2SiC | ~10× isolated drivers (6 PFC + 4 DC-DC primary) |
| **PFC device count** | 18 discrete (6 MOSFET + 12 diode) | 1 module |
| **Total discrete SiC** | 33 devices | 1 module + 4 MOSFETs + 4 diodes |
| **Voltage margin (PFC)** | 650V (marginal at 530 VAC input) | 1200V (substantial margin) |
| **DC-DC rectification** | Passive (Schottky) | Active (synchronous) |

### Key Migration Benefits

1. **Reduced PFC complexity:** 18 discrete devices replaced by one module with matched die
2. **Higher PFC voltage margin:** 1200V vs. 650V eliminates concerns about input surge survival
3. **Drastically fewer DC-DC devices:** 4 MOSFETs + 4 diodes (Polymorphic) vs. 6 MOSFETs + 9 diodes (ST design) or 24 MOSFETs (DAB design)
4. **Single SiC vendor:** Simplified qualification, procurement, and failure analysis
5. **Surface-mount primary:** TO-263-7 enables automated assembly vs. through-hole HiP247

### Migration Trade-offs

1. **Passive secondary rectification:** SiC Schottky diodes have higher conduction loss (~1.4V Vf) than active MOSFET rectification — accepted trade-off for simplicity and cost
2. **No bidirectional capability:** Diode secondary precludes V2G — dropped from product scope (Rev 0.8)
3. **650V output ceiling:** Cannot serve 800V-class EVs — output spec narrowed to 150–650V

---

## 7. Gate Driver Selection

The all-SiC active topology requires a significant number of isolated gate drive channels.

### Channel Count

| Stage | Channels Required | Notes |
|-------|-------------------|-------|
| PFC module | 6 | 2 per phase (bidirectional switch pair) |
| DC-DC primary (Polymorphic) | 4 | 1 per MOSFET in full-bridge |
| DC-DC secondary | 0 | Passive diode rectification — no gate drive needed |
| **Total** | **10** | Using dual-channel ICs: ~5 driver ICs |

### Key Gate Driver Requirements

| Requirement | Specification | Rationale |
|-------------|---------------|-----------|
| Isolation voltage | ≥2.5 kVRMS (working), ≥5 kV (surge) | Safety isolation between control and power |
| dv/dt immunity | >100 V/ns | SiC switching transients can exceed 50 V/ns |
| UVLO (under-voltage lockout) | Active-low, threshold ~15V | Prevent partial gate drive (shoot-through risk) |
| DESAT detection | Integrated preferred | Fast short-circuit protection (<2 μs response) |
| Soft turn-off | Integrated | Controlled shutdown on fault to limit dV/dt |
| Miller clamp | Active low-impedance clamp | Prevent parasitic turn-on from dV/dt coupling |
| Propagation delay matching | <50 ns channel-to-channel | Critical for DAB phase-shift control accuracy |

### Candidate Drivers

Evaluation of gate driver ICs is ongoing. Candidates should be compatible with the Microchip SiC gate voltage requirements (typically +18V/−3V or +20V/0V). The PFC module datasheet specifies recommended gate voltages for the MSCSM120VR1M16CTPAG.

> [!note] Gate Driver Note
> A dedicated gate driver selection note will follow once the DAB device choice (MSC080SMA120B vs. MSC040SMA120B) is finalized, as the gate charge and drive current requirements differ.

---

## 8. Thermal Considerations

### PFC Module Thermal Path

The MSCSM120VR1M16CTPAG module has a copper baseplate designed for direct mounting to a heatsink with thermal interface material (TIM).

- **Rth_jc (MOSFET):** ~0.15 °C/W — excellent junction-to-case thermal resistance
- **Rth_jc (diode):** ~0.3 °C/W
- **Baseplate area:** ~62 mm × 110 mm — large thermal spreading area
- **Mounting:** M5 bolt-down with specified torque

At full-load PFC losses of ~200–300W (estimated), the junction-to-case temperature rise is manageable with forced-air cooling. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] for detailed calculations.

### DAB Discrete Device Thermal Path

The TO-263-7 package requires careful PCB thermal design:

- **Exposed pad area:** ~10 mm × 8 mm — must be soldered to a large copper pour
- **Thermal vias:** Array of filled vias under the pad connecting to internal/bottom copper layers
- **Heatsink attachment:** Bottom-side heatsink or insulated metal substrate (IMS) PCB section
- **Rth_jc:** 0.5–0.7 °C/W (device) + PCB-to-heatsink path adds ~1–3 °C/W

### Total Loss Budget

| Stage | Estimated Losses | Notes |
|-------|-----------------|-------|
| PFC (conduction + switching) | 200–350W | Depends on input voltage and load |
| DC-DC primary (4× MSC025SMA120B4) | 80–150W | Low Rds(on) reduces conduction loss; partial ZVS |
| DC-DC secondary (SiC Schottky diodes) | 65–105W | Dominated by Vf × I_out |
| Gate drive + auxiliary | 15–30W | Fewer gate channels (10 vs 30) |
| **Total semiconductor losses** | **~360–635W** | At 30 kW full load |

> [!warning] Thermal Design Priority
> The total semiconductor loss of ~360–635W at full load (significantly reduced from the former DAB design's 520–950W) requires forced-air cooling with a properly sized heatsink assembly. The thermal design must ensure all junctions remain below 150°C (25°C margin from Tj_max = 175°C) at maximum ambient temperature of 55°C. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/04-SiC Device Thermal Parameters]] for device-level thermal modeling data.

### Derating Strategy

- **Above 55°C ambient:** Linear power derating per IEC 61851-23 guidelines
- **Junction temperature limit for derating onset:** 150°C (firmware-controlled via NTC and board thermistors)
- **Emergency shutdown:** 165°C junction estimate triggers immediate soft-stop

---

## References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/PFC/10-Microchip Vienna PFC Reference Design]] — MSCSICPFC/REF5 application note and schematic
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/08-Microchip DAB Reference Design]] — DAB converter reference with Microchip SiC
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] — Topology trade study and selection rationale
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] — System-level thermal analysis
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/07-BOM and Cost Analysis]] — Cost roll-up and sourcing strategy
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/04-SiC Device Thermal Parameters]] — Detailed Rth characterization data

---

## Revision History

| Date | Rev | Author | Changes |
|------|-----|--------|---------|
| 2026-02-23 | 1.0 | MP | Initial device selection: MSCSM120VR1M16CTPAG (PFC), MSC080SMA120B / MSC040SMA120B (DAB) |
| 2026-03-12 | 2.0 | MP | Rev 0.8: Replace DAB devices with Polymorphic DC-DC (4× MSC025SMA120B4 + SiC Schottky diodes) |
