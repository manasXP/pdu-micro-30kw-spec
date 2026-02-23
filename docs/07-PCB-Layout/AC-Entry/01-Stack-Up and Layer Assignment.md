---
tags: [pdu, pcb-layout, ac-entry, stack-up, copper-weight, ipc-2152]
created: 2026-02-23
status: draft
---

# 01 — Stack-Up and Layer Assignment

## 1. Purpose

This document defines the 6-layer PCB stack-up for the AC-ENTRY-01 board, including copper weights, dielectric thicknesses, zone-by-zone copper assignments, and IPC-2152 trace width calculations. The stack-up is designed to support:

- **60 A AC input** in Zone P (3 oz outer layers)
- **100 A DC output** in Zone D (3 oz L6)
- **40 A DC bus** current through Zones B–D
- **Continuous unbroken L2 ground plane** for power loop returns and EMI shielding
- **Phase C routing on L5** (internal power plane) between Zone P and Zone A

## 2. Layer Stack-Up

| Layer | Cu Weight | Thickness (µm) | Function | Key Zones |
|-------|-----------|-----------------|----------|-----------|
| **L1 TOP** | **3 oz** (105 µm) | 105 | Power pours: 60 A AC (Zones P–A), switching nodes (Zone B), DC bus+ (Zones C–D), component pads | All |
| Prepreg | — | 75–100 | FR-4, Tg 170°C | — |
| **L2 GND** | 2 oz (70 µm) | 70 | **Continuous unbroken ground plane** — power loop returns, EMI shielding, CM current return | All |
| Core | — | 360 | FR-4 core | — |
| **L3 SIG** | 1 oz (35 µm) | 35 | Signal routing: gate drives, analog sense, SPI, relay/contactor control | B, P |
| Prepreg | — | 200 | FR-4 | — |
| **L4 SIG/PWR** | 1 oz (35 µm) | 35 | Signal routing + low-current power returns, auxiliary power distribution | All |
| Core | — | 360 | FR-4 core | — |
| **L5 PWR** | 2 oz (70 µm) | 70 | Inner power plane: DC bus−, **Phase C routing** (40 mm pour, 60 A internal derating) | P→A, B–D |
| Prepreg | — | 75–100 | FR-4 | — |
| **L6 BOT** | **3 oz** (105 µm) | 105 | Power pours: DC bus return, 100 A DC output path (Zone D), AC Phase B return (Zone P) | P, C, D |

**Total board thickness: ~1.8 mm** (varies with prepreg compression)

## 3. Why 3 oz Outer Layers

The original AC-DC board used 2 oz copper throughout. The merged board requires 3 oz on L1/L6 because:

| Requirement | 2 oz (70 µm) | 3 oz (105 µm) |
|-------------|--------------|----------------|
| 60 A AC pour width (30°C rise) | ~35 mm | ~25 mm |
| 100 A DC pour width (30°C rise) | ~55 mm | ~40 mm |
| Board width available | 180 mm | 180 mm |

With 3 oz copper, the 60 A AC and 100 A DC paths fit within the board width while leaving room for creepage keepouts and signal routing. At 2 oz, the 100 A DC path in Zone D would consume most of the board width.

> [!warning] 3 oz Fabrication Constraints
> 3 oz outer copper increases minimum trace/space from ~0.15 mm (at 1–2 oz) to ~0.2 mm (at 3 oz). This affects signal routing density on L1/L6. All high-density signal routing should use L3/L4 (1 oz) instead. Verify fabricator capabilities for 3 oz outer with 6-layer stack-up.

## 4. Zone-by-Zone Copper Assignment

### 4.1 Zone P — Power Entry (~55 mm)

| Layer | Net | Pour Width | Current | Notes |
|-------|-----|-----------|---------|-------|
| L1 | AC Phase A | ≥25 mm | 60 A | 3 oz, from P1a studs through NTC/relay |
| L1 | AC Phase B | ≥25 mm | 60 A | 3 oz, parallel to Phase A |
| L2 | GND (continuous) | Full zone | — | Unbroken ground plane |
| L5 | AC Phase C | ≥40 mm | 60 A | 2 oz internal, requires wider pour per IPC-2152 derating |
| L6 | AC Phase B return / PE | ≥25 mm | 60 A | 3 oz, returns and PE bond pad |

> [!note] Phase C on L5
> Phase C routes on the L5 inner power plane between Zone P and Zone A. At 2 oz internal copper, IPC-2152 requires ~40 mm pour width for 60 A at 30°C rise. The 180 mm board width accommodates this. Phases A and B use L1 (3 oz outer, 25 mm each).

### 4.2 Zone A — EMI Filter (~45 mm)

| Layer | Net | Pour Width | Current | Notes |
|-------|-----|-----------|---------|-------|
| L1 | AC Phases A, B (post-filter) | ≥25 mm each | 60 A | 3 oz, CM choke connections |
| L2 | GND (continuous) | Full zone | — | Y-cap returns |
| L5 | AC Phase C (post-filter) | ≥40 mm | 60 A | 2 oz internal |
| L6 | Filter returns | As needed | — | X-cap/Y-cap connections |

