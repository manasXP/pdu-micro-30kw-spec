---
tags: [pdu, PFC, Vienna, Microchip, SiC, reference-design, MSCSICPFC]
created: 2026-02-23
aliases: [MSCSICPFC/REF5, Microchip 30kW Vienna PFC, Microchip Vienna PFC Reference Design]
---

# Microchip Vienna PFC Reference Design

This note documents the Microchip MSCSICPFC/REF5 30 kW Vienna PFC reference design and the MSCSM120VR1M16CTPAG triple Vienna rectifier module. These are the primary hardware references for the PDU-Micro PFC stage migration to a Microchip-based platform.

See also: [[05-Commercial Reference Designs Survey]], [[01-3-Phase PFC Topology Selection]], [[01-Topology Selection]]

---

## 1. MSCSICPFC/REF5 Reference Design Summary

The **MSCSICPFC/REF5** is Microchip's 30 kW three-phase Vienna PFC reference design targeting EV charging, telecom rectifiers, and industrial power supplies. It demonstrates a complete power stage and digital control implementation using Microchip's SiC power modules and dsPIC dual-core DSC.

### Key Specifications

| Parameter | Value |
|-----------|-------|
| Topology | 3-phase Vienna rectifier (T-type, bidirectional switch) |
| Rated Power | 30 kW continuous |
| Input Voltage | 3-phase 380--480 VAC (line-to-line), 50/60 Hz |
| Output Voltage | ~800 VDC bus (split-rail with neutral point) |
| Peak Efficiency | 98.6% at nominal load |
| Switching Frequency | 140 kHz per phase |
| Power Factor | >0.99 across load range |
| Input Current THD | <5% at rated load |
| Controller | dsPIC33CH512MP506 (dual-core, 200 MHz primary / 100 MHz secondary) |
| Power Module | MSCSM120VR1M16CTPAG (triple Vienna SiC module) |
| Cooling | Forced-air heatsink (reference design includes thermal solution) |
| Bus Capacitors | Split DC bus with neutral-point-connected capacitor bank |

### Design Highlights

- **Single power module** replaces 18 discrete SiC packages (6 MOSFETs + 12 diodes), dramatically simplifying the power stage BOM and layout.
- **140 kHz switching frequency** is enabled by SiC's low switching losses; this reduces boost inductor size and improves transient response compared to typical 60--80 kHz Si IGBT designs.
- **Dual-core dsPIC33CH** dedicates the secondary core entirely to the high-speed current control loop while the primary core handles supervisory tasks, communications, and housekeeping.
- The reference design includes full schematics, BOM, Gerber files, firmware source, and a detailed application note (DS50002952).

### Block Diagram (Functional)

```
3-Phase AC ──► EMI Filter ──► Vienna Rectifier Module ──► DC Bus (~800V)
  Input          (CM+DM)      MSCSM120VR1M16CTPAG          Split-rail
  380-480V                     6x SiC MOSFET                 with NP
                               12x SiC Diode
                                    │
                              Gate Drivers (6ch)
                                    │
                              dsPIC33CH512MP506
                              (dq-frame control,
                               SVM, protection)
```

---

## 2. MSCSM120VR1M16CTPAG Triple Vienna Module

The **MSCSM120VR1M16CTPAG** is a single-package SiC power module that integrates the complete Vienna rectifier power stage for all three phases. This is the core power component in the MSCSICPFC/REF5 reference design.

### Module Architecture

The module contains, per phase:
- **2x SiC MOSFETs** in a bidirectional switch configuration (common-source, anti-series)
- **4x SiC Schottky barrier diodes** forming the rectifier bridge

Total silicon: **6 SiC MOSFETs + 12 SiC Schottky diodes** in one package.

### Electrical Specifications

