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

These two boards were connected by the **P1b internal harness** — a 3-phase, 60 A wire harness or connector carrying post-NTC/relay AC from the Power Entry board to the AC-DC board's EMI filter.

## 2. Motivation for Merger

### 2.1 P1b Harness Drawbacks

The P1b interface introduced several costs with limited benefit:

| Issue                | Impact                                                                  |
| -------------------- | ----------------------------------------------------------------------- |
| Connector cost       | ~$8–12 per connector pair (Molex MegaFit or equivalent, 60 A rated)     |
| Harness cost         | ~$5–8 per harness (3× 10 AWG wires, crimped terminals, sleeved)         |
| Contact resistance   | ~0.3 mΩ per contact × 3 phases × 60² A = **~3.2 W** contact loss        |
| Assembly time        | ~5 minutes per unit (wire routing, connector mating, strain relief)     |
| Parasitic inductance | ~10–15 nH per wire (200 mm length), adds to EMI filter output impedance |
| Failure mode         | Loose connectors or fretting corrosion under vibration                  |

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

The original 5-board split was motivated by three concerns. The merger addresses each:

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
- [[10-Mechanical Integration]] — Enclosure layout with merged AC-Entry board

## 6. Superseded By

> [!warning] Superseded
> The AC-ENTRY-01 merged board (sections 1–5 above) has been partially un-merged for the 3U rack design. See section 7 below for the current architecture.

## 7. Addendum: Partial Un-Merger for 3U Rack Design

### 7.1 Motivation

The 4-board merged AC-Entry design (AC-ENTRY-01, 300×180 mm, 6L, 3 oz) assumed a horizontal board layout where the PFC power stage, DC bus caps, and DC output contactor could share the same PCB and heatsink mounting surface. The transition to a **3U rack-mount enclosure** changes the mechanical constraints:

- The AC-Entry board is now **vertically mounted** in the intake plenum, perpendicular to the airflow direction.
- A vertical board cannot mount to a heatsink — the PFC power stage (Vienna module, ~400–600 W dissipation) requires direct heatsink contact for thermal extraction.
- Only low-power, low-dissipation AC-domain components are suitable for a vertical board without heatsink mounting.

### 7.2 What Changed

The merged AC-ENTRY-01 has been **partially un-merged** into two boards:

| Board | Designation | Dimensions | Stack-Up | Zones | Content |
|-------|-------------|-----------|----------|-------|---------|
| **AC-Entry** | **AC-ENTRY-02** | ~280×130 mm | 4L, 2 oz | P + A + MCB | AC input protection (NTC, bypass relays), EMI filter (CM choke, X/Y caps), MCB interface |
| **PFC** | **PFC-01** | 250×180 mm | 6L, 3 oz | B + C + D | Vienna PFC module, snubber/decoupling, DC bus caps, DC output contactor — heatsink-mounted |

### 7.3 P1b Bus Bar Returns (Improved)

The original P1b harness (§2.1) was 200 mm of wire with ~10–15 nH parasitic inductance per phase. In the 3U rack design, the AC-Entry and PFC boards are physically close (vertically adjacent), connected by a **shortened bus bar** (~80–120 mm):

| Parameter | Original P1b Harness | AC-ENTRY-01 (Merged) | AC-ENTRY-02 → PFC-01 Bus Bar |
|-----------|---------------------|---------------------|-------------------------------|
| Length | ~200 mm | 0 (copper pour) | ~80–120 mm |
| Parasitic inductance | ~10–15 nH | ~2 nH | **~5–8 nH** |
| Contact resistance | ~0.3 mΩ per phase | 0 | ~0.1 mΩ (bolted bus bar) |
| Cost | ~$15–20 (connector + harness) | $0 | ~$5–8 (bus bar + hardware) |

The shortened bus bar actually **improves** on the original 5-board P1b harness design — roughly half the length and less than half the parasitic inductance. The merger analysis concerns about harness parasitics (§2.1) are substantially mitigated even though a physical interconnect returns.

### 7.4 What Stays on AC-ENTRY-02

| Zone | Components | Dissipation |
|------|-----------|-------------|
| **P** (Power Entry) | P1a input studs, 3× NTC inrush limiters, 3× bypass relays | ~5 W steady-state (relay coils), ~200 W transient (NTC, 3 s) |
| **A** (EMI Filter) | CM choke, X-caps, Y-caps | ~15 W (CM choke core loss) |
| **MCB** | Miniature circuit breaker interface, S4 connector (control signals), indicator LEDs | Negligible |

Total steady-state dissipation: ~20 W — easily handled by natural convection in the intake plenum with no heatsink.

### 7.5 What Moves to PFC-01

All high-power content that requires heatsink mounting:
- Vienna PFC module (MSCSM120VR1M16CTPAG) and gate drivers
- Snubber/decoupling capacitor arrays
- DC bus electrolytic capacitors
- DC output contactor (TE EV200)
- P2 and P3a/P3b power connectors

See [[07-PCB-Layout/PFC/__init|PFC Board]] documentation for the PFC-01 board design.

### 7.6 Updated Board Architecture

The PDU now uses a **5-board architecture** (3U rack variant):

| Board | Designation | Function |
|-------|-------------|----------|
| **AC-Entry** | AC-ENTRY-02 | AC input protection + EMI filter + MCB (vertical, no heatsink) |
| **PFC** | PFC-01 | Vienna PFC + DC bus + DC output contactor (heatsink-mounted) |
| **DC-DC** | DC-DC-01 | DAB DC-DC converter (heatsink-mounted) |
| **Controller** | CTRL-01 | dsPIC33CH512MP506, CAN, signal conditioning |
| **Aux PSU** | AUX-01 | Isolated gate drives, logic power, fan supply |

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial draft — decision to merge PE + AC-DC boards |
| 0.2 | 2026-02-24 | Manas Pradhan | Addendum: partial un-merger for 3U rack design — AC-ENTRY-01 → AC-ENTRY-02 (P+A+MCB) + PFC-01 (B+C+D) |