### 4.3 Zone B — Vienna PFC Power Stage (~100 mm)

| Layer | Net | Pour Width | Notes |
|-------|-----|-----------|-------|
| L1 | Switching nodes (3 phases) | Module footprint only | ≤1 cm² per phase — minimize area |
| L1 | DC bus+ | ≥20 mm | From snubbers to Zone C |
| L2 | GND (continuous) | Full zone | Critical — power loop return path |
| L5 | DC bus− | ≥40 mm | 2 oz internal, overlaps L1 DC bus+ for low loop inductance |
| L6 | Module source pours | As needed | Power source connections, thermal vias |

### 4.4 Zone C — DC Bus Capacitors (~50 mm)

| Layer | Net | Pour Width | Notes |
|-------|-----|-----------|-------|
| L1 | DC bus+ | ≥20 mm | Electrolytic cap positive connections |
| L2 | GND (continuous) | Full zone | — |
| L5 | DC bus− | ≥40 mm | Electrolytic cap negative connections |
| L6 | DC bus− return | ≥20 mm | 3 oz, parallel to L5 for P2 bus bar connection |

### 4.5 Zone D — DC Output / Contactor (~50 mm)

| Layer | Net | Pour Width | Current | Notes |
|-------|-----|-----------|---------|-------|
| L1 | DC out+ (pre-contactor) | ≥30 mm | 100 A | 3 oz, P3a → contactor → P3b |
| L2 | GND (continuous) | Full zone | — | — |
| L5 | P2 bus bar connection | As needed | 40 A | Bus bar pads |
| L6 | DC out− | ≥40 mm | 100 A | 3 oz, P3a return → P3b return |

## 5. L2 Ground Plane Rules

The L2 ground plane is the most critical layer on the board. It must remain **continuous and unbroken** across all five zones:

| Rule | Requirement | Rationale |
|------|-------------|-----------|
| No traces on L2 | Zero routing, zero exceptions | Prevents return path disruption |
| No splits or divisions | Single continuous copper pour | CM current return, power loop return |
| No thermal relief | Direct connect on all vias/pads to L2 | Minimizes impedance |
| >95% copper fill | No large void regions | Continuous shielding |
| Stitching vias at zone boundaries | Double row, 2 mm pitch | Strengthens zone-to-zone ground continuity |
| Stitching vias at board edges | 3 mm pitch, all 4 edges | Contains fringing fields |

## 6. Cross-Section Detail

```
Layer    Cu Wt    Thickness         Zone P          Zone A          Zone B          Zone C          Zone D
─────    ─────    ─────────         ──────          ──────          ──────          ──────          ──────
L1 TOP   3 oz     105 µm          Ph A, Ph B      Ph A, Ph B      SW nodes,       DC bus+         DC out+
                                   (60A each)      (post-filter)   DC bus+                         (100A)

Prepreg           75-100 µm       ─────────────────────────────────────────────────────────────────────

L2 GND   2 oz     70 µm           ═══════════════ CONTINUOUS GROUND PLANE ═══════════════════════════

Core              360 µm          ─────────────────────────────────────────────────────────────────────

L3 SIG   1 oz     35 µm           Relay ctrl      (unused)        Gate drive,     (unused)        Cont. ctrl
                                                                   ADC sense

Prepreg           200 µm          ─────────────────────────────────────────────────────────────────────

L4 SIG   1 oz     35 µm           Aux power       Aux power       SPI, aux        Aux power       Aux power

Core              360 µm          ─────────────────────────────────────────────────────────────────────

L5 PWR   2 oz     70 µm           Phase C         Phase C         DC bus−         DC bus−         P2 bus bar
                                   (60A, 40mm)     (post-filt)     (40mm pour)     (40mm)          pads

Prepreg           75-100 µm       ─────────────────────────────────────────────────────────────────────

L6 BOT   3 oz     105 µm          Ph B return     Filter ret      Module src      DC bus−         DC out−
                                   PE bond                         Thermal vias    return          (100A)
```

## 7. IPC-2152 Pour Width Summary

| Current | Layer | Cu Weight | Temp Rise | Min Pour Width | Zone |
|---------|-------|-----------|-----------|----------------|------|
| 60 A | L1 (outer) | 3 oz | 30°C | 25 mm | P, A |
| 60 A | L5 (inner) | 2 oz | 30°C | 40 mm | P, A |
| 40 A | L1 (outer) | 3 oz | 30°C | 15 mm | B, C |
| 40 A | L5 (inner) | 2 oz | 30°C | 25 mm | B, C, D |
| 100 A | L1 (outer) | 3 oz | 30°C | 40 mm | D |
| 100 A | L6 (outer) | 3 oz | 30°C | 40 mm | D |

## 8. Cross-References

- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init]] — Board overview and zone definitions
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/02-Power Loop Analysis]] — Loop inductance requires L1/L2 overlap
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/04-Thermal Layout]] — IPC-2152 pour sizing for thermal management
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/05-EMI-Aware Layout]] — L2 continuity critical for EMI
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/06-Creepage and Clearance]] — Internal layer clearances

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial draft — 6-layer 3 oz stack-up for merged AC-ENTRY-01 board |
