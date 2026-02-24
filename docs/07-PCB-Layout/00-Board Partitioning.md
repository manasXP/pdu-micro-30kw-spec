---
tags: [PDU, PCB, architecture, multi-board]
created: 2026-02-22
status: draft
---

# 00 – Board Partitioning: Multi-Board Architecture

> [!summary] Overview
> The 30 kW PDU is split into **4 separate PCBs** interconnected by power bus bars and signal harnesses. This document defines the rationale for the split, the physical interfaces between boards, and the connector/harness specifications.
>
> Previously a 5-board design, the Power Entry and AC-DC boards have been merged into a single **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry board]]** (AC-ENTRY-01). See [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/00-Merger Rationale|Merger Rationale]] for the trade-off analysis.

## 1. Rationale for 4-Board Architecture

| Driver | Single-Board Problem | Multi-Board Solution |
|--------|----------------------|----------------------|
| Thermal zoning | PFC and DC-DC hot spots on one board create thermal cross-coupling | Separate heatsink mounting per power board; independent airflow zones |
| EMI isolation | High dV/dt switching nodes couple into sensitive analog/digital circuits | Controller board physically separated from power stages |
| Voltage domain separation | AC input (530 VAC), DC bus (920 VDC), and output (1000 VDC) require careful creepage management | AC-Entry board uses PCB slots between voltage domains; DC-DC board handles primary-secondary isolation |
| Serviceability | Single 455×300 mm board is expensive to rework or replace | Individual boards can be swapped independently |
| Stacking modularity | 5-module 150 kW system needs identical power stages | Power boards are standardized; controller can vary per application |

> [!note] Merger of Power Entry and AC-DC Boards
> The original 5-board architecture included a separate Power Entry board for wear item isolation (relays, contactor). Analysis showed that relay life (100k ops) and contactor life (10k ops) exceed scheduled service intervals for commercial EV chargers. The P1b harness connecting the two boards added cost (~$15–20), contact losses (~1.5 W), and parasitic inductance (~12 nH). These factors justified merging into a single AC-Entry board. See [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/00-Merger Rationale|Merger Rationale]].

## 2. Board Summary

| PCB | Function | Layer Count | Estimated Size (mm) | Cu Weight |
|-----|----------|-------------|----------------------|-----------|
| **[[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init\|AC-Entry]]** | AC input protection (NTC, bypass relay), EMI filter, Vienna PFC, DC bus caps, DC output contactor | 6 | 300 × 180 | 3 oz outer, 2 oz inner power, 1 oz signal |
| **DC-DC** | DAB DC-DC converter — primary bridges, transformers, secondary bridges, output caps | 6 | 250 × 180 | 2 oz (4 oz power layers optional) |
| **Controller** | dsPIC33CH512MP506, CAN bus, analog signal conditioning, OCPP/ISO 15118 | 4 | 120 × 100 | 1 oz |
| **Aux PSU** | Isolated supplies — gate drives (+18 V/−5 V), logic (3.3 V/5 V), fan (12 V), standby | 4 | 100 × 80 | 1 oz (2 oz for power rails) |

## 3. Mechanical Arrangement

```
┌───────────────────────────────────────────────────────────────────┐
│  ENCLOSURE (1U or 2U rack-mount, forced-air cooled)               │
│                                                                   │
│  ┌─────────────────────────────────┐  P2      ┌────────────┐     │
│  │         AC-Entry Board          │ =======> │  DC-DC     │     │
│  │  AC-ENTRY-01 (300 × 180 mm)    │  920VDC  │  Board     │     │
│  │                                 │  40A     │            │     │
│  │  AC In(P1a)  [PFC]  DC Out(P3b)│          │       P3a  │     │
│  │              [EMI]        ←──────────────────── 100A ──┘     │
│  └──────┬──────────────────────────┘          └─────┬──────┘     │
│      S4 │ Harness    S1 │ Harness                   │ Harness   │
│         │               │                           │ S2        │
│         │          ┌────┴───────┐          ┌────────┴───────┐   │
│         │          │ Aux PSU    │ ←──3.3V── │ Controller     │   │
│         └─────────→│ Board      │ ──18V/─5V─│ Board          │   │
│                    │  (+24V coil)│   dsPIC33CH512MP506       │   │
│                    └────────────┘          └────────────────┘   │
│                                                                   │
│  ← Airflow direction (fan on exhaust side)                        │
└───────────────────────────────────────────────────────────────────┘
```

