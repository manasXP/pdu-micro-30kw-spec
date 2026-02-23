---
tags: [pdu, pcb-layout, vienna-pfc, gate-driver, isolated-driver, sic-module, ac-entry]
created: 2026-02-23
status: draft
---

# 03 — Gate Driver Layout

## 1. Purpose

This document specifies the PCB layout rules for the Microchip-compatible isolated gate drivers used to drive the 6 SiC MOSFETs within the MSCSM120VR1M16CTPAG triple Vienna module in the PFC stage. The gate driver layout is critical because:

1. **Gate loop inductance** directly causes gate voltage overshoot/undershoot, risking false turn-on (shoot-through) or gate oxide damage.
2. **dV/dt immunity** determines whether the driver can withstand the 35+ kV/us switching transients without malfunctioning.
3. **Isolation integrity** must be maintained between the high-side gate drive circuit and the low-voltage control logic.

The Microchip-compatible isolated gate driver was selected for its high dV/dt immunity (>100 V/ns), 4A peak gate current capability, integrated Miller clamp, and SPI configurability. See [[01-Topology Selection]] for driver selection rationale.

> [!note] Migration from ST Platform
> The gate driver IC was previously the STGAP2SiC (ST Microelectronics). The design has migrated to a Microchip-compatible isolated gate driver to align with the dsPIC33CH512MP506 controller and MSCSM120VR1M16CTPAG module ecosystem. The layout rules and electrical requirements remain functionally equivalent.

## 2. Gate Driver Overview — Microchip-Compatible Isolated Gate Driver

| Parameter | Value | Notes |
|-----------|-------|-------|
| Package | SO-8W (wide body) | 5.3 mm creepage across isolation barrier |
| Peak source/sink current | 4 A / 4 A | Adequate for SiC gate at 48-65 kHz |
| Output voltage (high) | VDRV (up to +20 V) | Typ. +18V for SiC |
| Output voltage (low) | VNEG (down to -5 V) | Negative bias prevents parasitic turn-on |
| dV/dt immunity (CMTI) | >100 V/ns | Exceeds 35 kV/us requirement |
| Propagation delay | ~80 ns typ. | Matched across 6 drivers via SPI trim |
| Isolation voltage | 1200 V working, 5700 V surge | Adequate for 920V DC bus |
| Configuration | SPI (primary side) | Deadtime, UVLO thresholds, fault reporting |
| DESAT detection | Integrated | Programmable threshold and blanking time |
| Miller clamp | Integrated | Active clamp on output during off-state |

## 3. Placement Strategy

### 3.1 Driver-to-Module Relationship

Each isolated gate driver drives one SiC MOSFET gate within the MSCSM120VR1M16CTPAG module. The 6 driver ICs are placed in close proximity to the module gate pins:

```
    Phase A              Phase B              Phase C
    +--------+           +--------+           +--------+
    | U1     |--- G1(hi) | U3     |--- G3(hi) | U5     |--- G5(hi)
    | Driver |           | Driver |           | Driver |
    +--------+           +--------+           +--------+
    +--------+           +--------+           +--------+
    | U2     |--- G2(lo) | U4     |--- G4(lo) | U6     |--- G6(lo)
    | Driver |           | Driver |           | Driver |
    +--------+           +--------+           +--------+

    All gate pins are on the MSCSM120VR1M16CTPAG 62mm module
```

### 3.2 Placement Rules

| Rule | Requirement | Rationale |
|------|-------------|-----------|
| Driver-to-module gate pin distance | <=15 mm (pad-to-pad) | Minimize gate loop path length |
| Driver orientation | Output pins toward module gate/source pins | Shortest gate trace routing |
| Driver side | Same side as module (L1/top) | Avoid via transitions in gate loop |
| Minimum spacing from switching node | **>=5 mm** from any switching node copper | dV/dt coupling protection |
| Driver-to-driver spacing | >=5 mm between different phase drivers | Prevent cross-coupling |
| SPI bus routing | L3 (signal layer) | Away from switching nodes |

> [!warning] Driver Placement Near Switching Node
> The isolated gate driver output pins (OUTH, OUTL) must be close to the module gate pins, but the driver body must be kept **>=5 mm away from switching node copper** (the drain-side copper that transitions between V_bus and 0V at each switching event). The dV/dt on the switching node (35 kV/us) will capacitively couple into the driver through the PCB dielectric if the driver overlaps the switching node area on an adjacent layer.

