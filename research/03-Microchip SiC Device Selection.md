---
tags: [pdu, SiC, Microchip, MOSFET, device-selection, thermal]
created: 2026-02-23
aliases: [Microchip SiC Selection, SiC Device Comparison, Microchip SiC Device Selection]
---

# Microchip SiC Device Selection

This note documents the SiC semiconductor device selection for the 30 kW PDU, migrating from the previous ST Microelectronics-based design to an all-Microchip SiC component set. The migration consolidates the supply chain under a single SiC vendor and takes advantage of Microchip's integrated power module offerings.

Related: [[01-Topology Selection]] · [[04-Thermal Budget]] · [[07-BOM and Cost Analysis]] · [[04-SiC Device Thermal Parameters]]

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
3. **Proven reference design:** Microchip provides the MSCSICPFC/REF5 reference design based on this exact module. See [[10-Microchip Vienna PFC Reference Design]].
4. **Thermal performance:** The 62mm baseplate provides excellent thermal spreading and a well-characterized interface to standard heatsink profiles.
5. **1200V headroom:** Moving from 650V (ST design) to 1200V devices provides substantial voltage margin for the 530 VAC input (peak ~750V) plus transients.

---

## 3. DAB Primary Bridge: MSC080SMA120B (Candidate)

The Dual Active Bridge (DAB) DC-DC converter uses three parallel phase-shifted full bridges. Each primary bridge requires 4 SiC MOSFETs.

### Key Parameters

| Parameter | Value |
|-----------|-------|
| Part Number | MSC080SMA120B |
| VDS | 1200V |
| Rdson (typical) | 80 mΩ |
| ID (continuous, Tc = 25°C) | 31A |
| Qg (total) | ~45 nC |
| Coss (at 800V) | ~100 pF |
| Rth_jc | ~0.7 °C/W |
| Tj_max | 175°C |
| Package | TO-263-7 (D2PAK-7) |
| Body diode VF | ~3.5V (SiC intrinsic) |

### Device Count

- 4 MOSFETs per full bridge × 3 phases = **12 primary-side MOSFETs**

### Current Analysis

At 10 kW per phase with a nominal DC link voltage of 800V:

$$I_{RMS,primary} \approx \frac{P_{phase}}{V_{DC}} = \frac{10\,000}{800} = 12.5\,\text{A RMS}$$

This is well within the 31A continuous rating, providing a comfortable margin for transient loading and thermal derating.

### Package Considerations

The TO-263-7 (D2PAK-7) is a surface-mount package with a Kelvin source pin, enabling:

- Automated assembly (reflow soldering)
- Compact PCB layout with short gate loops
- Good thermal path through the exposed pad to PCB copper and heatsink

### Alternative: MSC040SMA120B

For applications where conduction loss dominates (e.g., sustained full-load operation), the 40 mΩ variant offers half the conduction loss at the expense of higher gate charge and cost. See the comparison table in Section 5.

---

## 4. DAB Secondary Bridge: MSC080SMA120B or MSC040SMA120B

The secondary bridge performs active rectification, replacing the passive Schottky diode array from the previous ST-based design. This enables bidirectional power flow capability and reduces rectification losses.

### Device Count

- 4 MOSFETs per bridge × 3 phases = **12 secondary-side MOSFETs**
- **Total DAB MOSFETs:** 24 (12 primary + 12 secondary)

### Current Analysis by Operating Point

The secondary current depends on the transformer turns ratio and output voltage. For a turns ratio of n ≈ 1 (optimized for 800V:800V nominal operation):

| Output Voltage | Output Current (at 10 kW/phase) | Notes |
|----------------|----------------------------------|-------|
| 800V (nominal) | 12.5A | Similar to primary, MSC080SMA120B adequate |
| 500V | 20A | Within 31A rating with margin |
| 300V | 33.3A | Exceeds 31A — need MSC040SMA120B (52A) or derating |
| 150V (minimum) | 66.7A | Requires paralleling or MSC040SMA120B with derating |

### Design Decision

> [!warning] Low-Voltage Operating Point
> At the minimum output voltage of 150V, the secondary current per phase reaches ~67A, which significantly exceeds the ratings of a single TO-263-7 device. Options include:
> 1. **Use MSC040SMA120B** (52A rating) with 2 devices in parallel per switch position
> 2. **Limit continuous power at low voltages** (constant-current region of the CC/CV curve)
> 3. **Adjust turns ratio** to shift the current burden — but this penalizes high-voltage efficiency

For the baseline design, the secondary will use **MSC040SMA120B** to provide maximum current capability. Parallel devices may be added at the low-voltage extreme if the thermal budget allows. See [[04-Thermal Budget]] for detailed loss analysis.

---

## 5. Device Comparison Table

| Parameter | MSCSM120VR1M16CTPAG | MSC080SMA120B | MSC040SMA120B |
|-----------|---------------------|---------------|---------------|
| **Function** | PFC module | DAB bridge | DAB bridge (low-Rdson) |
| **VDS** | 1200V | 1200V | 1200V |
| **Rdson** | 16 mΩ/pos | 80 mΩ | 40 mΩ |
| **ID (cont.)** | 171A | 31A | 52A |
| **Qg** | ~100 nC | ~45 nC | ~90 nC |
| **Coss** | — | ~100 pF | ~200 pF |
| **Rth_jc** | ~0.15 °C/W | ~0.7 °C/W | ~0.5 °C/W |
| **Tj_max** | 175°C | 175°C | 175°C |
| **Package** | 62mm module | TO-263-7 | TO-263-7 |
| **Est. Price** | ~$80–120 | ~$8–12 | ~$15–25 |
| **Qty per PDU** | 1 | 12 (if used) | 12–24 (if used) |