> [!note] AC-Entry Board Placement
> The AC-Entry board spans the left side of the enclosure (300 mm) with AC input (P1a) facing one panel edge and DC output (P3b) at the board's right end. Internal connections: P2 bus bar to DC-DC, P3a from DC-DC, S1 from Controller (PFC PWM), S4 from Controller (relay/contactor). The former P1b harness is eliminated — AC current flows through on-board copper pours.

## 4. Power Interfaces

### 4.1 P1a: AC Mains → AC-Entry Board (External Input)

| Pin | Signal | Rating | Connector |
|-----|--------|--------|-----------|
| 1 | L1 (Phase A) | 530 VAC, 60 A | M6 stud or high-current terminal block |
| 2 | L2 (Phase B) | 530 VAC, 60 A | M6 stud |
| 3 | L3 (Phase C) | 530 VAC, 60 A | M6 stud |
| 4 | PE (Protective Earth) | Safety ground | M6 stud, bonded to chassis |

> [!note] P1b Eliminated
> The former P1b harness (Power Entry → AC-DC, 3-phase 60 A internal) has been eliminated by the board merger. AC current flows from P1a through the NTCs and bypass relays in Zone P to the EMI filter in Zone A via on-board copper pours (L1 for Phases A/B, L5 for Phase C). This saves ~$15–20 and ~1.5 W per unit.

### 4.2 P2: AC-Entry Board → DC-DC Board (DC Bus)

> [!warning] Critical Interface
> This is a high-current, high-voltage bus bar connection. Parasitic inductance must be minimized (<5 nH) to avoid voltage overshoot on the DAB primary. The bus bar connects from Zone D of the AC-Entry board to the DC-DC board input.

| Pin | Signal | Rating | Implementation |
|-----|--------|--------|----------------|
| 1 | DC_BUS+ | 920 VDC, 40 A | Laminated bus bar, M4 bolted |
| 2 | DC_BUS− | 920 VDC, 40 A | Laminated bus bar, M4 bolted |
| 3 | DC_BUS_MID (optional) | Vienna midpoint | For balancing sense |

**Bus bar specification:**
- Material: Copper, 2 mm thick, tin-plated
- Width: ≥20 mm (for 40 A with <30°C rise)
- Laminated pair (+ and − sandwiched with 0.2 mm Kapton) for low inductance
- Length: ≤80 mm between boards

### 4.3 P3a: DC-DC Board → AC-Entry Board (Internal, Pre-Contactor)

| Pin | Signal | Rating | Connector |
|-----|--------|--------|-----------|
| 1 | DC_PRE_CONT+ | 150–1000 VDC, 100 A | M8 stud or bus bar, 8 AWG min |
| 2 | DC_PRE_CONT− | 150–1000 VDC, 100 A | M8 stud or bus bar |

### 4.4 P3b: AC-Entry Board → DC Output (External)

DC output is routed through the output contactor (TE EV200) in Zone D of the [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry board]] before reaching the external connector.

| Pin | Signal | Rating | Connector |
|-----|--------|--------|-----------|
| 1 | DC_OUT+ | 150–1000 VDC, 100 A | M8 stud or Anderson SB175 |
| 2 | DC_OUT− | 150–1000 VDC, 100 A | M8 stud or Anderson SB175 |
| 3 | PE | Safety ground | M6 stud |

