---
tags: [pdu, pcb-layout, vienna-pfc, thermal, heatsink, ipc-2152, tim, ac-entry]
created: 2026-02-23
status: draft
---

# 04 — Thermal Layout

## 1. Purpose

This document specifies the thermal design aspects of the Vienna Rectifier PFC board layout, including MOSFET heatsink mounting, thermal interface materials, thermal via arrays, copper pour sizing for current capacity, airflow path optimization, and gate driver thermal management.

At 30 kW with >96% efficiency, the board dissipates up to **1200 W** of heat (at 96%). With SiC-based designs at >98% efficiency, dissipation drops to ~600 W, but this is still substantial and requires careful thermal management to keep junction temperatures within safe operating limits.

## 2. Thermal Budget Overview

### 2.1 Power Dissipation Breakdown (Per Phase, 10 kW)

| Component | Loss Mechanism | Estimated Loss (W) | Notes |
|-----------|---------------|-------------------|-------|
| SiC MOSFET (within MSCSM120VR1M16CTPAG) Q_hi | Conduction + switching | 30–50 | Rdson × Irms² + switching loss |
| SiC MOSFET (within MSCSM120VR1M16CTPAG) Q_lo | Conduction + switching | 30–50 | Same as Q_hi |
| Integrated SiC diode (within MSCSM120VR1M16CTPAG) | Conduction (Vf × Iavg) | 20–30 | SiC Schottky: Vf ≈ 1.5V |
| Boost inductor | Core + copper loss | 40–60 | External or board-mounted |
| Snubber/bus caps | ESR loss | 5–10 | Ripple current × ESR |
| Gate driver | Gate charge + quiescent | 0.3 | Per [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/03-Gate Driver Layout]] |
| PCB copper | I²R loss | 10–20 | Depends on pour width/length |
| **Total per phase** | | **135–220 W** | |
| **Total 3-phase** | | **400–660 W** | Consistent with 98–96% efficiency |

### 2.2 Temperature Targets

| Component | Max Junction/Case Temp | Target Operating Temp | Notes |
|-----------|----------------------|---------------------|-------|
| SiC MOSFET | 175°C (Tj_max) | ≤125°C | Derating per [[04-SiC Device Thermal Parameters]] |
| SiC Schottky diode | 175°C | ≤125°C | Same heatsink as MOSFETs |
| Isolated gate driver | 150°C (Tj_max) | ≤105°C | Board-cooled, no heatsink |
| Electrolytic capacitors | 105°C (case) | ≤85°C | Lifetime doubles per 10°C reduction |
| FR-4 PCB | 170°C (Tg) | ≤100°C locally | Near MOSFET mounting area |

## 2A. Zone P Thermal Budget

The merged board includes Zone P (Power Entry) components with the following thermal budget:

| Heat Source | Power (W) | Duty | Notes |
|-------------|----------|------|-------|
| NTC thermistors (3×) | ~200 W peak (transient) | ~3 s at startup | Self-heating; bypassed after pre-charge |
| Bypass relay coils (3×) | 3 W total (~1 W each) | Continuous after T2 | Relay body acts as heatsink |
| Output contactor coil | 4–5 W | Continuous after T5 | TE EV200 specifies 4 W coil |
| Contactor contact I²R | 3–10 W | Load-dependent | R_contact < 0.3 mΩ × 100² A |
| **Zone P continuous total** | **~10–18 W** | | |

### Zone P Thermal Isolation from Zone A

NTCs in Zone P are ≥30 mm from the CM choke in Zone A. The NTC transient heat (~200 W for 3 s) is absorbed by the NTC disc thermal mass and dissipated before steady-state operation begins. Through FR-4 at 30 mm separation, the thermal time constant is >>10 s, so negligible heat reaches Zone A components during the 3 s NTC transient.

Zone P steady-state dissipation (~18 W) is cooled by intake airflow — Zone P sits at the enclosure edge where the coolest air enters, upstream of all other heat sources. No dedicated heatsink is required for Zone P components.

## 3. Module Heatsink Mounting

### 3.1 Mechanical Specification

The MSCSM120VR1M16CTPAG triple Vienna SiC module (62mm standard package) integrates all 6 MOSFETs and 12 diodes. It mounts to a shared heatsink via its baseplate. This significantly simplifies the thermal mounting compared to the previous design using 6 discrete TO-247-4 / HiP247 packages plus 6 discrete diodes.

