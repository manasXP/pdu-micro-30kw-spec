---
tags: [pdu, DAB, dc-dc, Microchip, SiC, reference-design, phase-shift]
created: 2026-02-23
updated: 2026-04-22
aliases: [Microchip 11kW DAB, DS70005603, dsPIC33CK DAB Demo, Microchip DAB Reference Design]
status: active (un-archived Rev 1.0)
---

# Microchip 11 kW Dual Active Bridge Reference Design (DS70005603)

> [!success] Re-activated — Rev 1.0 (2026-04-22)
> This document was deprecated in Rev 0.8 alongside the 3-phase interleaved DAB topology. **Rev 1.0** re-adopts DAB as three per-leg copies of this reference (DS70005603A, 2025 update). This note provides supporting context; the authoritative per-leg reference anchor is [[17-Microchip 11kW DAB Reference Design]] (which uses the more-recent DS70005603A 2025 update). Content below remains informative about DAB operating principles and Microchip's platform.

See also: [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/02-DC-DC Topology Trade Study]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/05-Commercial Reference Designs Survey]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/DAB/03-DAB Power Transfer Analysis]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/03-Microchip SiC Device Selection]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/06-dsPIC33CH Controller Architecture]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/09-Microchip DAB Firmware Reference]]

> [!info] Context
> Microchip Technology's 11 kW DAB demonstration board (DS70005603) is a reference platform for an isolated, bidirectional DC-DC converter based on the Dual Active Bridge topology. This note evaluates the design and analyzes its applicability to the PDU project's 30 kW DC-DC stage using a 3-phase interleaved DAB architecture (3 x 10 kW).

---

## 1. Reference Design Overview

| Parameter | Value |
|---|---|
| **Document Number** | DS70005603 |
| **Topology** | Dual Active Bridge (DAB), isolated bidirectional |
| **Rated Power** | 11 kW |
| **Controller** | dsPIC33CK256MP506 (single-core, 100 MIPS, 16-bit DSC) |
| **Switching Frequency** | 65-300 kHz (typical operating range 100-200 kHz for this power class) |
| **Primary Bridge** | 4 SiC MOSFETs, 1200 V class |
| **Secondary Bridge** | 4 SiC MOSFETs, 1200 V class |
| **Total Active Switches** | 8 SiC MOSFETs |
| **DC Bus Input** | 800 VDC nominal |
| **Output** | Adjustable DC, bidirectional power flow capable |
| **Modulation** | Phase-shift modulation (SPS baseline) |
| **Isolation** | High-frequency transformer with series inductance |

### 1.1 Design Philosophy

The DS70005603 demonstration board serves as a building block for higher-power systems. Rather than providing a monolithic 30 kW converter, Microchip's approach is to validate a single 11 kW phase that can be replicated and interleaved. Key design choices include:

- **dsPIC33CK controller** -- Microchip's 16-bit digital signal controller with high-resolution PWM (250 ps edge placement), suitable for phase-shift control with fine granularity.
- **SiC MOSFETs on both bridges** -- enables bidirectional power flow without any hardware topology change; power direction is controlled purely by the sign of the phase-shift angle.
- **Flexible frequency range** -- the 65-300 kHz capability allows the designer to trade off magnetics size (higher frequency = smaller transformer) against switching losses and EMI.
- **No resonant capacitor** -- unlike LLC or CLLC topologies, the DAB uses only a series inductor for power transfer. This eliminates the need for precision high-voltage capacitor banks and simplifies the resonant tank design.

### 1.2 Block Diagram

The power stage consists of:

```
                  Series L        HF Transformer
 800 VDC ──┤ H-Bridge 1 ├──[Lext]──┤ n:1 ├──┤ H-Bridge 2 ├── Vout DC
            (Primary)        +Llk            (Secondary)
            4× SiC FETs                     4× SiC FETs
```

- **H-Bridge 1 (Primary):** Generates a square-wave voltage V1 at the switching frequency.
- **H-Bridge 2 (Secondary):** Generates a second square wave V2, phase-shifted by angle phi relative to V1.
- **Series inductance L:** The sum of the external inductor Lext and the transformer leakage inductance Llk. This is the sole energy transfer element.
- **HF Transformer:** Provides galvanic isolation and voltage scaling (turns ratio n).
- **DC blocking capacitor:** A small series capacitor prevents any DC bias from saturating the transformer core (not a resonant element -- its impedance at fs is negligible).

