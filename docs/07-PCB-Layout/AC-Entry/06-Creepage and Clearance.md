---
tags: [pdu, pcb-layout, ac-entry, creepage, clearance, safety, iec-62368, voltage-domain]
created: 2026-02-23
status: draft
---

# 06 — Creepage and Clearance

## 1. Purpose

This document defines the creepage and clearance requirements for the AC-ENTRY-04 board (~247×130 mm, 4L, 2 oz, vertical mount). With the scope reduction from AC-ENTRY-01 and the Architecture A migration (MCB removed to cabinet backplane), this board contains only **two voltage domains**: AC mains (zones P and A) and PE/control signals (S4 connector area). All HV-DC, DC bus, and DC output domains have moved to the [[07-PCB-Layout/PFC/__init|PFC Board]] (PFC-01).

The simplified voltage domain structure eliminates the need for PCB slots and dramatically reduces the creepage analysis complexity compared to the previous 4-domain AC-ENTRY-01 design.

## 2. Voltage Domains on AC-ENTRY-02

The board contains **two distinct voltage domains**:

| Domain | Zone(s) | Maximum Voltage | Reference |
|--------|---------|----------------|-----------|
| **AC Input (AC-PHASE)** | P, A | 530 VAC RMS (750 Vpk) | Grid mains |
| **PE / Control (PE-EARTH, LV-CTRL)** | All (PE pours), S4 connector area | 24 VDC max (SELV) | Chassis ground / protective earth |

> [!note] No HV-DC Domains
> Unlike the previous AC-ENTRY-01 design, there are no DC bus (920 V), DC output (1000 V), or switching node domains on this board. All high-voltage DC creepage analysis is now in the [[07-PCB-Layout/PFC/__init|PFC Board]] documentation.

## 3. Environmental Parameters

| Parameter | Value | Justification |
|-----------|-------|---------------|
| Pollution degree | PD2 | Indoor equipment, no conductive pollution |
| Material group | IIIb | Standard FR-4 (CTI 100-174 V) |
| Altitude | <=2000 m | No altitude derating |
| Overvoltage category | III | AC mains input |
| Insulation type | Reinforced (AC to PE) | Single-fault safety |

## 4. Creepage and Clearance Requirements

### 4.1 Summary Table

| Interface | Working Voltage | Insulation | Creepage (mm) | Clearance (mm) | Implementation |
|-----------|----------------|------------|---------------|----------------|----------------|
| AC phase to PE | 530 VAC | Reinforced | **10** | **6.4** | Copper keepout |
| AC phase to phase | 918 VAC (line-to-line) | Basic | **8** | **5** | Copper spacing between phase pours |
| AC phase to LV-CTRL | 530 VAC | Reinforced | **10** | **6.4** | Copper keepout; S4 signals separated |
| LV-CTRL to PE | 24 VDC | Functional | **1.0** | **0.5** | Standard trace/space |
| RELAY-CTRL to LV-CTRL | 24 VDC (coil) | Functional | **1.0** | **0.5** | Standard trace/space |
| RELAY-CTRL to AC-PHASE | 530 VAC | Reinforced | **10** | **6.4** | Relay coil traces well separated from AC pours |

### 4.2 No PCB Slots Required

The AC-ENTRY-02 board has a single high-voltage domain (AC mains). There are no boundaries between independent high-voltage sources (no DC bus vs. DC output boundary, no AC vs. DC bus boundary). Creepage requirements are met entirely by **copper keepout zones** — no routed PCB slots are needed.

This is a significant simplification compared to the AC-ENTRY-01 design, which required two PCB slots (Slot 1 at Zone A/B boundary, Slot 2 at Zone C/D boundary).

## 5. DRC Net Class Table

| Net Class | Nets Included | Min Creepage to PE (mm) | Min Creepage to AC-PHASE (mm) | Min Clearance to PE (mm) |
|-----------|---------------|------------------------|------------------------------|--------------------------|
| **AC-PHASE** | AC_L1, AC_L2, AC_L3 | 10 | 5 (phase-to-phase: 8) | 6.4 |
| **PE-EARTH** | PE, CHASSIS_GND | — (reference) | 10 | — |
| **LV-CTRL** | S4_SDA, S4_SCL, S4_nFAULT, LED_DRV | 1.0 | 10 | 0.5 |
| **RELAY-CTRL** | RELAY_DRV_A, RELAY_DRV_B, RELAY_DRV_C, +24V_COIL | 1.0 | 10 | 0.5 |