| Parameter | Value | Notes |
|-----------|-------|-------|
| Package | 62mm module (MSCSM120VR1M16CTPAG) | Baseplate is electrically referenced to module internals |
| Mounting hardware | M4 screws, spring washers per 62mm standard | Per module datasheet recommendation |
| Torque | **Per module datasheet** | Critical: under-torque increases Rth, over-torque cracks substrate |
| TIM | Bergquist GP3000S (or equivalent) | See TIM section below |
| Heatsink material | Extruded aluminum, anodized | Black anodize for radiation |
| Heatsink-to-board gap | Per module lead-form and standoff height | Module mounts to heatsink, signal pins connect to PCB |

> [!warning] Module Baseplate Electrical Isolation
> The module baseplate may be electrically connected to internal nodes. The thermal interface material must provide **electrical isolation** between the baseplate and the heatsink. The heatsink is typically connected to PE (protective earth) or floating -- in either case, the TIM must withstand the full bus voltage plus transients. Consult the MSCSM120VR1M16CTPAG datasheet for baseplate voltage rating.

### 3.2 Thermal Interface Material — Bergquist GP3000S

| Parameter | Value | Notes |
|-----------|-------|-------|
| Type | Gap pad (compressible) | Conforms to surface irregularities |
| Thermal conductivity | 3.0 W/m·K | |
| Thickness | 0.5 mm (compressed) | At module-specified mounting torque |
| Thermal resistance (module baseplate) | **Rth_cs -- per module datasheet** | Based on 62mm module baseplate area (much larger than individual TO-247 tabs) |
| Dielectric breakdown | >5 kV AC | Adequate for 920V bus + margin |
| Operating temperature | -40C to +200C | |
| Hardness | Shore 00-55 (compressed) | Soft enough to conform |

### 3.3 Thermal Stack (Junction to Ambient)

For the MSCSM120VR1M16CTPAG module at maximum dissipation (all phases combined):

| Element | Rth (C/W) | Notes |
|---------|-----------|-------|
| Junction to case (Rth_jc) | Per module datasheet | Integrated module has optimized thermal path |
| Case to sink (Rth_cs) | Per TIM and module baseplate area | 62mm baseplate much larger than individual TO-247 tabs |
| Sink to ambient (Rth_sa) | 0.5-1.5 | Depends on heatsink + airflow |
| **Total Rth_ja** | **Per module thermal model** | |

> [!note] Module Thermal Advantage
> The MSCSM120VR1M16CTPAG 62mm module has a significantly larger baseplate than individual TO-247 devices, providing better heat spreading and lower Rth_cs. The integrated thermal path also eliminates the cumulative tolerance stack-up of 6+ individual TIM interfaces. Consult the module datasheet for the complete thermal resistance network.

At total module dissipation and 55C ambient, the heatsink Rth_sa must be selected to keep all junction temperatures within the 125C operating target. **Forced-air cooling is required.**

> [!tip] Heatsink Selection Drives Layout
> The heatsink dimensions and mounting hole pattern directly affect the PCB layout. Select the heatsink early in the design process and incorporate its footprint into the PCB layout from the beginning. The heatsink mounting holes must align with the PCB mounting holes and maintain creepage from drain copper to PE. See [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/06-Creepage and Clearance]].

### 3.4 PCB Interface and Module Mounting

The MSCSM120VR1M16CTPAG 62mm module has a standardized footprint with:

1. **Signal/gate pins** -- soldered to PCB pads for gate drive and sensing connections
2. **Power terminals** -- bolted or press-fit connections for AC input and DC bus
3. **Baseplate** -- mounts directly to heatsink (module sits between PCB and heatsink)
4. **Mounting holes** -- standard 62mm module mounting pattern

**PCB mounting considerations for 62mm module:**

| Parameter | Value |
|-----------|-------|
| Module mounting | Per 62mm standard footprint, M4 screws to heatsink |
| PCB cutout/slot | May be required for module body to pass through PCB to heatsink |
| Signal pin pads | Per module datasheet pin layout |
| Copper keepout around mounting | Per creepage requirements -- see [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/06-Creepage and Clearance]] |