| Parameter | Symbol | Value | Conditions |
|-----------|--------|-------|------------|
| Drain-Source Voltage | V_DS | 1200 V | -- |
| Continuous Drain Current | I_D | 171 A | T_c = 25 deg C |
| Continuous Drain Current | I_D | 120 A | T_c = 100 deg C |
| On-Resistance (per switch) | R_DS(on) | ~16 mOhm | T_j = 25 deg C |
| On-Resistance (per switch) | R_DS(on) | ~22 mOhm | T_j = 150 deg C |
| Diode Forward Voltage | V_F | ~1.5 V | I_F = 50 A, T_j = 25 deg C |
| Max Junction Temperature | T_j(max) | 175 deg C | -- |
| Integrated Thermistor | NTC | Yes | For thermal monitoring |

### Thermal Specifications

| Parameter | Symbol | Value | Notes |
|-----------|--------|-------|-------|
| Thermal Resistance (junction-case, per switch) | R_th(j-c) | ~0.15 deg C/W | Per MOSFET position |
| Thermal Resistance (junction-case, per diode) | R_th(j-c) | ~0.35 deg C/W | Per diode position |
| Package Thermal Interface | -- | Baseplate | Standard 62 mm footprint |

### Package and Mechanical

| Parameter | Value |
|-----------|-------|
| Package | 62 mm standard half-bridge footprint (industry standard) |
| Mounting | M5 screw-mount baseplate |
| Signal Pins | Spring-contact or solder pins for gate/source/NTC |
| Weight | ~120 g (typical for 62 mm modules) |
| Creepage/Clearance | Designed for 1200 V class insulation |

### Advantages of the Integrated Module

1. **Matched SiC devices** -- All MOSFETs and diodes are binned and matched at the factory, ensuring uniform current sharing across phases without manual selection.
2. **Minimized parasitic inductance** -- Internal bus bars and wire bonds are optimized; stray inductance in the commutation loop is typically 10--15 nH vs 30--50 nH for discrete layouts.
3. **Single thermal interface** -- One baseplate contact to the heatsink instead of 18 discrete thermal pads, simplifying thermal interface material (TIM) application and mechanical clamping.
4. **Reduced gate drive routing** -- Six gate-source pairs emerge from a single connector/pin row rather than being scattered across the PCB, shortening gate drive traces and reducing susceptibility to dV/dt-induced spurious turn-on.
5. **Proven reliability** -- Module-level qualification (temperature cycling, power cycling, humidity) provides a higher confidence level than a custom discrete assembly.

---

## 3. Module vs Discrete Component Comparison

A key design decision for the PDU-Micro PFC stage is whether to use the integrated MSCSM120VR1M16CTPAG module or build the Vienna rectifier from discrete SiC devices (e.g., MSC015SMA070B or similar TO-263-7 / TO-247 packages).

### Head-to-Head Comparison

| Criterion | MSCSM120VR1M16CTPAG Module | Discrete Build (e.g., MSC015SMA070B) |
|-----------|---------------------------|---------------------------------------|
| **Package count** | 1 module | 6 MOSFETs + 12 diodes = 18 packages |
| **R_DS(on)** | ~16 mOhm per switch (matched) | 70 mOhm per device; parallel 4x for ~17.5 mOhm equivalent |
| **Voltage rating** | 1200 V | 1200 V |
| **Current rating** | 171 A continuous (module) | Depends on paralleling; 4x MSC015SMA070B gives ~120 A aggregate |
| **Parasitic inductance** | 10--15 nH (commutation loop) | 30--50 nH (PCB layout dependent) |
| **Thermal interface** | Single baseplate, R_th(j-c) ~0.15 deg C/W | 18 individual thermal pads; aggregate R_th depends on PCB/heatsink design |
| **Gate drive complexity** | 6 channels, short routed traces | 6 channels (same count, but each drives paralleled FETs; requires matched gate resistors and Kelvin source connections) |
| **PCB area** | ~62 mm x 35 mm module footprint + keepout | Estimated 150--200 cm^2 for 18 discrete packages with isolation spacing |
| **BOM cost (30 kW)** | Higher unit cost (~$80--120 per module, qty 1k) | Lower component cost (~$3--5 per MOSFET x 6 + diodes), but higher assembly cost |
| **Supply chain** | Single source (Microchip) | Multiple sources possible (Infineon, Wolfspeed, ROHM, ST as alternates) |
| **Design risk** | Low -- proven in reference design | Medium -- requires custom layout validation, thermal simulation, EMI tuning |
| **Time-to-market** | Faster -- reference design assets available | Slower -- full custom power stage design required |