> [!tip] Cost Estimate
> Total SiC semiconductor cost per PDU:
> - PFC module: ~$80–120
> - DAB (24× MSC080SMA120B): ~$192–288
> - DAB (24× MSC040SMA120B): ~$360–600
> - **Total range: ~$272–720** depending on DAB device selection

See [[07-BOM and Cost Analysis]] for full system-level costing.

---

## 6. Comparison with Previous ST Devices

The table below summarizes the migration from the ST-based design to the Microchip-based design:

| Parameter | Old (ST) | New (Microchip) |
|-----------|----------|-----------------|
| **PFC switches** | 6× SCTWA90N65G2V-4 (650V, 18 mΩ, HiP247) | MSCSM120VR1M16CTPAG module (1200V, 16 mΩ/pos) |
| **PFC diodes** | 12× STPSC40H12C (1200V, TO-247) | Integrated in module |
| **DC-DC primary** | 6× SCTW100N120G2AG (1200V, 30 mΩ, HiP247) | 12× MSC080SMA120B (1200V, 80 mΩ, TO-263-7) |
| **DC-DC secondary** | 9× SiC Schottky diodes (passive rectification) | 12× MSC080SMA120B (active rectification) |
| **Gate drivers** | 6× STGAP2SiC | ~15× isolated drivers (TBD) |
| **PFC device count** | 18 discrete (6 MOSFET + 12 diode) | 1 module |
| **Total discrete SiC** | 33 devices | 1 module + 24 discrete MOSFETs |
| **Voltage margin (PFC)** | 650V (marginal at 530 VAC input) | 1200V (substantial margin) |
| **DC-DC rectification** | Passive (Schottky) | Active (synchronous) |

### Key Migration Benefits

1. **Reduced PFC complexity:** 18 discrete devices replaced by one module with matched die
2. **Higher PFC voltage margin:** 1200V vs. 650V eliminates concerns about input surge survival
3. **Active secondary rectification:** Synchronous rectification on the DAB secondary reduces losses by ~0.5–1% at full load compared to Schottky diodes
4. **Single SiC vendor:** Simplified qualification, procurement, and failure analysis
5. **Surface-mount DAB:** TO-263-7 enables automated assembly vs. through-hole HiP247

### Migration Trade-offs

1. **Higher DAB Rdson:** MSC080SMA120B (80 mΩ) vs. SCTW100N120G2AG (30 mΩ) — mitigated by lower switching losses in the DAB topology and option to use MSC040SMA120B
2. **More DAB devices:** 24 MOSFETs vs. 6 + 9 diodes — but active rectification improves efficiency
3. **Gate driver count increase:** More isolated channels needed for the active secondary bridge

---

## 7. Gate Driver Selection

The all-SiC active topology requires a significant number of isolated gate drive channels.

### Channel Count

| Stage | Channels Required | Notes |
|-------|-------------------|-------|
| PFC module | 6 | 2 per phase (bidirectional switch pair) |
| DAB primary | 12 | 4 per phase × 3 phases |
| DAB secondary | 12 | 4 per phase × 3 phases |
| **Total** | **30** | Using dual-channel ICs: ~15 driver ICs |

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

At full-load PFC losses of ~200–300W (estimated), the junction-to-case temperature rise is manageable with forced-air cooling. See [[04-Thermal Budget]] for detailed calculations.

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
| DAB primary (conduction + switching) | 150–250W | ZVS reduces switching losses |
| DAB secondary (conduction) | 150–300W | Dominated by conduction at low Vout |
| Gate drive + auxiliary | 20–50W | |
| **Total semiconductor losses** | **~520–950W** | At 30 kW full load |

> [!warning] Thermal Design Priority
> The total semiconductor loss of 600–900W at full load requires a robust cooling solution. Forced-air cooling with a properly sized heatsink assembly is mandatory. The thermal design must ensure all junctions remain below 150°C (25°C margin from Tj_max = 175°C) at maximum ambient temperature of 55°C. See [[04-SiC Device Thermal Parameters]] for device-level thermal modeling data.

### Derating Strategy

- **Above 55°C ambient:** Linear power derating per IEC 61851-23 guidelines
- **Junction temperature limit for derating onset:** 150°C (firmware-controlled via NTC and board thermistors)
- **Emergency shutdown:** 165°C junction estimate triggers immediate soft-stop

---

## References

- [[10-Microchip Vienna PFC Reference Design]] — MSCSICPFC/REF5 application note and schematic
- [[08-Microchip DAB Reference Design]] — DAB converter reference with Microchip SiC
- [[01-Topology Selection]] — Topology trade study and selection rationale
- [[04-Thermal Budget]] — System-level thermal analysis
- [[07-BOM and Cost Analysis]] — Cost roll-up and sourcing strategy
- [[04-SiC Device Thermal Parameters]] — Detailed Rth characterization data

---

## Revision History

| Date | Rev | Author | Changes |
|------|-----|--------|---------|
| 2026-02-23 | 1.0 | MP | Initial device selection: MSCSM120VR1M16CTPAG (PFC), MSC080SMA120B / MSC040SMA120B (DAB) |