> [!warning] Module Mounting Creepage
> The module mounting hardware passes through or near power copper. If the heatsink is connected to PE or chassis ground, the creepage from power copper to the mounting hardware must meet the DC bus creepage requirement (**14 mm** per [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/06-Creepage and Clearance]]). The 62mm module standardized footprint simplifies this analysis compared to 6 individual TO-247-4 devices.

## 4. Thermal Via Arrays

Thermal vias conduct heat from the top copper layer (L1) through the PCB stack-up to inner and bottom layers, increasing the effective thermal conduction area.

### 4.1 Under Module Signal/Power Pads

For the MSCSM120VR1M16CTPAG module power pads on L1, a thermal via array conducts heat to L5/L6 (note: primary heat extraction is through the module baseplate to the heatsink, but thermal vias assist with PCB-side heat spreading):

| Parameter | Value |
|-----------|-------|
| Via drill diameter | 0.3 mm |
| Via pad diameter | 0.6 mm |
| Via pitch | 1.27 mm (50 mil) |
| Array size | 3×3 minimum (9 vias) per power pad area |
| Via fill | Plugged and plated (preferred) or tented |
| Thermal relief | **None — direct connect on all layers** |
| Estimated Rth per via | ~70°C/W (for 1.6 mm board, 0.3 mm drill) |
| Array Rth (9 vias parallel) | ~7.8°C/W |

```
    Module power pad (L1) with thermal via array:

    ┌───────────────────────┐
    │  ○  ○  ○              │  ○ = thermal via (0.3mm drill)
    │  ○  ○  ○   Module     │  Pitch: 1.27mm
    │  ○  ○  ○   power pad  │  3×3 array minimum per pad
    │                       │
    └───────────────────────┘
```

> [!warning] No Thermal Relief on Power Pads
> Thermal relief pads (spoke-pattern connections) on power pads are **forbidden** on this board. Thermal relief adds resistance and inductance to the power path and reduces thermal conduction. All power pad connections to copper pours and planes must use **direct (solid) connections** on all layers.
>
> This applies to:
> - Module power pads
> - Snubber capacitor pads
> - DC bus capacitor pads
> - Power connector pads
> - Thermal vias under MOSFET pads
>
> Thermal relief is only acceptable on signal-level pads where soldering by hand may be required during prototyping.

### 4.2 Via Fill Options

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| Open (unfilled) | Cheapest | Solder wicking, uneven surface | Not recommended for MOSFET pads |
| Tented (solder mask covered) | Low cost, prevents solder wicking | Mask may crack, trapped air | Acceptable for prototypes |
| Plugged + plated (VIPPO) | Flat surface, best thermal, allows SMD on pad | Most expensive | **Recommended for production** |
| Filled with epoxy | Moderate cost, flat surface | Lower thermal conductivity than copper fill | Acceptable alternative |

## 5. Gate Driver Thermal Management

### 5.1 Isolated Gate Driver Thermal Design

The Microchip-compatible isolated gate driver in SO-8W package dissipates ~0.33 W per driver. With a typical SO-8W Rth_ja of 120-150 C/W, the temperature rise at 0.33 W would be 40-50 C -- acceptable but leaves little margin at 55 C ambient.

To improve thermal performance, add a copper pour and thermal via array on the PCB beneath each driver:

| Parameter | Value |
|-----------|-------|
| Copper pour (L1, top) | 15 mm × 15 mm centered on the driver exposed pad |
| Copper pour (L6, bottom) | 15 mm × 15 mm, connected via thermal vias |
| Thermal via array | 3×3 grid (9 vias), 0.3 mm drill, 1.27 mm pitch |
| Connection | Driver exposed pad (if present) or thermal pad on L1 |
| Target Rth_ja with pour + vias | **60–80°C/W** |

Temperature rise with improved thermal design:

$$\Delta T = P_{diss} \times R_{th\_ja} = 0.33 \text{ W} \times 70 \text{ °C/W} = 23°C$$

At 55°C ambient: Tj = 55 + 23 = **78°C** — well within the 150°C maximum.

> [!tip] Copper Pour Must Be on Kelvin Source Net
> The copper pour beneath the isolated gate driver (secondary side) is connected to the driver's exposed pad, which is typically the secondary-side ground (Kelvin source net for that phase). Ensure this pour does not connect to a different ground net or to the primary-side ground. Check the gate driver datasheet for the exposed pad connection.