> [!tip] Module Simplifies Driver Placement
> With the MSCSM120VR1M16CTPAG 62mm module, all 6 gate pins are located on a standardized footprint. This allows predictable, symmetric driver placement around the module perimeter, reducing layout iteration compared to the previous approach of placing drivers near 6 individual TO-247-4 devices.

## 4. Gate Loop Analysis

### 4.1 Gate Loop Path

The gate drive loop includes all conductors carrying the gate charge/discharge current:

```
    Gate Loop (per MOSFET within module):

    Isolated driver OUTH pin
         |
         +-- Rg_on (series resistor, on-path)
         |      |
         |      +-- Module Gate pin
         |      |      |
         |      |      +-- MOSFET (internal Cgs, Cgd)
         |      |             |
         |      |             +-- Module Kelvin Source pin
         |      |             |
         |      +-------------+
         |
    Isolated driver OUTL/Source return pin
         |
         +-- Rg_off (parallel path via Schottky steering diode)
```

### 4.2 Gate Loop Inductance Budget

| Element | Symbol | Value (nH) | Notes |
|---------|--------|-----------|-------|
| Isolated driver output pin bond wire | L_drv | 1.0 | SO-8W package |
| PCB trace: OUTH to Rg_on | L_trace1 | 0.5 | <5 mm trace, L1 |
| Rg_on resistor body | L_Rg | 0.5 | 0402 or 0603 package |
| PCB trace: Rg_on to module gate pin | L_trace2 | 0.5 | <5 mm trace, L1 |
| Module gate pin + internal bond wire | L_gate | 1.0 | 62mm module package (lower than TO-247-4 due to optimized internal layout) |
| Module Kelvin source pin | L_Ks | 0.5 | Dedicated Kelvin source in module |
| PCB trace: Kelvin source to driver return | L_trace3 | 0.5 | <5 mm trace, L1 |
| Isolated driver source return bond wire | L_ret | 0.5 | SO-8W package |
| **Total** | **L_gate_loop** | **~5.0** | Budget target: **<5 nH** |

> [!tip] Gate Loop Budget is Tight
> The 5 nH budget leaves almost no margin for PCB routing. Every millimeter of trace adds ~1 nH/mm (for a narrow trace without a ground return plane directly beneath). To stay within budget:
> - Route gate traces **exclusively on L1** with L2 ground return directly beneath
> - Keep all traces **<5 mm** between driver and module gate pin
> - Use 0402 passives for Rg to minimize package inductance
> - Never route gate traces through vias

## 5. Gate Resistor Design

### 5.1 Turn-On Path -- Rg_on

| Parameter | Value | Notes |
|-----------|-------|-------|
| Resistance | 3-5 ohm | Controls dV/dt at turn-on; higher = slower, lower EMI |
| Power dissipation | P = Qg x Vdrv x fsw ~ 200 nC x 23V x 65kHz = **0.3 W** | Use 0603 or 0805 rated >=0.25W |
| Package | 0402 (preferred for low inductance) or 0603 | Thin-film for tight tolerance |
| Quantity | 1 per MOSFET (6 total for the module) | Series in gate-on path |

### 5.2 Turn-Off Path -- Rg_off with Schottky Steering

For fast turn-off (to prevent dV/dt-induced parasitic turn-on), a lower resistance path is used during turn-off, steered by a Schottky diode:

```
    Driver OUTH ----------+---- Rg_on (3-5 ohm) ----+---- Module Gate Pin
                          |                          |
                          +-- D_steer -- Rg_off -----+
                              (Schottky)  (1-2 ohm)
```

| Parameter | Value | Notes |
|-----------|-------|-------|
| Rg_off | 1-2 ohm | Lower than Rg_on for faster turn-off |
| Schottky diode | BAT54S or similar | Low Vf (<0.4V), fast switching |
| Diode orientation | Cathode toward driver, anode toward gate | Conducts during turn-off (gate discharge) |
| Package | SOD-323 or SOD-523 | Small package for short loop |

> [!warning] Schottky Diode Placement
> The Schottky steering diode must be placed **immediately adjacent** to the Rg_on resistor -- within 2 mm pad-to-pad. The diode and Rg_off form a parallel path that must not add length to the gate loop. Poor placement of the steering network can actually increase gate loop inductance, negating its benefit.

