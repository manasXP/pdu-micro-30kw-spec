---
tags: [pdu, pcb-layout, ac-entry, power-entry, emi, relay]
created: 2026-02-23
status: draft
aliases: [AC-Entry Board, AC-ENTRY-04]
---

# AC-Entry Board — AC Input Protection + EMI Filter

## 1. Overview

The AC-Entry board (AC-ENTRY-04) handles the AC-side front-end: mains entry, inrush protection (NTC + bypass relay), and two-stage EMI filtering. The former Zone MCB (D-curve 63A DIN-rail MCB) has been removed — per-module overcurrent protection is now provided by the cabinet backplane (see [[13-Cabinet Backplane Design]]). The board is a reduced-scope redesign of the former AC-ENTRY-03, which also carried the MCB.

The board mounts vertically within the cabinet module slot and serves as an **air baffle** separating the cool intake plenum from the power zone.

> [!note] Controller Piggyback Eliminated
> The former Controller board (CTRL-01) piggyback mount has been removed. The custom controller is replaced by two MA330049 PIMs on the PFC and DAB boards respectively. The AC-Entry board no longer carries any controller hardware. Relay drive signals arrive via the S4' harness from the PFC board. See [[00-Board Partitioning]] for the updated architecture.

See [[07-PCB-Layout/AC-Entry/00-Merger Rationale|00-Merger Rationale]] (with un-merger addendum) for the full trade-off history.

## 2. Board Summary

| Parameter | Value |
|-----------|-------|
| Board designation | AC-ENTRY-04 |
| Function | AC input protection + EMI filter |
| Board dimensions | **~247 x 130 mm** |
| Layer count | 4 |
| Copper weight | L1/L4: **2 oz** (power); L2/L3: 1 oz (signal/ground) |
| Minimum trace/space | 0.15 mm / 0.15 mm (signal); power per IPC-2152 |
| Minimum via drill | 0.3 mm |
| Surface finish | ENIG |
| Board thickness | ~1.6 mm (4-layer, 2 oz outer) |
| Material | FR-4 Tg 170 minimum |
| Mounting | Vertical, behind rear panel |

## 3. Functional Zones

The board is organized into two zones arranged along the power flow path:

```
               AC-ENTRY-04 — ~247 x 130 mm (vertical mount)
┌────────────────┬────────────────────┐
│  Zone P        │  Zone A            │
│  Power Entry   │  EMI Filter        │
│  ~55mm         │  ~42mm             │
│                │                    │
│  P1a backplane │  CM choke1         │
│  connector     │  CM choke2         │
│  NTCs          │  X/Y caps          │
│  Relays        │  MOVs              │
│  S4 conn       │  Discharge → P1b   │
└────────────────┴────────────────────┘
  ^ P1a                    ^ P1b
  AC mains in         AC out to PFC
  (from cabinet       (bus bar)
   backplane)
```

### 3.1 Zone P — Power Entry (~55 mm)

Houses the AC mains entry point, inrush limiting, and bypass relays.

| Component | Specification | Qty | Reference |
|-----------|--------------|-----|-----------|
| AC input connector (P1a) | 3P+PE, 60 A, blind-mate backplane connector | 1 | [[00-Board Partitioning]], [[13-Cabinet Backplane Design]] |
| NTC thermistors | 10 Ohm @ 25 C, disc >=15 mm, 150 J rated | 3 | [[08-Power-On Sequence and Inrush Management]] |
| Bypass relay | Panasonic HE1AN-Q-DC24V, 60 A, 600 VAC, N.O., 24 VDC coil | 3 | [[08-Power-On Sequence and Inrush Management]] |
| RC snubbers | 100 Ohm + 47 nF, 630 VAC, across relay contacts | 3 sets | [[08-Power-On Sequence and Inrush Management]] |
| Relay coil drivers | N-channel MOSFET + flyback diode, 24 VDC | 1 | — |
| Signal connector (S4) | Molex Micro-Fit 3.0, 6-pin | 1 | To Controller board (relay drives only; pin 4 = NC spare) |
| Input landing pads | From P1a, 3-phase + PE | — | — |