### 4.5 P4: Aux PSU Board → Power Boards (Gate Drive Power)

| Pin | Signal | Rating | Connector |
|-----|--------|--------|-----------|
| 1 | VDRV_AC+ | +18 V, 0.5 A (AC-Entry board) | Molex Micro-Fit 3.0, 4-pin |
| 2 | VNEG_AC | −5 V, 0.2 A (AC-Entry board) | — |
| 3 | VDRV_AC_RTN | Isolated return | — |
| 4 | Shield | Cable shield to PE | — |
| 5 | VDRV_DC+ | +18 V, 0.5 A (DC-DC board) | Molex Micro-Fit 3.0, 4-pin |
| 6 | VNEG_DC | −5 V, 0.2 A (DC-DC board) | — |
| 7 | VDRV_DC_RTN | Isolated return | — |
| 8 | Shield | Cable shield to PE | — |

> [!tip] Isolation Domains
> Each gate drive supply pair (VDRV/VNEG) is independently isolated from logic ground and from each other. The Aux PSU provides 2 isolated gate drive channels — one per power board.

### 4.6 P5: Aux PSU Board → Controller Board (Logic Power)

| Pin | Signal | Rating | Connector |
|-----|--------|--------|-----------|
| 1 | +5 V | 5 V, 1 A | Molex Micro-Fit 3.0, 4-pin |
| 2 | +3.3 V | 3.3 V, 0.5 A | — |
| 3 | GND | Logic ground | — |
| 4 | +12 V_FAN | 12 V, 2 A (fan supply) | — |

## 5. Signal Interfaces

### 5.1 S1: Controller → AC-Entry Board (PFC Control Harness)

6 HS-PWM signals for the Vienna Rectifier PFC (3 half-bridges × high/low). Connects to Zone B of the AC-Entry board.

| Pin | Signal | Type | Connector |
|-----|--------|------|-----------|
| 1 | PG1H (PFC Phase A High) | HS-PWM output, 3.3 V | Molex Pico-Lock, 12-pin |
| 2 | PG1L (PFC Phase A Low) | HS-PWM output, 3.3 V | — |
| 3 | PG2H (PFC Phase B High) | HS-PWM output, 3.3 V | — |
| 4 | PG2L (PFC Phase B Low) | HS-PWM output, 3.3 V | — |
| 5 | PG3H (PFC Phase C High) | HS-PWM output, 3.3 V | — |
| 6 | PG3L (PFC Phase C Low) | HS-PWM output, 3.3 V | — |
| 7 | I_SENSE_A | Analog, 0–3.3 V | Shielded pair |
| 8 | I_SENSE_B | Analog, 0–3.3 V | Shielded pair |
| 9 | I_SENSE_C | Analog, 0–3.3 V | Shielded pair |
| 10 | V_BUS_SENSE | Analog, 0–3.3 V | Shielded pair |
| 11 | FAULT_PFC | Open-drain, active low | — |
| 12 | GND_SENSE | Analog ground reference | — |

### 5.2 S2: Controller → DC-DC Board (DAB Control Harness)

The DAB topology requires PWM control for both primary and secondary full-bridge legs on each of the 3 phases. This yields 12 PWM signals (6 primary + 6 secondary) plus analog and fault — expanded to a 16-pin Pico-Lock connector (up from 10-pin for the former LLC design).