---

## 2. DAB Topology Operating Principle

### 2.1 Fundamental Operation

The Dual Active Bridge is conceptually the simplest isolated bidirectional DC-DC topology. Two full H-bridges are coupled through a high-frequency transformer with a series inductor. Each bridge applies a square-wave voltage to its side of the transformer at the same switching frequency fs. The phase angle phi between the two square waves determines the magnitude and direction of power flow.

**Power transfer mechanism:**

1. H-Bridge 1 applies +V1 or -V1 to the primary winding (square wave at fs).
2. H-Bridge 2 applies +V2 or -V2 to the secondary winding, shifted by angle phi.
3. The voltage difference across the series inductance L (referred to one side) drives a current.
4. The integral of this current over one switching period determines the net power transferred.

### 2.2 Power Transfer Equation

Under single-phase-shift (SPS) modulation, the average power transferred is:

$$P = \frac{n \cdot V_1 \cdot V_2 \cdot \varphi \cdot (\pi - |\varphi|)}{2\pi^2 \cdot f_s \cdot L}$$

Where:
- **n** = transformer turns ratio (N_primary / N_secondary)
- **V1** = primary-side DC bus voltage [V]
- **V2** = secondary-side DC voltage [V]
- **phi** = phase-shift angle between bridges [rad], range [-pi/2, +pi/2]
- **fs** = switching frequency [Hz]
- **L** = total series inductance referred to primary [H]

**Key observations:**
- At **phi = 0**, no net power is transferred -- the two square waves are in phase and the voltage across L averages to zero over each half-cycle.
- At **phi = pi/2** (90 degrees), power transfer is maximized.
- **Positive phi** (primary leads secondary) transfers power from primary to secondary (charging).
- **Negative phi** (secondary leads primary) reverses power flow (V2G / discharging).
- Power is proportional to V1 x V2 and inversely proportional to fs x L. The inductance L is therefore the primary design parameter for setting the power rating.

### 2.3 Current Waveforms

Under SPS modulation, the inductor current iL is piecewise linear (trapezoidal) within each half-switching-period:

1. During the interval where both bridges apply the same polarity, the voltage across L is (V1 - nV2)/L or (V1 + nV2)/L depending on the sub-interval.
2. The current slopes up or down linearly during each sub-interval.
3. At the switching instants of each bridge, the current experiences a slope change.

The RMS value of the inductor current determines conduction losses in the MOSFETs, transformer windings, and the inductor itself. Minimizing this RMS current -- while delivering the required power -- is the objective of advanced modulation strategies (DPS, TPS).

### 2.4 Comparison to LLC

| Aspect | DAB | LLC |
|---|---|---|
| Power control variable | Phase shift (phi) | Switching frequency (fs) |
| Resonant elements | Series L only | Lr + Lm + Cr |
| Current waveform | Trapezoidal (square-wave driven) | Sinusoidal (resonant) |
| Frequency | Fixed (or narrow-band) | Wide variation (e.g., 100-300 kHz) |
| Bidirectional | Native | No (requires CLLC modification) |
| Light-load efficiency | Challenging (circulating currents) | Better (magnetizing current only) |
| EMI spectrum | Discrete harmonics of fixed fs | Spread spectrum (variable fs) |

---

## 3. Scaling Analysis: 11 kW to 3 x 10 kW = 30 kW

### 3.1 Interleaving Strategy

The Microchip 11 kW reference is designed as a single-phase building block. To reach 30 kW for the PDU, the proposed architecture uses **three interleaved DAB phases**, each rated at approximately 10 kW (slightly derated from the 11 kW reference for thermal margin and long-term reliability).

```
            ┌──[ DAB Phase A  (10 kW) ]──┐
800 V Bus ──┼──[ DAB Phase B  (10 kW) ]──┼── Output Bus (150-1000 V)
            └──[ DAB Phase C  (10 kW) ]──┘
                 120° phase offset
```

### 3.2 Phase Offset and Ripple Cancellation

The three phases are operated with a **120-degree (2pi/3) phase offset** between their respective switching instants. This interleaving provides:

