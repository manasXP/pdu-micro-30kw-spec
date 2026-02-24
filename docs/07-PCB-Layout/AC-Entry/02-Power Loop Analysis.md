---
tags: [pdu, pcb-layout, ac-entry, power-loop, ac-current-path]
created: 2026-02-23
status: draft
---

# 02 — Power Loop Analysis

## 1. Purpose

This document analyzes the AC-domain current paths on the AC-ENTRY-02 board. Unlike the previous AC-ENTRY-01 design, this board contains **no high-frequency switching loops** — all Vienna PFC commutation loop analysis has moved to the [[07-PCB-Layout/PFC/__init|PFC Board]] (PFC-01) documentation.

The AC-ENTRY-02 board carries only **50/60 Hz mains-frequency current** through three functional paths:

1. NTC inrush current path (Zone P)
2. Bypass relay current path (Zone P)
3. EMI filter current flow (Zone A)
4. MCB current path (Zone MCB)

These are low-frequency AC paths with no high dI/dt commutation concerns. The design priorities are **low resistive loss** (I squared R) and **adequate copper sizing** per IPC-2152, rather than minimizing loop inductance or parasitic capacitance.

## 2. Current Path 1 — NTC Inrush Limiting (Zone P)

### 2.1 Path Description

During initial power-on (state T1 in the power-on sequence), AC mains current flows through the NTC thermistors for inrush current limiting:

```
    P1a input studs (L1, AC Phase A/B; L4, Phase C)
         |
         +-- NTC thermistor (series, per phase)
         |
         +-- To Zone A (EMI filter input)
```

### 2.2 Electrical Characteristics

| Parameter | Value | Notes |
|-----------|-------|-------|
| Peak inrush current | Up to 60 A per phase | Limited by NTC cold resistance |
| Duration | ~3 seconds | Self-limiting as NTC heats |
| Frequency | 50/60 Hz | Mains frequency only |
| dI/dt | ~27 kA/s (at 60 A, 60 Hz) | Six orders of magnitude below SiC switching |
| NTC steady-state resistance | ~0.01 ohm (hot) | Bypassed by relay after T2 |

### 2.3 Layout Requirements

| Rule | Requirement | Rationale |
|------|-------------|-----------|
| Copper pour width | >=35 mm per phase (L1, 2 oz) | IPC-2152 for 60 A at 30 C rise |
| NTC pad connections | Direct connect, no thermal relief | Minimize contact resistance |
| NTC-to-relay trace length | Minimize (<30 mm preferred) | Reduce I squared R during inrush |
| Phase separation | >=10 mm between phase pours | Creepage to PE (see [[07-PCB-Layout/AC-Entry/06-Creepage and Clearance]]) |

## 3. Current Path 2 — Bypass Relay (Zone P)

### 2.1 Path Description

After the inrush period (state T2), the bypass relays (Panasonic HE1AN or equivalent) close to short across the NTCs, providing a low-resistance AC path:

```
    P1a input studs
         |
         +-- NTC thermistor (bypassed)
         |       |
         +-------+-- Bypass relay contacts (closed)
                 |
                 +-- To Zone A (EMI filter input)
```

### 3.2 Electrical Characteristics

| Parameter | Value | Notes |
|-----------|-------|-------|
| Steady-state current | Up to 60 A per phase | Continuous during operation |
| Relay contact resistance | <0.5 m-ohm | Per relay datasheet |
| Relay coil power | ~2.5 W per relay (7.5 W total, 24V coils from P6) | Continuous when energized |
| Contact I squared R loss | <1.8 W per phase | 60 squared A times 0.5 m-ohm |

### 3.3 Layout Requirements

| Rule | Requirement | Rationale |
|------|-------------|-----------|
| Relay pad copper pour | >=35 mm width on L1 | IPC-2152 for 60 A |
| Relay-to-NTC trace | Short, wide copper pour | Parallel path for bypass |
| Relay coil traces | L3 signal layer, standard width | Low-current drive from S4 (logic) + 24V power from P6 |
| Relay mounting | Through-hole pads with solid copper connection | Mechanical stability, low contact R |

## 4. Current Path 3 — EMI Filter (Zone A)

### 4.1 Path Description

Post-relay AC current flows through the EMI filter (CM choke and X/Y capacitor network) before exiting the AC-ENTRY-02 board via the P1b bus bar to the PFC board:

```
    From Zone P (post-relay)
         |
         +-- CM choke (3-phase, wound on common core)
         |
         +-- X-caps (phase-to-phase, differential filtering)
         |
         +-- Y-caps (phase-to-PE, common-mode filtering)
         |
         +-- P1b bus bar pads (output to PFC-01 board)
```

### 4.2 Electrical Characteristics

| Parameter | Value | Notes |
|-----------|-------|-------|
| Current | Up to 60 A per phase | Full load continuous |
| CM choke impedance | High at switching frequency harmonics | Transparent at 50/60 Hz fundamental |
| CM choke core loss | ~15 W | Nanocrystalline or ferrite core at PFC switching harmonics |
| X-cap ESR loss | <1 W total | Low-loss film capacitors |
| Y-cap leakage | <3.5 mA per IEC 62368-1 | Safety requirement |

