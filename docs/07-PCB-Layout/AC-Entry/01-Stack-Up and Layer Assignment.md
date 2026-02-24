---
tags: [pdu, pcb-layout, ac-entry, stack-up, copper-weight, ipc-2152]
created: 2026-02-23
status: draft
---

# 01 — Stack-Up and Layer Assignment

## 1. Purpose

This document defines the 4-layer PCB stack-up for the AC-ENTRY-02 board (~280×130 mm, vertical mount), including copper weights, dielectric thicknesses, zone-by-zone copper assignments, and IPC-2152 trace width calculations. The board carries only AC-domain components (zones P, A, and MCB) — all PFC power stage content has moved to the [[07-PCB-Layout/PFC/__init|PFC Board]] (PFC-01).

The stack-up is designed to support:

- **60 A AC input** in Zones P and A (2 oz outer layers)
- **Continuous unbroken L2 ground plane** for EMI shielding and return paths
- **Signal routing** for relay control, MCB interface, and S4 connector on L3

## 2. Layer Stack-Up

| Layer | Cu Weight | Thickness (um) | Function | Key Zones |
|-------|-----------|-----------------|----------|-----------|
| **L1 TOP** | **2 oz** (70 um) | 70 | Top power: AC traces (3-phase, 60 A), relay pads, NTC pads, MCB connections | P, A, MCB |
| Prepreg | — | 200 | FR-4, Tg 170 C | — |
| **L2 GND** | 1 oz (35 um) | 35 | **Continuous unbroken ground plane** — PE return, EMI shielding, Y-cap returns | All |
| Core | — | 800 | FR-4 core | — |
| **L3 SIG** | 1 oz (35 um) | 35 | Signal routing: S4 connector traces, relay/MCB control, indicator LEDs | P, MCB |
| Prepreg | — | 200 | FR-4 | — |
| **L4 BOT** | **2 oz** (70 um) | 70 | Bottom power: AC return paths, EMI filter traces, PE bond pad | P, A |

**Total board thickness: ~1.4 mm** (varies with prepreg compression)

## 3. Why 2 oz Outer Layers

The AC-ENTRY-02 board carries only 50/60 Hz AC mains current (up to 60 A per phase). With 2 oz copper on L1 and L4:

| Requirement | 1 oz (35 um) | 2 oz (70 um) |
|-------------|--------------|--------------|
| 60 A pour width (30 C rise, outer) | ~50 mm | ~35 mm |
| Board width available | 130 mm | 130 mm |
| 3-phase routing feasibility | Marginal — 3 × 50 = 150 mm exceeds board width | 3 × 35 = 105 mm fits with margin |

At 2 oz, three 60 A AC phase pours fit within the 130 mm board width with adequate spacing for creepage keepouts. No 3 oz copper is needed — the high-current DC bus and DC output paths have moved to the PFC-01 board.

> [!note] Reduced Fabrication Complexity
> 2 oz outer copper maintains standard trace/space of ~0.15 mm, allowing signal routing on L1/L4 where needed. This is simpler and cheaper to fabricate than the previous 3 oz AC-ENTRY-01 design.

## 4. Zone-by-Zone Copper Assignment

### 4.1 Zone P — Power Entry (~80 mm)

| Layer | Net | Pour Width | Current | Notes |
|-------|-----|-----------|---------|-------|
| L1 | AC Phase A | >=30 mm | 60 A | 2 oz, from P1a studs through NTC/relay to Zone A |
| L1 | AC Phase B | >=30 mm | 60 A | 2 oz, parallel to Phase A |
| L2 | GND (continuous) | Full zone | — | Unbroken ground plane, PE bond |
| L3 | Relay control, NTC bypass signals | Signal width | mA | Control signals to/from S4 connector |
| L4 | AC Phase C / return paths | >=35 mm | 60 A | 2 oz, Phase C route to Zone A |

> [!note] Phase C on L4
> Phase C routes on L4 (bottom power layer) between Zone P and Zone A. At 2 oz outer copper, IPC-2152 requires ~35 mm pour width for 60 A at 30 C rise. The 130 mm board width accommodates this alongside Phases A and B on L1.

### 4.2 Zone A — EMI Filter (~80 mm)