### Module Advantages (Detailed)

- **Matched devices:** Factory-binned V_th and R_DS(on) ensure symmetric current sharing across phases without derating or manual selection.
- **Lower parasitics:** Internal substrate layout is optimized for minimal commutation loop inductance, which directly reduces voltage overshoot and switching losses at 140 kHz.
- **Single thermal interface:** Applying TIM to one flat baseplate is mechanically simpler and more repeatable than clamping 18 discrete packages. Thermal resistance from junction to heatsink is well characterized.
- **Simplified gate drive PCB:** Gate and Kelvin-source pins are co-located on the module connector, allowing short, symmetric gate drive traces. Discrete designs require careful PCB routing to avoid ground bounce in paralleled FETs.
- **Reference design support:** Microchip provides complete design files (schematic, layout, firmware, test report) for the MSCSICPFC/REF5, dramatically reducing NRE for the first prototype.
- **EMI benefits:** Lower parasitic inductance and controlled package geometry reduce high-frequency ringing, simplifying EMI filter design to meet EN 61000-6-3/4.

### Module Disadvantages

- **Single-source risk:** The MSCSM120VR1M16CTPAG is only available from Microchip. A supply disruption would require a complete power stage redesign. Mitigation: maintain a discrete fallback design at schematic level.
- **Higher unit cost:** The module carries a cost premium over equivalent discrete silicon. At production volumes (>5k units), the discrete approach may yield a lower total BOM cost.
- **Less flexibility:** Device selection is fixed. If a future SiC generation offers better R_DS(on) or switching performance, upgrading requires a new module SKU from Microchip rather than a simple BOM swap.
- **Repair granularity:** A single failed die requires replacing the entire module; discrete builds allow individual device replacement (though in practice, module-level replacement is faster in field service).

### Decision Rationale

> [!tip] Design Decision
> The **MSCSM120VR1M16CTPAG module** is selected for the PDU-Micro PFC stage based on:
> 1. **Faster time-to-market** -- Reference design assets (schematics, firmware, test data) accelerate the prototype schedule by an estimated 8--12 weeks.
> 2. **Proven thermal and EMI performance** -- The reference design has been validated at 30 kW, 140 kHz, reducing design risk in the most critical power stage.
> 3. **Reduced PCB complexity** -- Single module footprint vs 18 discrete packages simplifies layout, improves yield, and reduces assembly cost.
> 4. **Thermal superiority** -- Lower R_th(j-c) and single baseplate interface improve thermal margin at the 55 deg C ambient derating point specified in [[__init]].
>
> The single-source risk is accepted for the initial product generation, with a discrete fallback documented at schematic level for future cost-reduction or second-source efforts.

See also: [[03-Microchip SiC Device Selection]]

---

## 4. Control Strategy from Reference Design

The MSCSICPFC/REF5 implements a digital control strategy on the **dsPIC33CH512MP506** dual-core DSC. The control architecture is directly applicable to the PDU-Micro with adaptation to the STM32G474RE target (or potential migration to dsPIC33CH -- see [[06-dsPIC33CH Controller Architecture]]).

### Control Architecture Overview