### 5.2 Driver Thermal Pour Layout

```
    L1 (top):
    ┌─────────────────────────────┐
    │     15mm × 15mm Cu pour     │
    │     (Kelvin source net)     │
    │   ┌─────────────────┐       │
    │   │  Isolated gate   │       │
    │   │  driver (SO-8W)  │       │
    │   └─────────────────┘       │
    │   ○ ○ ○  thermal vias (9×)  │
    │   ○ ○ ○  0.3mm drill        │
    │   ○ ○ ○  1.27mm pitch       │
    └─────────────────────────────┘

    L6 (bottom):
    ┌─────────────────────────────┐
    │     15mm × 15mm Cu pour     │
    │     (Kelvin source net)     │
    │   ○ ○ ○  matching vias      │
    │   ○ ○ ○                     │
    │   ○ ○ ○                     │
    └─────────────────────────────┘
```

## 6. IPC-2152 Bus Trace / Pour Sizing

### 6.1 AC Input Traces (60 A per phase)

The AC input current flows from the input connector (Zone A/D) through the EMI filter (Zone A) to the boost inductors and then to the MOSFETs (Zone B). Each phase carries up to 60 A RMS.

| Parameter | Value |
|-----------|-------|
| Current | 60 A RMS |
| Copper weight | 2 oz (L1, L6) |
| Temperature rise limit | 30°C |
| Required trace/pour width | **≥30 mm** (per IPC-2152) |
| Implementation | Full-width copper pour in each phase zone |
| Layers used | L1 + L6 in parallel where possible |
| Via arrays between L1 and L6 | 40+ vias (0.5 mm drill) per transition |

> [!tip] Parallel Layers for Current Sharing
> Using L1 and L6 in parallel for the AC input phases effectively doubles the copper cross-section. With 30 mm pours on both L1 and L6 connected by via arrays, the effective cross-section is equivalent to a 30 mm, 4 oz copper trace. This reduces temperature rise and I²R losses. Ensure the via arrays are distributed along the pour length, not just at the ends.

### 6.2 DC Bus Traces (40 A)

The DC bus current flows from the MOSFETs through the snubber array to the bulk capacitors and then to the output connector.

| Parameter | Value |
|-----------|-------|
| Current | 40 A (DC + ripple) |
| Copper weight | 2 oz (L1, L5, L6) |
| Temperature rise limit | 30°C |
| Required trace/pour width | **≥20 mm** (per IPC-2152) |
| Implementation | Copper pour zones on L1 and L5/L6 |
| Positive bus | L1 (top) pour, extending from snubbers through Zone C to connector |
| Negative bus | L5/L6 pour, extending from MOSFET sources through Zone C |

### 6.3 Internal Layer (L5) DC Bus Distribution

| Parameter | Value |
|-----------|-------|
| Current | 40 A |
| Copper weight | 2 oz |
| Derating factor | 0.5× (internal layer) |
| Required pour width | **≥40 mm** |
| Implementation | Full-width pour on L5 across Zones B–D |

### 6.4 Resistive Loss Estimation

For a 100 mm copper pour carrying 40 A on L1 (2 oz, 20 mm wide):

$$R = \frac{\rho \cdot L}{A} = \frac{1.72 \times 10^{-8} \times 0.1}{0.020 \times 70 \times 10^{-6}} = 1.23 \text{ mΩ}$$

$$P = I^2 \times R = 40^2 \times 0.00123 = **1.97 \text{ W}$$

For three phases of AC input (60 A each, 200 mm path, 30 mm wide):

$$P_{total\_AC} = 3 \times 60^2 \times \frac{1.72 \times 10^{-8} \times 0.2}{0.030 \times 70 \times 10^{-6}} = 3 \times 60^2 \times 1.64 \times 10^{-3} = **17.7 \text{ W}$$

This is significant and motivates using the widest possible pours and parallel layers.

## 7. Airflow Path Design

### 7.1 Airflow Direction

The board is oriented with airflow from left (AC input) to right (DC output):

```
    Fan intake → EMI Filter → PFC MOSFETs → DC Bus Caps → Exhaust
    (coolest)    (Zone A)      (Zone B)       (Zone C)     (hottest)
```

This sequence is deliberate:

1. **EMI filter components (Zone A)** see the coolest incoming air. EMI filter performance degrades at high temperature (capacitor ESR increases, ferrite permeability drops).