**Current path:** Mains -> P1a -> NTC -> relay contact (bypasses NTC when closed) -> copper pour on L1/L4 -> Zone A EMI filter.

### 3.2 Zone A — EMI Filter (~42 mm)

Two-stage common-mode/differential-mode EMI filter.

| Component | Specification | Qty |
|-----------|--------------|-----|
| CM choke (stage 1) | 3.3 mH nanocrystalline | 1 |
| CM choke (stage 2) | 1.0 mH MnZn ferrite | 1 |
| X-capacitors | 2.2 uF X2, metallized film | 3 |
| Y-capacitors | 10 nF Y2 ceramic | 6 |
| MOVs | 460 VAC rated, per phase to PE | 3 |
| Discharge resistors | 1 MOhm, across X-caps | 3 |

### ~~3.3 Zone MCB — REMOVED~~

> [!warning] Zone MCB Eliminated (Architecture A)
> The D-curve 63A 3-pole MCB has been removed from the AC-Entry board. Per-module overcurrent protection is now provided by the cabinet backplane (one MCB per slot). See [[13-Architecture A Trade Study]] and [[13-Cabinet Backplane Design]]. Board redesignated from AC-ENTRY-03 to AC-ENTRY-04, shrinking from ~280mm to ~247mm.

**Current path (updated):** EMI filter output -> P1b bus bar pads -> P1b bus bar -> PFC board.

## 4. Connectors

| Connector | Function | Rating | Notes |
|-----------|----------|--------|-------|
| P1a | AC mains input (from cabinet backplane) | 3P+PE, 530 VAC, 60 A, blind-mate connector | Backplane-mating; see [[13-Cabinet Backplane Design]] |
| P1b | AC output to PFC board | 3-phase 60 A, bus bar landing pads | ~80-120 mm bus bar to PFC-01 |
| S4' | Signal input from PFC board | Molex Micro-Fit 3.0, 4-pin | Relay drives only (3× relay + GND); from PFC PIM GPIO via PFC board; ~100–150 mm harness |
| P6 | 24V DC bus input | Molex Micro-Fit 3.0, 2-pin | From WDR-120-24 DIN-rail PSU; powers relay coils (3× HE1AN-Q-DC24V, ~7.5 W) |
| PE stud | Chassis bond | M4, bonded to chassis | — |

## 5. No PCB Slots Required

With zones B, C, and D removed, all remaining content is in the AC mains voltage domain (same voltage class). There are no DC bus or DC output domains on this board, so no inter-zone PCB slots are needed for reinforced insulation.

## 6. Controller Piggyback Mount — REMOVED

> [!warning] Section Archived
> The Controller piggyback mount has been eliminated. The former CTRL-01 board is replaced by two MA330049 PIMs on the PFC and DAB boards. The 4× M3 standoff mounting holes on the AC-Entry board back face are no longer needed for this purpose (may be repurposed or removed in AC-ENTRY-04).
>
> See [[00-Board Partitioning]] and [[MA330049-PIM-Evaluation]] for the replacement architecture.

## 7. Key Design Parameters

| Parameter | Target | Reference |
|-----------|--------|-----------|
| AC input voltage | 260-530 VAC (750 Vpk) | [[__init]] |
| AC input current | Up to 60 A per phase | [[__init]] |
| Creepage AC input to PE | 10 mm (IEC 62368-1, reinforced, PD2, IIIb) | [[07-PCB-Layout/AC-Entry/06-Creepage and Clearance|06-Creepage and Clearance]] |
| EMI filter to board edge | >=10 mm | [[07-PCB-Layout/AC-Entry/05-EMI-Aware Layout|05-EMI-Aware Layout]] |
| Input current path | 60 A through 2 oz copper pour | IPC-2152 |

> [!note] No DC Domains
> This board no longer carries any DC bus or DC output voltage domain. All creepage and clearance analysis is simplified to the AC mains domain vs. PE only.

## 8. Thermal Considerations