### 5.3 Turn-Off dV/dt Immunity Check

At maximum dV/dt (35 kV/us) across the MOSFET, the Miller capacitor Cgd injects current into the gate:

$$I_{Miller} = C_{gd} \times \frac{dV}{dt}$$

For a typical SiC MOSFET with Cgd ~ 15 pF at high Vds:

$$I_{Miller} = 15 \text{ pF} \times 35 \text{ kV/us} = 0.525 \text{ A}$$

The gate voltage induced by this current through Rg_off:

$$V_{gate} = I_{Miller} \times R_{g\_off} = 0.525 \text{ A} \times 2 \text{ ohm} = 1.05 \text{ V}$$

With the isolated gate driver driving -5V on the gate during off-state, the net gate voltage is:

$$V_{gs} = -5 \text{ V} + 1.05 \text{ V} = -3.95 \text{ V}$$

This is well below the SiC MOSFET threshold voltage (~2.5-4V), so **no parasitic turn-on occurs**. The -5V negative bias is essential.

> [!tip] Negative Gate Bias is Critical for SiC
> SiC MOSFETs have lower threshold voltages (2.5-4V) compared to Si IGBTs (5-7V). Without negative gate bias during off-state, dV/dt-induced Miller current can easily push the gate above threshold and cause shoot-through. The isolated gate driver's VNEG supply (-5V) provides this protection. **Never omit the negative gate supply.**

## 6. Kelvin Source Connection

### 6.1 Why Kelvin Source Matters

The MSCSM120VR1M16CTPAG module provides dedicated Kelvin source pins for each MOSFET. These pins connect directly to the MOSFET die source bond wire with minimal inductance, bypassing the power source pin's package inductance (5-8 nH).

Without Kelvin source:
- Gate loop includes the power source inductance (5-8 nH)
- At 10 A/ns switching, the source inductance develops 50-80V, opposing gate drive
- Effective gate voltage reduced, switching slows dramatically
- Worse: during turn-off, source inductance boosts gate voltage, risking parasitic turn-on

With Kelvin source:
- Gate loop uses the low-inductance Kelvin path (<0.5 nH)
- Gate drive voltage is accurately applied to Vgs
- Fast, clean switching with predictable dV/dt

### 6.2 Kelvin Source Routing Rules

| Rule | Requirement | Rationale |
|------|-------------|-----------|
| Kelvin source trace connects to | Isolated gate driver output return (source) pin only | Dedicated gate return path |
| Kelvin source trace must NOT connect to | Power source copper pour | Would couple power dI/dt noise into gate |
| Trace routing | L1 only, <5 mm, directly from module Kelvin pin to driver | Minimum inductance |
| Trace width | 0.3-0.5 mm | Signal-level current only (gate charge/discharge) |
| Ground reference | Kelvin source is the local ground for the driver secondary side | All driver decoupling returns to Kelvin source |

```
    MSCSM120VR1M16CTPAG Module Pin Assignment (per MOSFET):

    Gate pin ---------------------- to Rg_on
    Drain (internal) -------------- to DC bus / switching node (within module)
    Source (POWER pin) ------------ to power copper pour (high current)
    Kelvin Source pin ------------- to isolated gate driver return (gate loop ONLY)
                                     |
                                     +-- VDRV decoupling return
                                     +-- VNEG decoupling return
                                     +-- DESAT sense return
```

> [!warning] Kelvin Source Isolation
> The Kelvin source trace must be **electrically isolated** from the power source copper pour on L1. Use a clearance of >=1 mm between the Kelvin source trace and the power source pour. If they connect at any point, the benefit of the Kelvin source is lost because power loop dI/dt will couple into the gate loop.

## 7. Driver Decoupling

### 7.1 VDRV Supply (Positive Gate Drive, +15V to +20V)

| Component | Value | Dielectric | Package | Placement |
|-----------|-------|-----------|---------|-----------|
| C_VDRV_1 | 100 nF | C0G / NP0 | 0402 or 0603 | <3 mm from VDRV pin |
| C_VDRV_2 | 10 uF | X5R | 0805 or 1206 | <5 mm from VDRV pin |

The 100 nF C0G provides the high-frequency decoupling for the 4A gate current pulses. The 10 uF X5R provides bulk energy storage to prevent VDRV droop during the gate charge pulse.