```
         ┌─────────────────────────────────────────────────┐
         │              Outer Loop (Voltage)               │
         │   V_dc_ref ──► PI ──► I_d_ref                   │
         │              (bandwidth ~20 Hz)                 │
         └────────────────────┬────────────────────────────┘
                              │
         ┌────────────────────▼────────────────────────────┐
         │            Inner Loop (Current, dq-frame)       │
         │                                                 │
         │   I_d_ref ──► PI ──► V_d_cmd ──┐                │
         │                                  ├──► Inverse   │
         │   I_q_ref ──► PI ──► V_q_cmd ──┘    Park/Clarke │
         │   (=0)        (bandwidth ~2 kHz)     ──► SVM    │
         │                                          ──► PWM│
         └─────────────────────────────────────────────────┘
                              │
         ┌────────────────────▼────────────────────────────┐
         │         Neutral Point Voltage Balancing         │
         │   V_np_error ──► PI ──► duty cycle offset       │
         │              (per-phase NP injection)           │
         └─────────────────────────────────────────────────┘
```

### dq-Frame Current Control

The Vienna rectifier is controlled using **synchronous (dq) reference frame** current regulation:

1. **Clarke transform** (abc to alpha-beta): Converts three-phase currents to a two-axis stationary frame.
2. **Park transform** (alpha-beta to dq): Rotates stationary frame to the synchronous frame aligned with the grid voltage vector. Requires a **PLL** (phase-locked loop) to track the grid angle theta.
3. **PI regulators** on d-axis and q-axis currents:
   - **d-axis (I_d):** Controls real power flow; reference set by the outer DC bus voltage loop.
   - **q-axis (I_q):** Set to zero for unity power factor operation.
4. **Inverse Park and Clarke transforms** convert dq voltage commands back to three-phase duty cycles.
5. **Space Vector Modulation (SVM):** Maps the voltage vector to Vienna rectifier switching states, accounting for the three switch states per phase (P, O, N) inherent to the Vienna topology.

### Outer Voltage Loop

- Regulates the total DC bus voltage (V_dc = V_P + V_N) to the ~800 V setpoint.
- Bandwidth is intentionally low (~20 Hz) to avoid interaction with the inner current loop (~2 kHz bandwidth) and to reject 2nd-harmonic ripple (100/120 Hz) from the rectified DC bus.
- Output of the voltage PI is the d-axis current reference (I_d_ref), which is rate-limited and clamped to prevent inrush during startup.

### Neutral Point Voltage Balancing

The Vienna rectifier's split DC bus requires active balancing of the neutral point (NP) voltage:

- Measures V_P and V_N independently.
- A dedicated PI controller generates a per-phase duty cycle offset injected into the SVM to redistribute charge between the upper and lower bus capacitors.
- This ensures V_P = V_N = V_dc/2, preventing capacitor overvoltage and reducing low-frequency output ripple.

### Phase-Locked Loop (PLL)

- Software PLL (SRF-PLL or DDSRF-PLL) tracks the grid voltage angle.
- Bandwidth ~30--50 Hz; provides theta for the Park/inverse-Park transforms.
- Must handle grid voltage imbalance and harmonic distortion per EN 50160.

### Performance Targets

| Parameter | Target | Notes |
|-----------|--------|-------|
| Power Factor | >0.99 | At loads >20% of rated |
| Input Current THD | <5% | At rated load, per IEC 61000-3-12 |
| Voltage Loop Bandwidth | ~20 Hz | Rejection of 2f ripple |
| Current Loop Bandwidth | ~2 kHz | ~1/70th of f_sw (140 kHz) |
| Transient Response | <5% overshoot | 50--100% load step |
| NP Voltage Imbalance | <2% of V_dc | Steady state |

### Relevance to PDU-Micro Firmware

The control strategy maps directly to the PDU-Micro firmware architecture:

| Reference Design (dsPIC33CH) | PDU-Micro (STM32G474RE) |
|-------------------------------|--------------------------|
| Secondary core: current loop ISR | HRTIM interrupt: current loop |
| Primary core: voltage loop, comms | Main loop: voltage loop, CAN, UART |
| dsPIC PWM module | HRTIM with Vienna-mode outputs |
| dsPIC ADC with DMA | ADC1/ADC2 with DMA, synchronized to HRTIM |

---

## 5. Efficiency Data

### Peak Efficiency

