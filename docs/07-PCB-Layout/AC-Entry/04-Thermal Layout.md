---
tags: [pdu, pcb-layout, ac-entry, thermal, ipc-2152, natural-convection]
created: 2026-02-23
status: draft
---

# 04 — Thermal Layout

## 1. Purpose

This document specifies the thermal design for the AC-ENTRY-02 board (~280×130 mm, 4L, 2 oz, vertical mount). The AC-ENTRY-02 board is a **low-dissipation board** carrying only AC input protection, EMI filter, and MCB components. It is vertically mounted in the intake plenum of the 3U rack enclosure, with no heatsink attachment.

All PFC power stage thermal management (MSCSM120VR1M16CTPAG module heatsink mounting, thermal interface materials, thermal via arrays for power devices, gate driver thermal pours) has moved to the [[07-PCB-Layout/PFC/__init|PFC Board]] (PFC-01) documentation.

## 2. Thermal Budget Overview

### 2.1 Power Dissipation Breakdown

| Component | Zone | Loss (W) | Duty | Notes |
|-----------|------|----------|------|-------|
| NTC thermistors (3x) | P | ~200 W peak (transient) | ~3 s at startup | Self-heating; bypassed by relay after T2 |
| NTC thermistors (3x) | P | ~0 W | Steady-state | Bypassed — no current through NTC |
| Bypass relay coils (3x) | P | ~3 W total (~1 W each) | Continuous after T2 | Relay body acts as local heatsink |
| CM choke core loss | A | ~15 W | Continuous at load | Nanocrystalline core loss from PFC switching harmonics |
| X/Y capacitor ESR | A | <1 W | Continuous | Film capacitors, very low ESR |
| PCB copper I squared R | P, A | ~7 W | Continuous at 60 A | Per [[07-PCB-Layout/AC-Entry/02-Power Loop Analysis]] section 6 |
| MCB contact resistance | MCB | <2 W | Continuous | <0.5 m-ohm at 60 A |
| **Total steady-state** | | **~28 W** | | |
| **Peak transient (startup)** | | **~230 W** | 3 seconds | NTC inrush dominates |

### 2.2 Temperature Targets

| Component | Max Rated Temp | Target Operating Temp | Notes |
|-----------|---------------|---------------------|-------|
| NTC thermistors | 200 C (disc) | Self-limiting | Transient only; bypassed in steady state |
| Bypass relays | 105 C (coil) | <=85 C | Relay body dissipates 1 W through case |
| CM choke core | 130 C (nanocrystalline) | <=100 C | Core loss ~15 W, cooled by convection |
| CM choke winding | 155 C (Class F insulation) | <=120 C | Copper loss at 60 A through windings |
| Electrolytic filter caps | 105 C | <=85 C | If any electrolytics used in EMI filter |
| FR-4 PCB | 170 C (Tg) | <=80 C locally | No power devices — low local heating |

## 3. Cooling Strategy — Natural Convection in Intake Plenum

### 3.1 Board Position and Airflow

The AC-ENTRY-02 board is mounted **vertically** in the intake plenum of the 3U rack enclosure. Cool ambient air enters through the front panel ventilation slots and passes across the AC-Entry board before reaching the PFC and DC-DC heatsinks.

```
    Front panel (cool air intake)
         |
         |     AC-ENTRY-02 (vertical)
         |     ┌──────────────┐
    Air  ─┼────>│  Zone P      │
    flow  |     │  NTC, Relays │
         |     │              │
         |     │  Zone A      │
         |     │  CM choke    │
         |     │  X/Y caps    │
         |     │              │
         |     │  Zone MCB    │
         |     └──────────────┘
         |
         +───> To PFC heatsink (downstream)
```

### 3.2 Natural Convection Adequacy

At ~28 W steady-state dissipation, natural convection in the intake plenum is adequate:

| Parameter | Value |
|-----------|-------|
| Board surface area (both sides) | ~2 x 280 x 130 = ~73,000 mm squared (~730 cm squared) |
| Natural convection coefficient (vertical plate, enclosed) | ~8–12 W/(m squared K) |
| Estimated board temperature rise (uniform) | 28 W / (0.073 m squared x 10 W/(m squared K)) = ~38 C |
| Ambient temperature (intake) | <=40 C (rack intake, not exhaust) |
| Estimated max board temp | ~78 C |

> [!tip] Forced Airflow Bonus
> In practice, the intake fans create forced airflow through the plenum even though the AC-Entry board is not directly in the fan duct. This incidental airflow reduces the board temperature rise significantly below the natural convection estimate above.

### 3.3 No Heatsink Required

The AC-ENTRY-02 board has **no heatsink mounting**:

- No power semiconductors (Vienna module is on PFC-01)
- No gate drivers (moved to PFC-01)
- No DC bus capacitors requiring thermal management
- Total dissipation (~28 W) is within natural convection capability
- Board is mounted via standoffs to the enclosure frame or bracket

## 4. Component-Level Thermal Design

### 4.1 NTC Inrush Limiters (~200 W Transient, 3 s)

| Parameter | Value |
|-----------|-------|
| Peak power (per NTC) | ~67 W |
| Duration | ~3 seconds |
| Thermal mass of NTC disc | Sufficient to absorb transient without exceeding 200 C |
| PCB thermal coupling | Negligible — NTC disc is thermally isolated by leads |
| Spacing from other components | >=15 mm from relay coils, >=30 mm from CM choke |