| Pin | Signal | Type | Connector |
|-----|--------|------|-----------|
| 1 | PG4H (DAB Ph1 Primary leg A High) | HS-PWM output, 3.3 V | Molex Pico-Lock, 16-pin |
| 2 | PG4L (DAB Ph1 Primary leg A Low) | HS-PWM output, 3.3 V | — |
| 3 | PG5H (DAB Ph1 Secondary leg A High) | HS-PWM output, 3.3 V, phase-shifted | — |
| 4 | PG5L (DAB Ph1 Secondary leg A Low) | HS-PWM output, 3.3 V, phase-shifted | — |
| 5 | PG6H (DAB Ph2 Primary High) | HS-PWM output, 3.3 V | — |
| 6 | PG6L (DAB Ph2 Primary Low) | HS-PWM output, 3.3 V | — |
| 7 | PG7H (DAB Ph2 Secondary High) | HS-PWM output, 3.3 V, phase-shifted | — |
| 8 | PG7L (DAB Ph2 Secondary Low) | HS-PWM output, 3.3 V, phase-shifted | — |
| 9 | PG8H (DAB Ph3 Primary High) | HS-PWM output, 3.3 V | — |
| 10 | PG8L (DAB Ph3 Primary Low) | HS-PWM output, 3.3 V | — |
| 11 | PG8_SEC_H (DAB Ph3 Secondary High) | HS-PWM output, 3.3 V, phase-shifted | — |
| 12 | PG8_SEC_L (DAB Ph3 Secondary Low) | HS-PWM output, 3.3 V, phase-shifted | — |
| 13 | V_OUT_SENSE | Analog, 0–3.3 V | Shielded pair |
| 14 | I_OUT_SENSE | Analog, 0–3.3 V | Shielded pair |
| 15 | FAULT_DAB | Open-drain, active low | — |
| 16 | GND_SENSE | Analog ground reference | — |

> [!note] S2 Pin Count Increase
> The DAB converter requires active switches on both primary and secondary bridges (12 PWM signals total), compared to 6 for the former LLC topology (3 primary half-bridges + 3 synchronous rectifier drives). The harness has been expanded from 10-pin to 16-pin Pico-Lock accordingly. If routing becomes congested, a secondary harness S2b may be introduced to split primary and secondary PWM groups.

### 5.3 S3: Controller → CAN Bus (External)

| Pin | Signal | Type | Connector |
|-----|--------|------|-----------|
| 1 | CAN_H | CAN 2.0B, 1 Mbps | DB-9 or M12 |
| 2 | CAN_L | CAN 2.0B, 1 Mbps | — |
| 3 | GND | CAN ground reference | — |
| 4 | Shield | Cable shield | — |

### 5.4 S4: Controller → AC-Entry Board (Relay/Contactor Control)

| Pin | Signal | Type | Connector |
|-----|--------|------|-----------|
| 1 | RELAY_A_DRV | 3.3 V logic (relay coil drive) | Molex Micro-Fit 3.0, 8-pin |
| 2 | RELAY_B_DRV | 3.3 V logic (relay coil drive) | — |
| 3 | RELAY_C_DRV | 3.3 V logic (relay coil drive) | — |
| 4 | CONT_DRV | 3.3 V logic (contactor coil drive) | — |
| 5 | CONT_AUX_FB | Digital input (contactor aux contact) | — |
| 6 | +24V_COIL | 24 VDC coil power from Aux PSU | — |
| 7 | PE_STATUS | Digital output (board health, optional) | — |
| 8 | GND | Signal ground reference | — |

> [!note] The S4 harness carries only low-current logic signals (pins 1–5, 7–8) and the 24 VDC coil supply (pin 6, ≤0.5 A). The N-channel MOSFET coil drivers reside in Zone P of the AC-Entry board, keeping high-current relay/contactor coil wiring local. See [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry Board]] for driver circuit details.

## 6. Harness Design Rules

> [!warning] EMI-Critical Routing
> Signal harnesses between controller and power boards carry HS-PWM signals (up to 500 kHz fundamental) adjacent to analog sense signals. Proper harness design is essential.

1. **PWM signals:** Use twisted pairs (signal + ground return) — impedance ~100 Ω
2. **Analog sense signals:** Use shielded twisted pairs with shield grounded at controller end only (avoids ground loops)
3. **Power harness cables:** ≥16 AWG for gate drive supplies, ≥12 AWG for fan/logic
4. **Harness length:** ≤200 mm between any two boards (minimize propagation delay and EMI pickup)
5. **Separation:** Maintain ≥20 mm between power bus bar and signal harness bundles
6. **Connector keying:** Each harness uses a unique connector keying to prevent mis-mating