The MSCSICPFC/REF5 achieves **98.6% peak efficiency** at nominal input voltage (400 VAC) and rated load (30 kW). This is measured from AC input terminals to DC bus output, excluding auxiliary power consumption.

### Efficiency vs Load Characteristics

| Load (% of 30 kW) | Approximate Efficiency | Notes |
|--------------------|----------------------|-------|
| 10% (3 kW) | ~96.5% | Switching losses dominate |
| 25% (7.5 kW) | ~97.8% | |
| 50% (15 kW) | ~98.4% | |
| 75% (22.5 kW) | ~98.6% | Peak efficiency region |
| 100% (30 kW) | ~98.3% | Conduction losses increase |

> [!note]
> Efficiency values above are approximate based on typical SiC Vienna rectifier performance curves at 140 kHz. Refer to the official Microchip test report (DS50002952) for measured data at specific operating points.

### Loss Breakdown (Estimated at 30 kW, 400 VAC Input)

| Loss Component | Estimated Power (W) | % of Total Loss |
|----------------|---------------------|-----------------|
| MOSFET conduction (6x) | ~180 | 35% |
| MOSFET switching (6x) | ~120 | 23% |
| Diode conduction (12x) | ~130 | 25% |
| Boost inductor core + copper | ~50 | 10% |
| Gate drive + control | ~15 | 3% |
| Bus capacitor ESR | ~10 | 2% |
| PCB/interconnect | ~10 | 2% |
| **Total** | **~515** | **100%** |

This yields approximately 98.3% efficiency at full load, consistent with the reference design data.

### Comparison with Competing Reference Designs

| Parameter | Microchip MSCSICPFC/REF5 | ST STDES-30KWVRECT |
|-----------|--------------------------|---------------------|
| Topology | Vienna PFC | Vienna PFC |
| Power Rating | 30 kW | 30 kW |
| Peak Efficiency | 98.6% | >98.55% |
| Switching Frequency | 140 kHz | 70 kHz |
| Controller | dsPIC33CH512MP506 | STM32G474RE |
| Power Devices | SiC module (MSCSM120VR1M16CTPAG) | Discrete SiC (STPSC20H12C diodes + SCT070H120G3AG MOSFETs) |
| Gate Drivers | Microchip MCP14A0902 (or similar) | ST drivers (integrated in ref design) |
| Input Voltage | 380--480 VAC | 380--480 VAC |
| Output Voltage | ~800 VDC | ~800 VDC |
| BOM Complexity | Lower (single module) | Higher (discrete devices) |
| Documentation | Full design package + firmware | Full design package + firmware |

> [!tip] Key Takeaway
> Both designs achieve similar peak efficiency (within 0.05%), but the Microchip design operates at **2x the switching frequency** (140 kHz vs 70 kHz), enabling smaller magnetics. The ST design uses discrete SiC devices, offering multi-source flexibility at the cost of higher BOM complexity. The Microchip approach with the integrated SiC module is preferred for the PDU-Micro to reduce design risk and prototype timeline.

See also: [[05-Commercial Reference Designs Survey]] for the full comparison matrix across all evaluated reference designs.

---

## References

1. Microchip Technology, "3-Phase 30 kW Vienna PFC Reference Design," DS50002952B, 2024.
2. Microchip Technology, "MSCSM120VR1M16CTPAG Datasheet -- Triple Vienna SiC Module," 2024.
3. Microchip Technology, "dsPIC33CH512MP506 Family Data Sheet," DS70005371, 2023.
4. STMicroelectronics, "STDES-30KWVRECT -- 30kW Vienna Rectifier Reference Design," 2024.
5. IEC 61000-3-12:2011, "Limits for harmonic currents produced by equipment connected to public low-voltage systems."

---

## Revision History

| Date | Rev | Author | Changes |
|------|-----|--------|---------|
| 2026-02-23 | 0.1 | M. Pradhan / Claude | Initial creation -- reference design summary, module analysis, control strategy, efficiency comparison |