| Benefit | Mechanism | Quantitative Impact |
|---|---|---|
| **Output current ripple** | 3-phase cancellation of fundamental ripple component | Ripple reduced by ~3x vs. single phase; dominant ripple at 3x fs |
| **Input current ripple** | Same cancellation on the DC bus side | Smaller bus capacitor required |
| **DC bus capacitor stress** | RMS ripple current shared across phases | Capacitor bank can be ~60% smaller |
| **Thermal distribution** | Heat spread across 3 separate power stages | Avoids single hot spot; easier cooling |
| **Fault tolerance** | One phase can be shut down; remaining two deliver 20 kW | Graceful degradation |
| **Control flexibility** | Each phase independently controllable | Per-phase current sharing; unbalance correction |

### 3.3 Transformer Turns Ratio Selection

The transformer turns ratio n is chosen to match the nominal operating point where V1/n approximately equals V2:

$$n = \frac{V_{1,\text{nom}}}{V_{2,\text{nom}}}$$

For the PDU:
- V1 = 800 VDC (PFC bus output)
- V2 = optimized for the 400-800 V constant-power charging band

A turns ratio of **n = 1:1** (unity) is a natural starting point for an 800 V bus to an 800 V class output. This provides:
- Unity gain at 800 V output (phi near zero, minimal circulating current)
- Moderate phase shift for 400 V output (phi increases, manageable circulating current)
- Large phase shift for 150 V output (phi near maximum, significant circulating current -- acceptable because power is derated at low voltage anyway)

> [!note] Turns Ratio Trade-off
> Selecting n < 1 (e.g., 0.8) shifts the sweet spot toward lower output voltages, improving efficiency at 400-600 V at the cost of higher circulating current at 800-1000 V. The optimal choice depends on the expected charging profile distribution -- most CCS sessions spend the majority of energy delivery in the 400-800 V band, so n = 1:1 is a reasonable starting point.

### 3.4 Per-Phase Power Budget

| Parameter | Per Phase | 3-Phase System |
|---|---|---|
| Rated power | 10 kW | 30 kW |
| Peak power (short-term) | 11 kW | 33 kW |
| Output current (at 300 V) | 33.3 A | 100 A |
| Output current (at 1000 V) | 10 A | 30 A |
| Switching frequency | 100-200 kHz | Same (interleaved) |
| Thermal dissipation (at 98% eff.) | 200 W | 600 W |

---

## 4. Phase-Shift Modulation Strategies

### 4.1 Single Phase Shift (SPS)

SPS is the baseline modulation used in the DS70005603 reference design. Only one control variable exists: the phase angle phi between the primary and secondary bridge switching instants.

**Operation:**
- Both bridges switch with 50% duty cycle (symmetric square waves).
- Power is controlled solely by varying phi.
- Simplest implementation -- a single PI loop output maps directly to phi.

**Strengths:**
- Minimal control complexity; suitable for initial bring-up and validation.
- Well-characterized analytical model (closed-form power equation).
- Adequate performance when V1/n is approximately equal to V2 (near unity voltage gain).

**Limitations:**
- At voltage ratios far from unity (e.g., 800 V in / 200 V out with n = 1), the inductor current has large reactive (non-power-transferring) components.
- ZVS is lost at light load because the inductor current at the switching instant falls below the threshold needed to charge/discharge MOSFET output capacitances.
- RMS current is not minimized -- the trapezoidal waveform has unnecessary peaks.

### 4.2 Dual Phase Shift (DPS)

DPS adds an **inner phase shift** (duty cycle modulation) to one of the two bridges, creating a three-level voltage waveform instead of a two-level square wave on that bridge.

**Two control variables:**
1. **phi** -- inter-bridge phase shift (same as SPS)
2. **D** -- inner duty cycle of one bridge (typically the secondary)

**Benefits over SPS:**
- The zero-voltage interval inserted into one bridge's waveform reduces the effective voltage applied to the inductor during part of the cycle.
- This reduces circulating current at non-unity voltage ratios.
- ZVS range is extended to lower loads because the inductor current can be shaped to maintain sufficient charge at switching instants.
- RMS current reduction of 10-25% at off-nominal operating points compared to SPS.