## 7. Grounding Strategy

```
                    ┌─────────────┐
                    │  Chassis PE │ (single-point bond to enclosure)
                    └──────┬──────┘
                           │
     ┌─────────────────────┼───────────────────┐
     │                     │          │         │
┌────┴──────────┐    ┌────┴────┐ ┌────┴────┐
│ AC-Entry      │    │ DC-DC   │ │ Aux PSU │
│ Power GND     │    │ Power   │ │ Safety  │
│ (single PE    │    │ GND     │ │ GND     │
│  bond stud)   │    └─────────┘ └─────────┘
└───────────────┘                      │
                                 ┌─────┴──────┐
                                 │ Controller │
                                 │ Logic GND  │
                                 └────────────┘
```

- The AC-Entry board has a single PE bond stud (replacing the two separate PE bonds from the former Power Entry and AC-DC boards)
- Each power board has its own ground plane, bonded to chassis PE via a single low-impedance point (M4 stud)
- Controller logic GND connects to chassis through the Aux PSU board (single reference)
- No ground loops between boards — star topology from chassis PE
- Analog sense returns routed as dedicated wires in signal harness (not through power ground)

## 8. Design Verification Checklist

- [ ] Bus bar inductance P2 measured or simulated <5 nH
- [ ] All connector voltage ratings exceed working voltage + 20% margin
- [ ] Harness length ≤200 mm, separation from bus bar ≥20 mm
- [ ] Each isolation domain independently tested (hipot per IEC 62368-1)
- [ ] Connector keying prevents all possible mis-mating scenarios
- [ ] Thermal interface between boards and chassis validated (no air gaps)

> [!warning] Dimensional Conflict
> The board sizes listed in Section 2 (AC-Entry 300 × 180, DC-DC 250 × 180) exceed the 455 × 300 × 94 mm enclosure in all single-tier arrangements. A layout options analysis in [[10-Mechanical Integration - Layout Options]] evaluates 3 solutions and recommends a tiered shelf-bracket design (Option C): minor board trims (AC-Entry → 295 × 177, DC-DC → 247 × 180), 12 mm height increase (to 106 mm), and Controller/Aux PSU mounted on a shelf bracket above the DC-DC board.

## 9. Related Documents

- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry Board]] — Merged board: AC input protection + EMI filter + Vienna PFC + DC bus + DC output contactor
- [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/00-Merger Rationale|Merger Rationale]] — Why Power Entry and AC-DC boards were merged
- [[01-Topology Selection]] — Circuit topology that defines the power stages
- [[02-Magnetics Design]] — Transformer and inductor specs for DC-DC board
- [[04-Thermal Budget]] — Loss allocation per board, cooling requirements
- [[05-EMI Filter Design]] — EMI filter on AC-Entry board, separation rules
- [[06-Firmware Architecture]] — Control signals mapped to harness pinouts
- [[08-Power-On Sequence and Inrush Management]] — Startup sequence, NTC/relay/contactor specifications
- [[10-Mechanical Integration - Layout Options]] — Enclosure dimensional conflict analysis and resolution (tiered shelf-bracket layout)

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to dsPIC33CH512MP506 / DAB topology: DC-DC changed from LLC to DAB, S2 harness expanded to 16-pin for 12 DAB PWM signals, HRTIM references replaced with HS-PWM |
| 0.3 | 2026-02-23 | Manas Pradhan | Merged Power Entry + AC-DC → AC-Entry (AC-ENTRY-01): 5→4 board architecture, eliminated P1b harness, updated diagrams, grounding, connector numbering, and cross-references |
| 0.4 | 2026-02-24 | Manas Pradhan | Added dimensional conflict callout and cross-reference to [[10-Mechanical Integration - Layout Options]] |
