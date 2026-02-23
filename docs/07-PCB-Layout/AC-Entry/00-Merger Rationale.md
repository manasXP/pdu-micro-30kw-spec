---
tags: [pdu, pcb-layout, ac-entry, architecture, trade-off]
created: 2026-02-23
status: draft
---

# 00 — Merger Rationale: Power Entry + AC-DC → AC-ENTRY-01

## 1. Background

The 30 kW PDU originally used a **5-board architecture** (see [[00-Board Partitioning]]):

1. **Power Entry (PE-CONT-01)** — 150×120 mm, 2-layer, 4 oz — AC input protection (NTC, bypass relays), DC output isolation (contactor), external connectors
2. **AC-DC (AC-DC-VPFC-01)** — 250×180 mm, 6-layer, 2 oz — EMI filter, Vienna Rectifier PFC, DC bus caps

These two boards were connected by the **P1b internal harness** — a 3-phase, 60 A wire harness or connector carrying post-NTC/relay AC current from the Power Entry board to the AC-DC board's EMI filter.

## 2. Motivation for Merger

### 2.1 P1b Harness Drawbacks

The P1b interface introduced several costs with limited benefit:

| Issue | Impact |
|-------|--------|
| Connector cost | ~$8–12 per connector pair (Molex MegaFit or equivalent, 60 A rated) |
| Harness cost | ~$5–8 per harness (3× 10 AWG wires, crimped terminals, sleeved) |
| Contact resistance | ~0.3 mΩ per contact × 3 phases × 60² A = **~3.2 W** contact loss |
| Assembly time | ~5 minutes per unit (wire routing, connector mating, strain relief) |
| Parasitic inductance | ~10–15 nH per wire (200 mm length), adds to EMI filter output impedance |
| Failure mode | Loose connectors or fretting corrosion under vibration |

### 2.2 Merger Benefits

| Benefit | Quantitative Impact |
|---------|---------------------|
| Eliminate P1b connector + harness | Save ~$15–20 per unit, ~1.5 W contact loss |
| Shorter AC current path | NTC → EMI filter via copper pour (~55 mm) instead of harness (~200 mm) |
| Lower parasitic inductance | ~2 nH (PCB pour) vs. ~12 nH (harness) between NTC and CM choke |
| BOM reduction | ~12–15 line items removed (connector, housing, terminals, wires, strain relief) |
| Fewer boards to fab, test, mount | 4 boards instead of 5 |
| Simplified assembly | No P1b wire routing step |

### 2.3 What Made This Possible

The original 5-board split was motivated by three concerns (see [[__Workspaces/PDU-ST/docs/07-PCB-Layout/Power-Entry/__init|Power Entry Board]]). The merger addresses each:

| Original Concern | Resolution |
|-----------------|------------|
| **Serviceability** — wear items on separate board | Relays rated 100k ops, contactor rated 10k ops (~3 years at 10 cycles/day). Standard commercial EV chargers use integrated boards with scheduled service intervals. |
| **Thermal isolation** — NTC heat affecting CM choke | NTCs in Zone P are ≥30 mm from CM choke in Zone A. NTC transient (200 W, 3 s) has negligible thermal coupling through FR-4 at that distance. Steady-state ~18 W cooled by intake airflow. |
| **Voltage domain separation** — AC and DC on one board | Two PCB slots provide creepage ≥20 mm between voltage domains. Zone P and Zone D are 245 mm apart — creepage trivially satisfied. |

## 3. Trade-Off Analysis

| Gained | Lost |
|--------|------|
| Eliminate P1b connector + harness (~$15–20, ~1.5 W) | Serviceability — relay/contactor failure requires replacing full merged board |
| Shorter AC path (lower parasitic L and I²R) | Board complexity — mixed heavy/standard copper, 4 voltage domains on one board |
| One fewer board to fab, mount, test | Re-qualification (one-time cost) |
| BOM reduction (~12–15 line items) | Slightly larger board (300×180 mm vs. two separate boards) |
| Simpler grounding — one PE bond instead of two | — |

### 3.1 Serviceability Risk Assessment

| Component | Rated Life | Equivalent Service | Risk |
|-----------|-----------|-------------------|------|
| Bypass relays (Panasonic HE1AN) | 100,000 electrical ops | ~27 years at 10 cycles/day | Negligible |
| Output contactor (TE EV200) | 10,000 electrical ops | ~2.7 years at 10 cycles/day | Moderate — standard scheduled replacement |
| NTC thermistors | >1M thermal cycles | Effectively unlimited | Negligible |

The contactor is the only component with a realistic service replacement need. At ~3-year intervals, replacing the entire AC-ENTRY-01 board (rather than just the Power Entry board) adds ~$50–80 incremental cost per replacement. This is acceptable for commercial EV chargers with service contracts.

## 4. Decision

**Merge Power Entry and AC-DC boards into a single AC-ENTRY-01 board (300×180 mm, 6-layer, 3 oz outer).**

This moves the PDU from a 5-board to a **4-board architecture**:

| Board | Function |
|-------|----------|
| **AC-ENTRY-01** | AC input protection + EMI filter + Vienna PFC + DC bus caps + DC output contactor |
| **DC-DC** | DAB DC-DC converter |
| **Controller** | dsPIC33CH512MP506, CAN, signal conditioning |
| **Aux PSU** | Isolated gate drives, logic power, fan supply |

## 5. Related Documents

- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry Board Overview]] — Merged board design
- [[00-Board Partitioning]] — Updated 4-board architecture
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/Power-Entry/__init|Power Entry Board (deprecated)]] — Original standalone Power Entry board
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-DC/__init|AC-DC Board (deprecated)]] — Original standalone AC-DC board

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial draft — decision to merge PE + AC-DC boards |