**Implementation complexity:** Moderate. Requires a 2D lookup table or real-time optimization to compute (phi, D) from the desired power setpoint and measured voltages.

### 4.3 Triple Phase Shift (TPS)

TPS modulates both bridges independently plus the inter-bridge phase shift.

**Three control variables:**
1. **phi** -- inter-bridge phase shift
2. **D1** -- inner duty cycle of the primary bridge
3. **D2** -- inner duty cycle of the secondary bridge

**Benefits over DPS:**
- Both bridges produce three-level waveforms, providing maximum degrees of freedom for current shaping.
- Achieves the global minimum RMS inductor current for any given power transfer point.
- ZVS can be maintained across the widest possible operating range.
- Efficiency improvement of 0.5-1.5% at extreme voltage ratios compared to SPS.

**Implementation complexity:** High. The optimal (phi, D1, D2) triplet for a given operating point requires solving a constrained optimization problem. In practice, this is handled by:
- Pre-computed lookup tables stored in flash memory
- Real-time Lagrangian optimization (computationally expensive; may require dual-core MCU)
- Model-predictive approaches

### 4.4 Modulation Strategy Decision

| Phase | Modulation | Rationale |
|---|---|---|
| **Prototype bring-up** | SPS | Simplest to implement and debug; validates power stage hardware |
| **Initial firmware release** | SPS with ZVS boundary tracking | Add variable dead-time and frequency adjustment near ZVS loss boundary |
| **Firmware maturation (Rev B)** | DPS | Meaningful efficiency improvement at 200-500 V output; moderate control effort |
| **Future optimization** | TPS | Maximum efficiency across full range; requires dual-core dsPIC33CH or STM32G4 |

> [!tip] Decision
> Start with SPS for initial bring-up and hardware validation. Upgrade to DPS during the firmware maturation phase (see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] and project timeline). TPS is a future optimization target if efficiency measurements justify the added complexity.

---

## 5. Transformer and Series Inductance Design

### 5.1 DAB Transformer Characteristics

Unlike LLC converters where the transformer sees quasi-sinusoidal currents, the DAB transformer is excited by **square-wave voltages** and carries **trapezoidal currents**. This has important implications for magnetics design:

| Parameter | DAB Transformer | LLC Transformer |
|---|---|---|
| Voltage excitation | Square wave | Quasi-sinusoidal |
| Current waveform | Trapezoidal | Sinusoidal |
| Core loss model | Must account for harmonics (iGSE or similar) | Fundamental-frequency Steinmetz adequate |
| Winding loss | Higher AC resistance due to harmonic content | Lower (sinusoidal skin/proximity effects) |
| Flux density | Fixed (set by V1, N1, fs, Ae) | Variable (depends on operating point) |
| DC bias | None (must be zero for bidirectional operation) | None (series capacitor blocks DC) |

### 5.2 Core Flux Density

For a square-wave excitation at frequency fs, the peak-to-peak flux swing in the transformer core is:

$$\Delta B = \frac{V_1}{4 \cdot N_1 \cdot f_s \cdot A_e}$$

Where:
- V1 = primary DC bus voltage (800 V)
- N1 = number of primary turns
- fs = switching frequency
- Ae = effective core cross-sectional area

Because the DAB operates at a fixed (or narrow-band) switching frequency, the flux swing is **constant and predictable** regardless of load. This simplifies core selection -- the designer picks Ae and N1 to keep delta-B within the core material's loss-optimal range (typically 50-150 mT for MnZn ferrite at 100-200 kHz).

### 5.3 Series Inductance Sizing

The total series inductance L (referred to primary) is the single most critical parameter in the DAB design. It determines:
- Maximum power transfer capability at a given frequency and voltage
- Inductor current magnitude and RMS value
- ZVS boundary conditions

**Sizing for rated power at nominal phase shift:**

Rearranging the SPS power equation for L:

$$L = \frac{n \cdot V_1 \cdot V_2 \cdot \varphi_{\text{nom}} \cdot (\pi - \varphi_{\text{nom}})}{2\pi^2 \cdot f_s \cdot P_{\text{rated}}}$$

For a 10 kW phase with V1 = 800 V, V2 = 800 V, n = 1, fs = 100 kHz, and a nominal phase shift of phi = 30 degrees (pi/6 rad):