> [!note] Simplified Net Classes
> The previous AC-ENTRY-01 design had 8 net classes (HV-DC, DC-OUT, AC-PHASE, PE-EARTH, SW-NODE, GATE-HV, LV-CTRL, RELAY-CTRL). The AC-ENTRY-02 board requires only **4 net classes**. The HV-DC, DC-OUT, SW-NODE, and GATE-HV classes have moved to the PFC board DRC configuration.

## 6. Internal Layer Clearances

With a 4-layer stack-up and only AC-domain voltages:

| Layer Pair | Dielectric | Thickness (um) | Max Voltage Across | Min Clearance (mm) |
|-----------|-----------|-----------------|-------------------|-------------------|
| L1 to L2 | Prepreg | 200 | 530 VAC (AC phase to GND) | 0.5 |
| L3 to L2 | Core (top half) | 400 | 24 VDC (signal to GND) | 0.2 |
| L3 to L4 | Prepreg | 200 | 530 VAC (signal near AC return) | 0.5 |

> [!warning] L3 Signal Routing Near AC Pours
> Signal traces on L3 (S4 connector, relay control) must maintain 0.5 mm internal clearance from any AC-PHASE copper on L4 beneath them. Route L3 signals in the board edge area where L4 carries only PE/ground connections, not AC phase pours.

## 7. Board Edge Clearances

| Rule | Requirement |
|------|-------------|
| Copper to board edge (all layers) | >=0.5 mm |
| AC-PHASE copper to board edge | >=2.0 mm (creepage to chassis/mounting hardware) |
| PE bond pad location | Within 10 mm of mounting hole for short chassis connection |

## 8. Conformal Coating

| Zone | Coating Required | Rationale |
|------|-----------------|-----------|
| Zone P (AC pours, NTC pads, relay pads) | **Yes** — AC domain | Prevent tracking at 530 VAC across pollution |
| Zone A (CM choke pads, X/Y cap pads) | **Yes** — AC domain | Same |
| S4 connector area (signals, LED pads) | Optional | SELV domain, low voltage |

Conformal coating (acrylic or polyurethane, 25-75 um) over AC-domain copper effectively increases creepage by providing a pollution barrier. However, all creepage distances are designed for **uncoated** requirements per IEC 62368-1 — the coating provides additional margin only.

## 9. Design Review Checklist

- [ ] DRC net classes configured: AC-PHASE, PE-EARTH, LV-CTRL, RELAY-CTRL
- [ ] AC phase-to-PE creepage >=10 mm verified on all layers
- [ ] AC phase-to-phase creepage >=8 mm verified
- [ ] Relay coil traces (RELAY-CTRL) maintain >=10 mm from AC-PHASE copper
- [ ] S4 connector signal traces maintain >=10 mm from AC-PHASE copper
- [ ] No copper within 0.5 mm of any board edge
- [ ] Internal clearance L1/L4 to L2/L3 >=0.5 mm for AC-to-PE boundaries
- [ ] PE bond pad connected to mounting hardware with short, wide trace
- [ ] No PCB slots required (confirmed single HV domain)
- [ ] Conformal coating specified for Zones P and A

## 10. Cross-References

- [[07-PCB-Layout/AC-Entry/__init]] — Board overview and voltage domains
- [[07-PCB-Layout/AC-Entry/01-Stack-Up and Layer Assignment]] — Prepreg thickness for internal clearance
- [[07-PCB-Layout/AC-Entry/04-Thermal Layout]] — Component placement affects creepage paths
- [[07-PCB-Layout/AC-Entry/00-Merger Rationale]] — Partial un-merger rationale
- [[07-PCB-Layout/PFC/__init|PFC Board]] — HV-DC creepage analysis (moved content)

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial draft — expanded creepage for merged board with 4 voltage domains and 2 PCB slots |
| 0.2 | 2026-02-24 | Manas Pradhan | Rewritten for AC-ENTRY-02 scope — simplified to 2 voltage domains (AC + PE); removed zones B/C/D, PCB slots, HV-DC/DC-OUT/SW-NODE/GATE-HV net classes |