### 4.3 Layout Requirements

| Rule | Requirement | Rationale |
|------|-------------|-----------|
| CM choke pad connections | >=35 mm pour width on L1/L4 | 60 A per phase |
| Y-cap return to PE | Short, wide trace to L2 GND plane | Low-impedance CM return |
| X-cap placement | Adjacent to CM choke output | Short differential path |
| P1b bus bar pads | >=35 mm pour width, bolted connection | 60 A per phase output to PFC board |
| CM choke to P1b distance | Minimize (<50 mm) | Reduce post-filter trace length |

## 5. Current Path 4 — MCB Interface (Zone MCB)

### 5.1 Path Description

The miniature circuit breaker (MCB) provides over-current protection. It is in series with the AC path:

```
    From Zone A (EMI filter output)
         |
         +-- MCB terminals (series protection)
         |
         +-- P1b bus bar pads (or direct to relay)
```

### 5.2 Layout Requirements

| Rule | Requirement | Rationale |
|------|-------------|-----------|
| MCB terminal pads | >=35 mm pour width | 60 A continuous |
| MCB contact resistance | Per MCB datasheet | Typically <1 m-ohm |
| MCB mounting | Through-hole or panel-mount with PCB terminal connections | Mechanical robustness |

## 6. Resistive Loss Budget

All current paths on the AC-ENTRY-02 board are low-frequency (50/60 Hz). The primary concern is resistive (I squared R) loss, not loop inductance:

| Path Segment | Length (mm) | Pour Width (mm) | Cu Weight | Current (A) | Resistance (m-ohm) | Loss (W) |
|-------------|------------|----------------|-----------|-------------|-------------------|----------|
| P1a to NTC (L1, Phase A) | ~20 | 35 | 2 oz | 60 | 0.14 | 0.5 |
| NTC to relay (L1, Phase A) | ~15 | 35 | 2 oz | 60 | 0.11 | 0.4 |
| Relay to CM choke (L1, Phase A) | ~30 | 35 | 2 oz | 60 | 0.21 | 0.8 |
| CM choke to P1b pads (L1, Phase A) | ~30 | 35 | 2 oz | 60 | 0.21 | 0.8 |
| Phase C path (L4) | ~95 | 35 | 2 oz | 60 | 0.67 | 2.4 |
| **Total per phase (A or B)** | ~95 | — | — | 60 | ~0.67 | ~2.4 |
| **Total 3-phase** | — | — | — | — | — | **~7.2** |

> [!note] Acceptable Loss
> The ~7 W total PCB copper loss on the AC-ENTRY-02 board is modest and well within the thermal budget for a vertically mounted board cooled by intake plenum airflow. Using L1 and L4 in parallel for the same phase could halve the loss where board width permits.

## 7. P1b Bus Bar Parasitic Inductance

The P1b bus bar (~80–120 mm) connecting AC-ENTRY-02 to PFC-01 has an estimated parasitic inductance of ~5–8 nH per phase. This is at the EMI filter output (post-CM choke) and affects the filter's output impedance at high frequencies:

| Parameter | Value |
|-----------|-------|
| Bus bar length | ~80–120 mm |
| Estimated inductance | ~5–8 nH per phase |
| Impact | Adds series impedance at PFC switching frequency harmonics |
| Mitigation | Acceptable — shorter than original 200 mm P1b harness (~10–15 nH) |

For detailed analysis of the P1b bus bar design, see [[07-PCB-Layout/PFC/__init|PFC Board]].

## 8. Vienna PFC Power Loop Analysis

> [!note] Content Moved
> The Vienna PFC commutation loop analysis (MOSFET turn-off loops, snubber decoupling, parasitic inductance budgets, voltage overshoot calculations) has moved to the [[07-PCB-Layout/PFC/__init|PFC Board]] documentation. The AC-ENTRY-02 board contains no switching devices and no high dI/dt current paths.

## 9. Cross-References

- [[07-PCB-Layout/AC-Entry/__init]] — Board overview and component list
- [[07-PCB-Layout/AC-Entry/01-Stack-Up and Layer Assignment]] — Stack-up for AC current paths
- [[07-PCB-Layout/AC-Entry/04-Thermal Layout]] — Copper pour thermal sizing
- [[07-PCB-Layout/AC-Entry/06-Creepage and Clearance]] — Phase-to-PE spacing requirements
- [[07-PCB-Layout/PFC/__init|PFC Board]] — Vienna PFC power loop analysis (moved content)
- [[08-PowerOn Sequence]] — NTC inrush and relay bypass timing

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to AC-Entry board; added Zone P impact note; updated cross-references |
| 0.3 | 2026-02-24 | Manas Pradhan | Rewritten for AC-ENTRY-02 scope — removed all Vienna PFC commutation loop analysis (moved to PFC board); retained only 50/60 Hz AC current paths |