| Layer | Net | Pour Width | Current | Notes |
|-------|-----|-----------|---------|-------|
| L1 | AC Phases A, B (post-NTC/relay) | >=30 mm each | 60 A | 2 oz, CM choke input connections |
| L2 | GND (continuous) | Full zone | — | Y-cap returns, CM current path |
| L3 | (unused or minimal) | — | — | — |
| L4 | AC Phase C (post-filter) | >=35 mm | 60 A | 2 oz, CM choke connections |

### 4.3 Zone MCB — Circuit Breaker Interface (~40 mm)

| Layer | Net | Pour Width | Current | Notes |
|-------|-----|-----------|---------|-------|
| L1 | MCB terminal connections | >=30 mm | 60 A | 2 oz, if MCB is in series with AC path |
| L2 | GND (continuous) | Full zone | — | — |
| L3 | S4 connector traces, LED indicators | Signal width | mA | Control/status signals |
| L4 | MCB return / PE connections | As needed | — | — |

## 5. L2 Ground Plane Rules

The L2 ground plane must remain **continuous and unbroken** across all three zones:

| Rule | Requirement | Rationale |
|------|-------------|-----------|
| No traces on L2 | Zero routing, zero exceptions | Prevents return path disruption |
| No splits or divisions | Single continuous copper pour | CM current return, PE reference |
| No thermal relief | Direct connect on all vias/pads to L2 | Minimizes impedance |
| >95% copper fill | No large void regions | Continuous shielding |
| Stitching vias at zone boundaries | Double row, 2 mm pitch | Strengthens zone-to-zone ground continuity |
| Stitching vias at board edges | 3 mm pitch, all 4 edges | Contains fringing fields |

## 6. Cross-Section Detail

```
Layer    Cu Wt    Thickness         Zone P          Zone A          Zone MCB
─────    ─────    ─────────         ──────          ──────          ────────
L1 TOP   2 oz     70 um           Ph A, Ph B      Ph A, Ph B      MCB terminals
                                   (60A each)      (post-filter)   (60A)

Prepreg           200 um          ────────────────────────────────────────────

L2 GND   1 oz     35 um           ═══════════ CONTINUOUS GROUND PLANE ══════

Core              800 um          ────────────────────────────────────────────

L3 SIG   1 oz     35 um           Relay ctrl      (unused)        S4 signals
                                   NTC bypass                      LED indicators

Prepreg           200 um          ────────────────────────────────────────────

L4 BOT   2 oz     70 um           Phase C         Phase C         PE connections
                                   (60A, 35mm)     (post-filter)
```

## 7. IPC-2152 Pour Width Summary

| Current | Layer | Cu Weight | Temp Rise | Min Pour Width | Zone |
|---------|-------|-----------|-----------|----------------|------|
| 60 A | L1 (outer) | 2 oz | 30 C | 35 mm | P, A |
| 60 A | L4 (outer) | 2 oz | 30 C | 35 mm | P, A |

> [!note] No High-Current DC Paths
> The AC-ENTRY-02 board carries only 50/60 Hz AC mains current. All DC bus (40 A) and DC output (100 A) current paths have moved to the [[07-PCB-Layout/PFC/__init|PFC Board]]. The IPC-2152 analysis is limited to the 60 A AC paths.

## 8. Cross-References

- [[07-PCB-Layout/AC-Entry/__init]] — Board overview and zone definitions
- [[07-PCB-Layout/AC-Entry/02-Power Loop Analysis]] — AC current path analysis
- [[07-PCB-Layout/AC-Entry/04-Thermal Layout]] — IPC-2152 pour sizing for thermal management
- [[07-PCB-Layout/AC-Entry/06-Creepage and Clearance]] — Clearances between AC and PE domains
- [[07-PCB-Layout/AC-Entry/00-Merger Rationale]] — Merger history and partial un-merger rationale
- [[07-PCB-Layout/PFC/__init|PFC Board]] — PFC-01 board with Vienna PFC power stage

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial draft — 6-layer 3 oz stack-up for merged AC-ENTRY-01 board |
| 0.2 | 2026-02-24 | Manas Pradhan | Rewritten for AC-ENTRY-02 (4L, 2 oz, 280x130 mm) — zones P+A+MCB only; removed zones B/C/D |