2. **SiC MOSFETs (Zone B)** see slightly warmed air but have the highest allowable temperature (175°C Tj). They are actively cooled by the heatsink.

3. **DC bus electrolytic capacitors (Zone C)** see the warmest air. This is a trade-off — electrolytics are the most temperature-sensitive component (lifetime halves per 10°C), but placing them upstream of the MOSFETs would increase the power loop length.

> [!warning] Capacitor Lifetime at Elevated Temperature
> With 55°C ambient and 10–20°C air temperature rise through the MOSFET heatsink, the air reaching the electrolytic capacitors may be 65–75°C. At 75°C, a 105°C-rated cap has approximately:
>
> $$Lifetime = L_{base} \times 2^{(105-75)/10} = L_{base} \times 8$$
>
> This gives 8× the base lifetime (typically 2000–5000 hours base → 16,000–40,000 hours). For a 10-year product life (~87,000 hours), consider:
> - Using 125°C-rated capacitors
> - Adding a thermal baffle between MOSFETs and caps
> - Increasing heatsink fin area to reduce air temperature rise

### 7.2 Component Height Profile

Ensure components are arranged with increasing height along the airflow direction to avoid flow shadows:

| Zone | Component | Typical Height |
|------|-----------|---------------|
| A (EMI filter) | CM choke | 20–30 mm |
| A | X/Y capacitors | 5–15 mm |
| B (PFC stage) | MSCSM120VR1M16CTPAG module + heatsink | 15–25 mm |
| B | Gate drivers (SO-8W) | 2 mm |
| C (DC bus) | Electrolytic caps (snap-in) | 25–40 mm |
| D (connectors) | Power connectors | 15–20 mm |

> [!tip] CM Choke Height
> The CM choke in Zone A is often the tallest component. Position it so the heatsink and capacitors downstream are not in its flow shadow. If necessary, offset the CM choke toward one edge of the board.

## 8. Thermal Management Summary Table

| Component | Cooling Method | Rth_ja Target | Max Dissipation | Max Temp Rise |
|-----------|---------------|---------------|-----------------|---------------|
| MSCSM120VR1M16CTPAG module (6 MOSFETs + 12 diodes) | Heatsink + TIM + forced air | Per module Rth | Total module loss ~400-600 W | Per thermal model |
| Isolated gate driver (x6) | PCB copper pour + thermal vias | <=80 C/W | 0.33 W each | 26 C |
| Electrolytic caps | Forced air (downstream) | N/A | ESR loss only | 20°C above air temp |
| Snubber caps | PCB copper | N/A | <1 W each | Negligible |
| PCB copper pours | Convection + conduction | N/A | 18 W total (I²R) | 20–30°C local |

## 9. Thermal Design Verification

### 9.1 Pre-Layout Thermal Simulation

Before committing to the final layout, perform a thermal simulation using:
- Input: component power dissipation values, airflow velocity (from fan spec), ambient temperature
- Tool: CFD simulation (FloTHERM, Icepak) or simplified conduction model
- Output: Temperature distribution on the board and heatsink
- Criteria: All junctions below target operating temperatures at maximum power and maximum ambient (55°C)

### 9.2 Post-Layout Verification

After layout completion:
1. Extract copper pour areas and thicknesses from the EDA tool
2. Calculate I²R losses for each current-carrying pour
3. Verify thermal via arrays are correctly placed and connected
4. Check that no thermal relief pads exist on power connections
5. Verify heatsink mounting hole clearances meet creepage requirements

## 10. Cross-References

- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init]] — Board overview and component list
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/01-Stack-Up and Layer Assignment]] — Copper weights and layer assignments
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/02-Power Loop Analysis]] — Snubber placement (affects thermal layout)
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/03-Gate Driver Layout]] — Driver power dissipation and thermal pour spec
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/05-EMI-Aware Layout]] — Airflow and zone separation considerations
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/06-Creepage and Clearance]] — Mounting hole creepage requirements
- [[04-SiC Device Thermal Parameters]] — MOSFET and diode thermal data

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to MSCSM120VR1M16CTPAG module / dsPIC33CH: updated device references, gate driver ICs, module footprint |
| 0.3 | 2026-02-23 | Manas Pradhan | Migrated to AC-Entry board; added Zone P thermal budget; updated cross-references |