$$L = \frac{1 \times 800 \times 800 \times 0.524 \times (3.14 - 0.524)}{2 \times 9.87 \times 100000 \times 10000} \approx 44.5 \,\mu\text{H}$$

This value represents the total series inductance needed per phase. It can be realized as:

### 5.4 Inductance Implementation

| Approach | Pros | Cons |
|---|---|---|
| **External series inductor** | Precise control of L value; independent thermal path | Additional component; board space |
| **Transformer leakage only** | No additional component; compact | Leakage is difficult to control precisely; may not provide enough L |
| **Hybrid (partial external + leakage)** | Best compromise; transformer leakage provides base L; external inductor trims to target | Two magnetic components to characterize |

**Recommended approach:** Hybrid design. Size the transformer for a controlled leakage inductance of approximately 60-70% of the target L, and add a small external series inductor for the remainder. This provides:
- Precise total inductance (external inductor is easy to adjust)
- Compact transformer (leakage integration reduces external inductor size)
- Independent thermal management of the external inductor

### 5.5 DC Blocking Capacitor

A small DC blocking capacitor is placed in series with the transformer primary. Its purpose is to prevent any DC offset in the transformer current (caused by asymmetric dead times, component tolerances, or transient control errors) from saturating the core. This capacitor is:

- **Not a resonant element** -- its impedance at fs is much smaller than the series inductor impedance
- Sized for low impedance at fs: typically a few microfarads of film capacitor
- Must handle the full AC RMS current of the inductor

### 5.6 Comparison to LLC Resonant Tank

> [!important] Key Advantage: No Resonant Capacitor Bank
> The LLC topology requires a series resonant capacitor Cr that must handle the full resonant tank current at voltages up to several hundred volts. For a 10 kW LLC phase at 100 kHz, this typically requires 60-80 individual C0G (NP0) MLCCs per phase to achieve the required capacitance, voltage rating, and current handling -- totaling 180-240 capacitors for a 3-phase system.
>
> The DAB eliminates this entirely. The only series capacitor is the small DC blocking cap (a single film capacitor per phase). This represents a significant BOM simplification and reliability improvement.

---

## 6. ZVS Conditions for DAB

### 6.1 ZVS Mechanism

Zero-Voltage Switching in the DAB relies on the energy stored in the series inductor to charge and discharge the MOSFET output capacitances (Coss) during the dead-time interval. For ZVS to occur on a given bridge leg:

1. The inductor current at the switching instant must be flowing in the correct direction.
2. The magnitude of the current must be sufficient to fully discharge the incoming MOSFET's Coss and charge the outgoing MOSFET's Coss within the dead-time interval.

**ZVS condition (simplified):**

$$|i_L(t_{\text{switch}})| > \frac{2 \cdot C_{\text{oss}} \cdot V_{\text{bus}}}{t_{\text{dead}}}$$

Where:
- iL(t_switch) = inductor current at the switching transition
- Coss = effective output capacitance of one MOSFET (energy-equivalent, voltage-dependent)
- V_bus = DC bus voltage on that bridge side
- t_dead = dead-time duration

### 6.2 ZVS Boundaries Under SPS

Under SPS modulation, ZVS is maintained on all 8 switches only when the load is above a minimum threshold. The ZVS boundary depends on:

| Parameter | Effect on ZVS Range |
|---|---|
| **V1/nV2 ratio** | ZVS is easiest at unity gain (V1 = nV2); harder at extreme ratios |
| **Load level** | ZVS lost below a minimum load (typically 15-30% of rated power under SPS) |
| **Series inductance L** | Larger L stores more energy but increases circulating current |
| **Dead time** | Longer dead time relaxes the current requirement but reduces effective duty cycle |
| **Switching frequency** | Higher fs increases switching events per second but reduces energy per cycle |

**Primary bridge ZVS:** Requires sufficient current at the instant Bridge 1 switches. Under SPS, this is typically satisfied down to moderate loads when V1/nV2 is near unity.

**Secondary bridge ZVS:** Requires sufficient current at the instant Bridge 2 switches. More challenging at light load because the secondary current is smaller.

### 6.3 ZVS Extension Techniques

When SPS alone cannot maintain ZVS at the required operating point:

1. **Variable dead-time control:** Increase dead time at light load to allow more time for Coss charge/discharge with smaller currents. Trade-off: excessive dead time reduces effective power transfer.

2. **Variable frequency:** Reduce fs at light load to increase the inductor current slope and peak magnitude per cycle. The DAB can combine phase-shift + frequency modulation (2 degrees of freedom).

3. **DPS/TPS modulation:** As described in Section 4, advanced modulation strategies shape the inductor current waveform to ensure sufficient current at switching instants even at light load.

4. **Burst mode:** At very light loads (below ~5-10% of rated power), periodically enable and disable switching. During enabled bursts, operate at a load level that maintains ZVS.

### 6.4 SiC Body Diode Advantage

SiC MOSFETs have a significant advantage for DAB ZVS transitions: their body diode exhibits extremely low reverse recovery charge (Qrr), typically 50-200 nC compared to several microcoulombs for Si MOSFETs. This means:

- During dead-time intervals, the body diode conducts the inductor current with minimal stored charge.
- When the complementary MOSFET turns on, the reverse recovery current spike is negligible.
- Hard-switching events (if ZVS is momentarily lost) are far less destructive than with Si devices.
- The low Qrr effectively extends the practical ZVS range compared to Si-based implementations.

---

## 7. Key Components from Reference Design

### 7.1 Power Semiconductors

| Component | Role | Key Specifications |
|---|---|---|
| **SiC MOSFETs (Primary)** | Primary H-bridge switches (4x) | Microchip MSC-series, 1200 V, low Rds(on) (25-40 mohm class) |
| **SiC MOSFETs (Secondary)** | Secondary H-bridge switches (4x) | Same device family; bidirectional operation requires matched switches |
| **Total per 10 kW phase** | 8 SiC MOSFETs | |
| **Total for 3-phase 30 kW** | 24 SiC MOSFETs | Significant BOM item; see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/03-Microchip SiC Device Selection]] |

Microchip's SiC portfolio (acquired via Microsemi) includes the MSC-series 1200 V devices. These are available in TO-247-4 (Kelvin source) packages, which are preferred for high-frequency gate drive to minimize the common-source inductance effect on switching speed.

### 7.2 Gate Drivers

| Requirement | Specification |
|---|---|
| **Isolation** | Required (primary-to-secondary isolation; high-side/low-side isolation within each bridge) |
| **dv/dt immunity** | >100 V/ns (SiC switching transients are extremely fast) |
| **Propagation delay matching** | <10 ns between channels (critical for dead-time accuracy) |
| **Output current** | 4-8 A peak (fast Ciss charging for SiC gates) |
| **Negative gate bias** | -3 V to -5 V recommended for SiC (prevents parasitic turn-on under high dv/dt) |

The reference design uses isolated gate drivers compatible with SiC requirements. For the PDU, candidates include Microchip's own MIC4606 family or third-party options such as Silicon Labs Si823x, Infineon 1EDC-series, or TI UCC2152x.

### 7.3 Controller

| Feature | DS70005603 (Reference) | PDU Target |
|---|---|---|
| **MCU/DSC** | dsPIC33CK256MP506 | dsPIC33CH512MP508 (dual-core) |
| **Architecture** | Single core, 100 MIPS | Dual core: Master (100 MIPS) + Slave (100 MIPS) |
| **PWM Resolution** | 250 ps (high-resolution PWM) | 250 ps (same PWM peripheral) |
| **ADC** | 12-bit, 3.5 Msps shared SAR | Same + dedicated slave ADC channels |
| **Phase-shift control** | SPS (single PI loop) | SPS initially; DPS/TPS with slave core handling optimization |
| **CAN bus** | Available | Required for 5-module stacking protocol |
| **Inter-phase coordination** | N/A (single phase) | Master core manages 3-phase interleaving |

> [!note] Why dsPIC33CH for the PDU
> The single-core dsPIC33CK in the reference design is adequate for one 11 kW phase with SPS modulation. Scaling to 3-phase interleaved DAB with advanced modulation (DPS/TPS) and CAN-based stacking requires the **dual-core dsPIC33CH**: the slave core can run the real-time control loops (PWM generation, ADC sampling, current regulation) while the master core handles supervisory functions (state machine, CAN protocol, fault management, modulation optimization). See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/06-dsPIC33CH Controller Architecture]] for detailed resource allocation.