| Zone | Heat Source | Power (W) | Duty | Cooling |
|------|-----------|----------|------|---------|
| P | NTC thermistors (3x) | ~200 W peak (transient) | ~3 s at startup | Self-heating; bypassed after pre-charge |
| P | Bypass relay coils (3×) | ~7.5 W total (~2.5 W each) | Continuous after T2 | Natural convection + forced airflow in intake plenum; 24V coils from P6 |
| A | EMI filter core loss | <5 W | Continuous | Natural convection in intake plenum |
**Total steady-state dissipation:** ~30.5 W (relay coils 7.5 W, EMI filter core loss, PCB I²R).

No heatsink is needed. The board sits in the intake plenum with natural convection cooling.

## 9. Design Constraints

> [!warning] Critical Layout Constraints
> - L2 (inner ground plane) must remain **continuous and unbroken** across the entire board — no routing, no splits, no thermal relief.
> - EMI filter zone (A) must be separated from Zone P by a **double-row stitching via fence**.
> - 2 oz outer copper handles 60 A with ~30 mm pour width per IPC-2152.
> - P1a backplane connector pads must accommodate blind-mate alignment tolerances.

## 10. Document Index

1. **[[07-PCB-Layout/AC-Entry/00-Merger Rationale|00-Merger Rationale]]** — Original merger trade-off analysis, with un-merger addendum explaining the scope reduction to AC-ENTRY-02.

2. **[[07-PCB-Layout/AC-Entry/01-Stack-Up and Layer Assignment|01-Stack-Up and Layer Assignment]]** — Rewritten for 4-layer, 2 oz outer stack-up; smaller board dimensions.

3. **[[07-PCB-Layout/AC-Entry/02-Power Loop Analysis|02-Power Loop Analysis]]** — Simplified: no PFC commutation loop on this board; covers relay/NTC current paths only.

4. **[[07-PCB-Layout/AC-Entry/03-Gate Driver Layout|03-Gate Driver Layout]]** — Content moved to PFC board (PFC-01). No gate drivers on AC-Entry anymore. Retained as redirect.

5. **[[07-PCB-Layout/AC-Entry/04-Thermal Layout|04-Thermal Layout]]** — Simplified: EMI filter + relay heat only; no module heatsink.

6. **[[07-PCB-Layout/AC-Entry/05-EMI-Aware Layout|05-EMI-Aware Layout]]** — Updated for vertical orientation; no switching nodes on this board.

7. **[[07-PCB-Layout/AC-Entry/06-Creepage and Clearance|06-Creepage and Clearance]]** — Simplified: single voltage domain (AC mains vs. PE); no DC bus or DC output domains.

## 11. Related Documents

- [[07-PCB-Layout/PFC/__init|PFC Board (PFC-01)]] — Receives zones B, C, D from former AC-ENTRY-01
- [[00-Board Partitioning]] — 5-board architecture overview
- [[05-EMI Filter Design]] — EMI filter component selection
- [[08-Power-On Sequence and Inrush Management]] — NTC, relay, and MCB startup sequence
- [[10-Mechanical Integration]] — Vertical mount details, intake plenum layout
- [[11-AC Neutral Omission Rationale]] — Why the AC input is 3-wire + PE with no neutral

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial draft — merged Power Entry + AC-DC into AC-ENTRY-01 |
| 0.2 | 2026-02-24 | Manas Pradhan | Major scope reduction: AC-ENTRY-02 retains zones P+A+MCB only; zones B/C/D moved to PFC-01; 4L 2oz stack-up; vertical mount; controller piggyback; S4 reduced to 6-pin |
| 0.3 | 2026-02-26 | Manas Pradhan | Controller piggyback eliminated (CTRL-01 replaced by dual PIMs). Board redesignated AC-ENTRY-03. S4 replaced by S4' (4-pin, from PFC board ~100-150mm). Removed §6 piggyback mount details. |
| 0.4 | 2026-02-26 | Manas Pradhan | **Architecture A migration:** Zone MCB removed (MCB moved to cabinet backplane). Board redesignated AC-ENTRY-04, shrunk from ~280mm to ~247mm. P1a changed from panel-mount M6 studs to backplane-mating connector. Module is now open-frame sub-assembly. See [[13-Architecture A Trade Study]]. |