The NTC transient is self-limiting. The NTC disc absorbs the heat within its own thermal mass. FR-4 thermal time constant at 15+ mm separation ensures negligible heat transfer to adjacent components during the 3-second inrush period.

### 4.2 Bypass Relay Coils (~1 W Each, Continuous)

| Parameter | Value |
|-----------|-------|
| Coil power | ~1 W per relay |
| Relay package Rth (case to ambient) | ~40–60 C/W (through-hole package, natural convection) |
| Temperature rise | ~40–60 C above ambient |
| At 40 C ambient | Coil temp ~80–100 C (within 105 C rated) |
| PCB thermal path | Relay solder pins provide minor heat conduction to PCB copper |

> [!note] Relay Thermal Margin
> At worst-case ambient (40 C intake) and natural convection, relay coil temperature may approach 100 C. If margin is needed, a small copper pour (~15x15 mm) on L1 around the relay pads provides additional heat spreading.

### 4.3 CM Choke Core (~15 W, Continuous)

The CM choke is the dominant heat source on the AC-ENTRY-02 board:

| Parameter | Value |
|-----------|-------|
| Core loss | ~15 W (at PFC switching frequency harmonics) |
| Winding copper loss | Included in PCB I squared R budget |
| Cooling | Direct convection from choke body to intake airflow |
| Choke body temperature | Core loss / (surface area x h) — typically 30–50 C rise |
| Mounting | Through-hole or clip-mount on PCB |

> [!warning] CM Choke Placement
> Position the CM choke with maximum exposure to intake airflow. Avoid placing it in a flow shadow behind the NTC discs or relays. Orienting the choke with its winding axis parallel to the airflow direction maximizes convective heat transfer from the winding surfaces.

### 4.4 MCB (Negligible Dissipation)

| Parameter | Value |
|-----------|-------|
| Contact resistance | <0.5 m-ohm |
| I squared R at 60 A | <1.8 W |
| Thermal management | None required — MCB body has adequate thermal mass |

## 5. Copper Pour Sizing (IPC-2152)

### 5.1 AC Input Traces (60 A per Phase)

| Parameter | Value |
|-----------|-------|
| Current | 60 A RMS per phase |
| Copper weight | 2 oz (L1, L4) |
| Temperature rise limit | 30 C |
| Required pour width (outer layer) | >=35 mm per IPC-2152 |
| Implementation | Full-width copper pours on L1 (Phases A, B) and L4 (Phase C) |

### 5.2 Parallel Layer Usage

Where board width permits, Phases A or B can use both L1 and L4 in parallel (connected by via arrays) to reduce temperature rise:

| Configuration | Effective Cu | Pour Width | Temp Rise at 60 A |
|--------------|-------------|-----------|-------------------|
| Single layer (L1 only), 2 oz | 70 um | 35 mm | 30 C |
| Parallel L1 + L4, 2 oz each | 140 um effective | 35 mm | ~15 C |

### 5.3 Via Arrays for L1-L4 Transitions

Where current transitions between L1 and L4:

| Parameter | Value |
|-----------|-------|
| Via drill | 0.5 mm |
| Current per via | ~1.5 A (conservative) |
| Vias required for 60 A | >=40 vias per transition |
| Via pitch | 1.27 mm |
| Via thermal relief | **None — direct connect** |

## 6. Thermal Design Summary

| Component | Cooling Method | Max Dissipation | Max Temp Rise | Margin |
|-----------|---------------|-----------------|---------------|--------|
| NTC thermistors | Self-absorbing (transient) | 200 W (3 s) | Self-limiting | Adequate (bypassed after inrush) |
| Bypass relays | Natural convection | 3 W total | ~50 C | 25 C to coil max |
| CM choke | Natural convection + intake airflow | 15 W | ~40 C | 30 C to core max |
| MCB | Self-cooling | <2 W | Negligible | Large |
| PCB copper | Conduction + convection | ~7 W | ~15 C (local) | 75 C to Tg |

**Total board dissipation: ~28 W steady-state. Natural convection in intake plenum is adequate. No heatsink required.**

## 7. Cross-References

- [[07-PCB-Layout/AC-Entry/__init]] — Board overview and component list
- [[07-PCB-Layout/AC-Entry/01-Stack-Up and Layer Assignment]] — Copper weights and layer assignments
- [[07-PCB-Layout/AC-Entry/02-Power Loop Analysis]] — Current paths and I squared R loss
- [[07-PCB-Layout/AC-Entry/06-Creepage and Clearance]] — Spacing constraints
- [[07-PCB-Layout/PFC/__init|PFC Board]] — PFC module heatsink thermal design (moved content)
- [[04-SiC Device Thermal Parameters]] — MOSFET thermal data (PFC board reference)

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to MSCSM120VR1M16CTPAG module / dsPIC33CH |
| 0.3 | 2026-02-23 | Manas Pradhan | Migrated to AC-Entry board; added Zone P thermal budget |
| 0.4 | 2026-02-24 | Manas Pradhan | Rewritten for AC-ENTRY-02 scope — low-dissipation vertical board; removed all PFC heatsink/TIM/thermal via content (moved to PFC board) |