**VDRV droop check:**

$$\Delta V_{DRV} = \frac{Q_g}{C_{local}} = \frac{200 \text{ nC}}{10 \text{ uF}} = 0.02 \text{ V}$$

A 20 mV droop is negligible. The 10 uF is adequate.

### 7.2 VNEG Supply (Negative Gate Drive, -3V to -5V)

| Component | Value | Dielectric | Package | Placement |
|-----------|-------|-----------|---------|-----------|
| C_VNEG_1 | 100 nF | C0G / NP0 | 0402 or 0603 | <3 mm from VNEG pin |
| C_VNEG_2 | 4.7 uF | X5R | 0603 or 0805 | <5 mm from VNEG pin |

### 7.3 VCC Supply (Primary Side Logic, 3.3V or 5V)

| Component | Value | Dielectric | Package | Placement |
|-----------|-------|-----------|---------|-----------|
| C_VCC | 100 nF | X7R | 0402 | <3 mm from VCC pin |

### 7.4 Decoupling Return Path

**All secondary-side decoupling capacitors (VDRV, VNEG) must return to the Kelvin source net**, not to the power source or a generic ground pour. This ensures the decoupling current loop is contained within the gate drive circuit and does not inject noise into other circuits.

```
    VDRV --|C_VDRV_1|--|C_VDRV_2|-- Kelvin Source
    VNEG --|C_VNEG_1|--|C_VNEG_2|-- Kelvin Source
```

## 8. dV/dt Immunity Layout Measures

The switching node transitions at 35 kV/us or more. Capacitive coupling from the switching node to the gate driver can cause malfunction. The following layout measures mitigate this risk:

### 8.1 No Copper Across the Isolation Gap

The isolated gate driver SO-8W package has primary-side pins (1-4) and secondary-side pins (5-8) separated by a molded isolation gap. On the PCB:

| Rule | Requirement |
|------|-------------|
| No copper traces | Between primary-side pads and secondary-side pads on any layer |
| No copper pours | Beneath the isolation gap on L2, L3, L4, L5 |
| No vias | Beneath the package body in the isolation gap zone |
| Clearance zone | >=1 mm beyond the package body outline on all layers |

### 8.2 PCB Slot Under Driver

A routed slot in the PCB beneath the isolated gate driver isolation gap dramatically increases the creepage and clearance across the isolation barrier:

| Parameter | Value |
|-----------|-------|
| Slot width | 1.5 mm |
| Slot length | Equal to the driver package width (~6 mm) |
| Slot position | Centered under the isolation gap (between pins 1-4 and 5-8) |
| Copper keepout around slot | 0.5 mm on all layers |

> [!warning] Structural Integrity
> PCB slots reduce mechanical strength. Do not place mounting holes, connectors, or heavy components near a slotted area. Verify with the PCB fabricator that the slot can be routed with acceptable tolerances (typically +/-0.1 mm).

### 8.3 Minimum Distance from Switching Node

| Distance from switching node copper | Action |
|-------------------------------------|--------|
| 0-3 mm | **Forbidden zone** -- no driver placement allowed |
| 3-5 mm | Marginal -- acceptable only with PCB slot and guard ring |
| >=5 mm | Acceptable -- standard placement |
| >=10 mm | Preferred -- maximum dV/dt rejection |

### 8.4 Common-Mode Current from Driver Parasitic Capacitance

Each isolated gate driver has a parasitic capacitance across the isolation barrier (Cdh ~ 5 pF typical). When the switching node transitions at high dV/dt, this capacitance injects CM current:

$$I_{CM\_driver} = C_{dh} \times \frac{dV}{dt} = 5 \text{ pF} \times 35 \text{ kV/us} = 0.175 \text{ A per driver}$$

For 6 drivers total:

$$I_{CM\_total\_drivers} = 6 \times 0.175 = **1.05 \text{ A}**$$

This 1 A of CM current must return through the EMI filter Y-capacitors and chassis ground. It contributes to conducted emissions and must be included in the EMI filter design. See [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/05-EMI-Aware Layout]] for the complete CM current budget.

## 9. SPI Bus Routing (Primary Side)

The isolated gate driver supports SPI configuration on the primary (low-voltage) side. The SPI bus is controlled by the dsPIC33CH512MP506 (previously STM32G474RE). For a 6-driver daisy chain:

### 9.1 SPI Routing Rules

| Rule | Requirement |
|------|-------------|
| Layer | L3 (signal layer) exclusively |
| Trace width | 0.2 mm |
| Spacing from high-voltage | >=2 mm from any secondary-side copper |
| Clock frequency | <=5 MHz (gate driver SPI limit) |
| Trace length matching | Not required at <=5 MHz |
| Bypass caps | 100 nF on VCC at each driver (already specified above) |
| Pull-up/pull-down | Per gate driver datasheet recommendations |

### 9.2 Daisy Chain Topology

```
    dsPIC33CH SPI --> U1 --> U2 --> U3 --> U4 --> U5 --> U6
         |                                              |
         +---------------- SDO return ------------------+
```

Route the SPI bus on L3, keeping it physically separated from all secondary-side (high-voltage) copper by at least 2 mm on every layer.

## 10. DESAT Detection Routing

The isolated gate driver includes desaturation detection (DESAT) for short-circuit protection. The DESAT pin connects to the MOSFET drain (within the MSCSM120VR1M16CTPAG module) through a high-voltage diode and sense resistor.

### 10.1 DESAT Layout Rules

| Rule | Requirement |
|------|-------------|
| DESAT diode placement | <5 mm from DESAT pin |
| DESAT trace | Short, guarded, on L1 |
| DESAT trace routing | Away from gate drive traces (different side of driver) |
| Sense resistor | 0402 or 0603, placed adjacent to DESAT pin |
| HV diode voltage rating | >=1200V (must withstand full bus voltage) |

> [!tip] DESAT Noise Immunity
> The DESAT input is sensitive to noise. Route the DESAT trace on L1 with a ground guard ring on L2 beneath it. Keep the trace short and away from the switching node copper. Use the gate driver's programmable blanking time (via SPI) to filter legitimate switching transients.

## 11. Thermal Management

Gate driver ICs dissipate power from:
1. Gate charge delivery: P_gate = Qg x (VDRV - VNEG) x fsw = 200 nC x 23V x 65 kHz = **0.3 W per driver**
2. Quiescent current: P_q ~ 5 mA x 5V = 0.025 W
3. Total per driver: **~0.33 W**
4. Total for 6 drivers: **~2 W**

See [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/04-Thermal Layout]] for the driver thermal management specification (15x15 mm copper pour + 9 thermal vias per driver, target Rth_jA ~60-80 C/W).

## 12. Layout Checklist

- [ ] Each isolated gate driver placed <=15 mm from its corresponding MSCSM120VR1M16CTPAG module gate pin
- [ ] Gate trace length <5 mm (OUTH to module gate pin)
- [ ] Kelvin source trace isolated from power source copper (>=1 mm gap)
- [ ] Rg_on + Schottky steering + Rg_off within 2 mm of each other
- [ ] VDRV decoupling: 100 nF C0G <3 mm + 10 uF X5R <5 mm from pin
- [ ] VNEG decoupling: 100 nF C0G <3 mm + 4.7 uF X5R <5 mm from pin
- [ ] All secondary decoupling returns to Kelvin source net
- [ ] No copper across isolation gap on any layer
- [ ] PCB slot under each driver (1.5 mm wide)
- [ ] >=5 mm from switching node copper to driver body
- [ ] SPI bus on L3, >=2 mm from HV copper
- [ ] DESAT trace short, guarded, on L1

## 13. Cross-References

- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init]] -- Board overview and driver IC summary
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/01-Stack-Up and Layer Assignment]] -- Layer assignments for gate traces
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/02-Power Loop Analysis]] -- Power loop (separate from gate loop)
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/04-Thermal Layout]] -- Driver IC thermal management
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/05-EMI-Aware Layout]] -- CM current contribution from driver Cdh
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/06-Creepage and Clearance]] -- Isolation gap and slot dimensions
- [[01-Topology Selection]] -- Gate driver and module selection rationale
- [[04-SiC Device Thermal Parameters]] -- MOSFET gate charge data

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to MSCSM120VR1M16CTPAG module / dsPIC33CH: updated device references, gate driver ICs, module footprint |
| 0.3 | 2026-02-23 | Manas Pradhan | Migrated to AC-Entry board; updated cross-references |