### 7.4 Current and Voltage Sensing

| Measurement | Method | Notes |
|---|---|---|
| **Inductor current** | Shunt resistor + differential amplifier, or Hall-effect sensor | Shunt preferred for cost; Hall for high-side sensing |
| **DC bus voltage (primary)** | Resistive divider + op-amp buffer | High impedance; scaled to ADC range |
| **Output voltage (secondary)** | Isolated voltage sensor or resistive divider with isolation amplifier | Isolation required for safety |
| **MOSFET temperature** | NTC thermistors on heatsink | Thermal derating input |

For the 3-phase PDU, per-phase inductor current sensing is mandatory for independent current sharing and phase-balancing control. A shared output voltage sensor is sufficient since all three phases feed the same output bus.

---

## 8. Relevance to PDU Project

### 8.1 Advantages of DAB Over LLC for This Application

| Factor | DAB (3x10 kW) | LLC (3-phase interleaved) |
|---|---|---|
| **Bidirectional / V2G** | Native | Not possible without CLLC redesign |
| **Wide output voltage** | Phase-shift handles 150-1000 V | Frequency must vary 100-300 kHz |
| **EMI filter design** | Fixed frequency = simpler filter | Variable frequency = wider stopband needed |
| **Resonant capacitor** | None (eliminated) | 60-80 C0G MLCCs per phase (180-240 total) |
| **Control complexity** | Higher (especially TPS) | Moderate (frequency modulation) |
| **Light-load efficiency** | Lower (circulating current) | Better (magnetizing current only) |
| **Semiconductor count** | 24 SiC MOSFETs (8 per phase) | 12 SiC MOSFETs + 12 SiC diodes |

### 8.2 Risk Assessment

| Risk | Severity | Mitigation |
|---|---|---|
| ZVS loss at light load (SPS) | Medium | DPS modulation upgrade; burst mode below 10% load |
| High circulating current at low Vout | Medium | Acceptable -- power is derated below 300 V; TPS optimization later |
| 24 SiC MOSFETs BOM cost | Medium | Volume pricing; Microchip vertical integration (SiC fab) |
| TPS control complexity | Low | Start with SPS; upgrade incrementally; dual-core dsPIC33CH provides headroom |
| Transformer square-wave excitation | Low | Use iGSE core loss model; validated in reference design |

### 8.3 Next Steps

1. Obtain DS70005603 demonstration board and associated firmware for evaluation.
2. Benchmark single-phase performance against reference data (efficiency vs. load at several V2 points).
3. Design 3-phase interleaved transformer and inductance set -- see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/DAB/03-DAB Power Transfer Analysis]].
4. Port SPS control firmware to dsPIC33CH dual-core platform.
5. Validate 3-phase interleaving with 120-degree offset and current sharing.
6. Implement DPS modulation as firmware maturation item.

---

## References

- Microchip Technology, "11 kW Dual Active Bridge DC-DC Converter Demonstration Board," DS70005603
- Microchip Technology, "dsPIC33CK256MP506 Family Data Sheet," DS70005349
- Microchip Technology, "dsPIC33CH512MP508 Family Data Sheet," DS70005371
- R. W. A. A. De Doncker, D. M. Divan, and M. H. Kheraluwala, "A Three-Phase Soft-Switched High-Power-Density DC/DC Converter for High-Power Applications," IEEE Trans. Ind. Appl., vol. 27, no. 1, pp. 63-73, Jan./Feb. 1991 (original DAB paper)
- F. Krismer and J. W. Kolar, "Efficiency-Optimized High-Current Dual Active Bridge Converter for Automotive Applications," IEEE Trans. Ind. Electron., vol. 59, no. 7, pp. 2745-2760, Jul. 2012 (TPS optimization)
- B. Zhao, Q. Song, W. Liu, and Y. Sun, "Overview of Dual-Active-Bridge Isolated Bidirectional DC-DC Converter for High-Frequency-Link Power-Conversion System," IEEE Trans. Power Electron., vol. 29, no. 8, pp. 4091-4106, Aug. 2014

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial draft -- reference design overview, DAB operating principle, scaling analysis, modulation strategies, magnetics, ZVS, key components |
