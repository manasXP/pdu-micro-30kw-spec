---
tags: [PDU, PCB, architecture, multi-board]
created: 2026-02-22
status: draft
---

# 00 – Board Partitioning: Multi-Board Architecture

> [!summary] Overview
> The 30 kW PDU is split into **4 PCBs plus a DIN-rail industrial PSU** (Meanwell WDR-120-24, replacing the former Aux PSU board) interconnected by power bus bars, signal harnesses, and a 24 VDC distribution bus. This document defines the rationale for the split, the physical interfaces between boards, and the connector/harness specifications.
>
> The AC-Entry board (formerly AC-ENTRY-01) has been partially un-merged: the Vienna PFC stage (Zone B), DC bus capacitors (Zone C), and DC output contactor (Zone D) have moved to a new dedicated **PFC board** (PFC-01). The AC-Entry board (AC-ENTRY-02) retains only Zones P+A — AC input protection (NTC, bypass relay) and EMI filter. This split is driven by the Option A 3U rack layout where the AC-Entry board mounts vertically as a rear-panel air baffle and cannot carry heavy power components requiring heatsink contact.

## 1. Rationale for Multi-Board Architecture

| Driver | Single-Board Problem | Multi-Board Solution |
|--------|----------------------|----------------------|
| Thermal zoning | PFC and DC-DC hot spots on one board create thermal cross-coupling | Separate heatsink mounting per power board; independent airflow zones |
| EMI isolation | High dV/dt switching nodes couple into sensitive analog/digital circuits | Controller board physically separated from power stages |
| Voltage domain separation | AC input (530 VAC), DC bus (920 VDC), and output (1000 VDC) require careful creepage management | PFC board uses PCB slots between voltage domains; DC-DC board handles primary-secondary isolation |
| Serviceability | A single large board is expensive to rework or replace | Individual boards can be swapped independently |
| Stacking modularity | 5-module 150 kW system needs identical power stages | Power boards are standardized; controller can vary per application |
| Vertical AC-Entry mounting | Option A 3U rack layout mounts AC-Entry vertically as an air baffle on the rear panel — board cannot carry heavy PFC components or contact a heatsink | PFC stage moved to a dedicated horizontal board on the heatsink; AC-Entry carries only low-power EMI filter and protection |

> [!note] Partial Un-Merger of AC-Entry Board
> Rev 0.3 merged the Power Entry and AC-DC boards into a single AC-Entry board (AC-ENTRY-01) to eliminate the P1b harness. The Option A 3U rack layout (see [[10-Mechanical Integration - Layout Options]]) mounts AC-Entry vertically on the rear panel as an air baffle, which precludes heatsink mounting for the Vienna PFC module. Zones B/C/D have therefore been split off to a new PFC board (PFC-01) that mounts horizontally on the shared heatsink alongside the DC-DC board.
>
> The P1b harness **returns** in a shorter form (~80–120 mm bus bar vs. the original ~200 mm), with lower parasitic inductance (~5–8 nH vs. ~12 nH original). The net cost increase of the shorter bus bar (~$8–12) is offset by the mechanical simplicity of the vertical AC-Entry mounting and improved thermal performance.

## 2. Board Summary

| PCB | Function | Layer Count | Estimated Size (mm) | Cu Weight |
|-----|----------|-------------|----------------------|-----------|
| **[[07-PCB-Layout/AC-Entry/__init\|AC-Entry]]** (AC-ENTRY-02) | AC input protection (NTC, bypass relay), EMI filter, DIN-rail MCB, Controller piggyback mount | 4 | ~280 x 130 | 2 oz |
| **PFC** (PFC-01) | Vienna PFC (MSCSM120VR1M16CTPAG), DC bus caps, DC output contactor | 6 | ~250 x 180 | 3 oz outer, 2 oz inner power, 1 oz signal |
| **DC-DC** (DAB-01) | DAB DC-DC converter — primary bridges, transformers, secondary bridges, output caps | 6 | 250 x 180 | 2 oz (4 oz power layers optional) |
| **[[07-PCB-Layout/Controller/__init\|Controller]]** (CTRL-01) | dsPIC33CH512MP506, CAN bus, analog signal conditioning, OCPP/ISO 15118 | 4 | 120 x 100 | 1 oz |
| **DIN-Rail PSU** (WDR-120-24) | Meanwell 24 VDC / 5 A (120 W) centralized SELV supply, mounted on DIN rail inside enclosure | — | ~40 x 125 x 114 | — |

## 3. Mechanical Arrangement

```
┌─────────────────────────────────────────────────────────────────────┐
│  ENCLOSURE (3U rack-mount, Option A, forced-air cooled)             │
│                                                                     │
│  FRONT PANEL                                              REAR PANEL│
│  ┌───────────┐                                         ┌───────────┐│
│  │ Exhaust   │     ┌─────────────────────────────┐     │ AC-Entry  ││
│  │ Fans      │     │   SHARED HEATSINK            │     │ (vertical ││
│  │           │     │   (~400 × 280 mm)            │     │  280×130) ││
│  │ DC Output │     │                               │ P1b │           ││
│  │ (P3b)     │     │  ┌──────────┐ ┌──────────┐  │<═══│ AC In ──> ││
│  │           │     │  │ DC-DC    │ │ PFC Board│  │     │ [NTC]     ││
│  │           │     │  │ Board    │ │ PFC-01   │  │     │ [EMI Filt]││
│  │           │     │  │ DAB-01   │ │ 250×180  │  │     │           ││
│  │           │     │  │ 250×180  │ │          │  │     │ Controller││
│  │           │     │  │ [DAB]    │ │ [Vienna] │  │     │ (piggyback││
│  │           │     │  │ [Xfmrs]  │ │ [DC Caps]│  │     │  on back  ││
│  │           │     │  │          │ │ [Contctr]│  │     │  face)    ││
│  │           │     │  └──────────┘ └──────────┘  │     │           ││
│  │           │     │                               │     │ CTRL-01   ││
│  └───────────┘     └─────────────────────────────┘     │ 120×100   ││
│                                                         │           ││
│                  DIN-rail PSU: Meanwell WDR-120-24 →   │ [DIN Rail]││
│                    (24V/5A, 120W) — 24V bus to all →   │ [WDR-120 ]││
│                                          boards    →   │ [  -24   ]││
│                                                         └───────────┘│
│                                                                     │
│  Airflow direction (rear intake, front exhaust) →                   │
└─────────────────────────────────────────────────────────────────────┘
```

> [!note] AC-Entry as Air Baffle
> The AC-Entry board mounts vertically on the rear panel, spanning the enclosure width. It acts as an air baffle, directing intake airflow over the heatsink. The Controller board (CTRL-01) piggybacks on the front face of the AC-Entry board (facing the enclosure interior), keeping signal harnesses short. The PFC and DC-DC boards mount horizontally on the shared heatsink (~400 x 280 mm) in front of the AC-Entry board. The PFC board is positioned at the rear half of the heatsink (near AC-Entry / P1b bus bar) and the DC-DC board at the front half (near the front panel). The Meanwell WDR-120-24 DIN-rail PSU mounts on a short DIN rail section near the rear panel / MCB area, in the cool intake plenum. DC output exits through the front panel.

## 4. Power Interfaces

### 4.1 P1a: AC Mains --> AC-Entry Board (External Input)

| Pin | Signal | Rating | Connector |
|-----|--------|--------|-----------|
| 1 | L1 (Phase A) | 530 VAC, 60 A | M6 stud or high-current terminal block |
| 2 | L2 (Phase B) | 530 VAC, 60 A | M6 stud |
| 3 | L3 (Phase C) | 530 VAC, 60 A | M6 stud |
| 4 | PE (Protective Earth) | Safety ground | M6 stud, bonded to chassis |

### 4.2 P1b: AC-Entry Board --> PFC Board (3-Phase AC Bus)

> [!note] P1b Returns (Shorter Form)
> The P1b harness, previously eliminated by the AC-ENTRY-01 merger, returns as a short bus bar (~80–120 mm) connecting the EMI filter output on the AC-Entry board to the Vienna PFC input on the PFC board. The shorter length compared to the original design (~200 mm) reduces parasitic inductance to ~5–8 nH (vs. ~12 nH original). Cost increase is ~$8–12 per unit.

| Pin | Signal | Rating | Implementation |
|-----|--------|--------|----------------|
| 1 | L1_FILT (Phase A filtered) | 530 VAC, 60 A | Laminated bus bar, M5 bolted |
| 2 | L2_FILT (Phase B filtered) | 530 VAC, 60 A | Laminated bus bar, M5 bolted |
| 3 | L3_FILT (Phase C filtered) | 530 VAC, 60 A | Laminated bus bar, M5 bolted |
| 4 | N/PE bond | Safety reference | Braided strap to chassis |

**Bus bar specification:**
- Material: Copper, 1.5 mm thick, tin-plated
- Width: >=15 mm per phase (for 60 A with <30 deg C rise)
- 3-phase laminated stack with 0.2 mm Kapton insulation between phases
- Length: ~80–120 mm (AC-Entry rear panel to PFC board on heatsink)
- Parasitic inductance: ~5–8 nH (improved from ~12 nH in original 200 mm design)

### 4.3 P2: PFC Board --> DC-DC Board (DC Bus)

> [!warning] Critical Interface
> This is a high-current, high-voltage bus bar connection. Parasitic inductance must be minimized (<5 nH) to avoid voltage overshoot on the DAB primary. The bus bar connects from the DC bus capacitor bank on the PFC board to the DC-DC board input.

| Pin | Signal | Rating | Implementation |
|-----|--------|--------|----------------|
| 1 | DC_BUS+ | 920 VDC, 40 A | Laminated bus bar, M4 bolted |
| 2 | DC_BUS- | 920 VDC, 40 A | Laminated bus bar, M4 bolted |
| 3 | DC_BUS_MID (optional) | Vienna midpoint | For balancing sense |

**Bus bar specification:**
- Material: Copper, 2 mm thick, tin-plated
- Width: >=20 mm (for 40 A with <30 deg C rise)
- Laminated pair (+ and - sandwiched with 0.2 mm Kapton) for low inductance
- Length: <=80 mm between boards (PFC and DC-DC are adjacent on heatsink)

### 4.4 P3a: DC-DC Board --> PFC Board (Internal, Pre-Contactor)

DC-DC output returns to the PFC board where the output contactor (TE EV200) resides.

| Pin | Signal | Rating | Connector |
|-----|--------|--------|-----------|
| 1 | DC_PRE_CONT+ | 150–1000 VDC, 100 A | M8 stud or bus bar, 8 AWG min |
| 2 | DC_PRE_CONT- | 150–1000 VDC, 100 A | M8 stud or bus bar |

### 4.5 P3b: PFC Board --> DC Output (External)

DC output is routed through the output contactor (TE EV200) on the PFC board before reaching the external connector on the front panel.

| Pin | Signal | Rating | Connector |
|-----|--------|--------|-----------|
| 1 | DC_OUT+ | 150–1000 VDC, 100 A | M8 stud or Anderson SB175 |
| 2 | DC_OUT- | 150–1000 VDC, 100 A | M8 stud or Anderson SB175 |
| 3 | PE | Safety ground | M6 stud |

### 4.6 24V DC Bus: DIN-Rail PSU --> All Boards

The Meanwell WDR-120-24 DIN-rail PSU provides a centralized 24 VDC / 5 A (120 W) SELV output. A single 24V DC harness distributes power to all boards via 2-pin Molex Micro-Fit 3.0 connectors.

| Drop | From | To | Connector | Notes |
|------|------|----|-----------|-------|
| 1 | WDR-120-24 | PFC board | Micro-Fit 3.0 2-pin | 1x Mornsun QA2403C-R3S on-board (gate drive +18V/-5V) |
| 2 | WDR-120-24 | DC-DC board | Micro-Fit 3.0 2-pin | 3x Mornsun QA2403C-R3S on-board (per-phase gate drive) |
| 3 | WDR-120-24 | Controller board | Micro-Fit 3.0 2-pin | Isolated DC-DC 24V→5V + LDO 5V→3.3V; Buck 24V→12V (fans only) |
| 4 | WDR-120-24 | AC-Entry board | Micro-Fit 3.0 2-pin (P6) | Bypass relay coil power (3× HE1AN-Q-DC24V, ~7.5 W) |
| 5 | WDR-120-24 | PFC board (contactor) | Via S5 +24V_COIL pin | Contactor coil power (unchanged) |

**Harness specification:**
- Wire gauge: 20 AWG (2.7 A max at 65 W / 24 V)
- Connector: Molex Micro-Fit 3.0 2-pin (43025-0200 / 43020-0201)
- Total load: ~72 W (well within 120 W capacity)
- Harness routing: from DIN rail near rear panel, along enclosure sidewall to heatsink-mounted boards

> [!tip] SELV Voltage
> The 24 VDC bus is Safety Extra-Low Voltage (SELV) per IEC 62368-1. No creepage/clearance concerns between 24V conductors and accessible parts. This simplifies receiving board layout — no isolation barriers needed for 24V input.

## 5. Signal Interfaces

### 5.1 S1: Controller --> PFC Board (PFC Control Harness)

6 HS-PWM signals for the Vienna Rectifier PFC (3 half-bridges x high/low). Connects to the PFC board (formerly Zone B of the AC-Entry board).

| Pin | Signal | Type | Connector |
|-----|--------|------|-----------|
| 1 | PG1H (PFC Phase A High) | HS-PWM output, 3.3 V | Molex Pico-Lock, 12-pin |
| 2 | PG1L (PFC Phase A Low) | HS-PWM output, 3.3 V | -- |
| 3 | PG2H (PFC Phase B High) | HS-PWM output, 3.3 V | -- |
| 4 | PG2L (PFC Phase B Low) | HS-PWM output, 3.3 V | -- |
| 5 | PG3H (PFC Phase C High) | HS-PWM output, 3.3 V | -- |
| 6 | PG3L (PFC Phase C Low) | HS-PWM output, 3.3 V | -- |
| 7 | I_SENSE_A | Analog, 0–3.3 V | Shielded pair |
| 8 | I_SENSE_B | Analog, 0–3.3 V | Shielded pair |
| 9 | I_SENSE_C | Analog, 0–3.3 V | Shielded pair |
| 10 | V_BUS_SENSE | Analog, 0–3.3 V | Shielded pair |
| 11 | FAULT_PFC | Open-drain, active low | -- |
| 12 | GND_SENSE | Analog ground reference | -- |

> [!note] S1 Routing
> The S1 harness routes from the Controller board (piggyback on AC-Entry at the rear panel) to the PFC board on the rear half of the heatsink. Both boards are at the rear of the enclosure, so the harness is short — ~100–150 mm.

### 5.2 S2: Controller --> DC-DC Board (DAB Control Harness)

The DAB topology requires PWM control for both primary and secondary full-bridge legs on each of the 3 phases. This yields 12 PWM signals (6 primary + 6 secondary) plus analog and fault — expanded to a 16-pin Pico-Lock connector (up from 10-pin for the former LLC design).

| Pin | Signal | Type | Connector |
|-----|--------|------|-----------|
| 1 | PG4H (DAB Ph1 Primary leg A High) | HS-PWM output, 3.3 V | Molex Pico-Lock, 16-pin |
| 2 | PG4L (DAB Ph1 Primary leg A Low) | HS-PWM output, 3.3 V | -- |
| 3 | PG5H (DAB Ph1 Secondary leg A High) | HS-PWM output, 3.3 V, phase-shifted | -- |
| 4 | PG5L (DAB Ph1 Secondary leg A Low) | HS-PWM output, 3.3 V, phase-shifted | -- |
| 5 | PG6H (DAB Ph2 Primary High) | HS-PWM output, 3.3 V | -- |
| 6 | PG6L (DAB Ph2 Primary Low) | HS-PWM output, 3.3 V | -- |
| 7 | PG7H (DAB Ph2 Secondary High) | HS-PWM output, 3.3 V, phase-shifted | -- |
| 8 | PG7L (DAB Ph2 Secondary Low) | HS-PWM output, 3.3 V, phase-shifted | -- |
| 9 | PG8H (DAB Ph3 Primary High) | HS-PWM output, 3.3 V | -- |
| 10 | PG8L (DAB Ph3 Primary Low) | HS-PWM output, 3.3 V | -- |
| 11 | PG8_SEC_H (DAB Ph3 Secondary High) | HS-PWM output, 3.3 V, phase-shifted | -- |
| 12 | PG8_SEC_L (DAB Ph3 Secondary Low) | HS-PWM output, 3.3 V, phase-shifted | -- |
| 13 | V_OUT_SENSE | Analog, 0–3.3 V | Shielded pair |
| 14 | I_OUT_SENSE | Analog, 0–3.3 V | Shielded pair |
| 15 | FAULT_DAB | Open-drain, active low | -- |
| 16 | GND_SENSE | Analog ground reference | -- |

> [!note] S2 Pin Count and Routing
> The DAB converter requires active switches on both primary and secondary bridges (12 PWM signals total), compared to 6 for the former LLC topology (3 primary half-bridges + 3 synchronous rectifier drives). The harness uses a 16-pin Pico-Lock. If routing becomes congested, a secondary harness S2b may be introduced to split primary and secondary PWM groups.
>
> The S2 harness routes from the Controller board (rear panel) to the DC-DC board on the front half of the heatsink. This is the longest signal harness in the enclosure — ~200–250 mm.

### 5.3 S3: Controller --> CAN Bus (External)

| Pin | Signal | Type | Connector |
|-----|--------|------|-----------|
| 1 | CAN_H | CAN 2.0B, 1 Mbps | DB-9 or M12 |
| 2 | CAN_L | CAN 2.0B, 1 Mbps | -- |
| 3 | GND | CAN ground reference | -- |
| 4 | Shield | Cable shield | -- |

### 5.4 S4: Controller --> AC-Entry Board (Relay Control Only)

With the contactor moved to the PFC board, S4 now carries only relay drive signals. Pins 4 and 5 (formerly CONT_DRV and CONT_AUX_FB) have been removed.

| Pin | Signal | Type | Connector |
|-----|--------|------|-----------|
| 1 | RELAY_A_DRV | 3.3 V logic (relay coil drive) | Molex Micro-Fit 3.0, 6-pin |
| 2 | RELAY_B_DRV | 3.3 V logic (relay coil drive) | -- |
| 3 | RELAY_C_DRV | 3.3 V logic (relay coil drive) | -- |
| 4 | NC (spare) | Reserved — formerly +12V_COIL | -- |
| 5 | PE_STATUS | Digital output (board health, optional) | -- |
| 6 | GND | Signal ground reference | -- |

> [!note] S4 now uses a 6-pin Micro-Fit 3.0 (down from 8-pin). The N-channel MOSFET coil drivers for the bypass relays remain on the AC-Entry board. Relay coil power is 24 VDC, supplied locally from the AC-Entry board's P6 connector (24V bus drop). Pin 4 is NC (spare). Contactor drive has moved to S5.

### 5.5 S5: Controller --> PFC Board (Contactor Control)

New harness for DC output contactor drive and feedback, routed from the Controller board to the PFC board.

| Pin | Signal | Type | Connector |
|-----|--------|------|-----------|
| 1 | CONT_DRV | 3.3 V logic (contactor coil drive) | Molex Micro-Fit 3.0, 4-pin |
| 2 | CONT_AUX_FB | Digital input (contactor aux contact feedback) | -- |
| 3 | +24V_COIL | 24 VDC coil power from 24V bus (via Controller board) | -- |
| 4 | GND | Signal ground reference | -- |

> [!note] S5 Routing
> The S5 harness routes from the Controller board (piggyback on AC-Entry at the rear panel) to the PFC board on the rear half of the heatsink. Both boards are at the rear of the enclosure, so the harness is short — ~100–150 mm. The contactor coil driver MOSFET resides on the PFC board, keeping high-current coil wiring local.

## 6. Harness Design Rules

> [!warning] EMI-Critical Routing
> Signal harnesses between controller and power boards carry HS-PWM signals (up to 500 kHz fundamental) adjacent to analog sense signals. Proper harness design is essential.

1. **PWM signals:** Use twisted pairs (signal + ground return) — impedance ~100 ohm
2. **Analog sense signals:** Use shielded twisted pairs with shield grounded at controller end only (avoids ground loops)
3. **Power harness cables:** 20 AWG for 24V DC distribution bus (2.7 A max per drop); >=12 AWG for fan/relay feeds from Controller board
4. **Harness length:** <=250 mm between any two boards (minimize propagation delay and EMI pickup)
5. **Separation:** Maintain >=20 mm between power bus bar and signal harness bundles
6. **Connector keying:** Each harness uses a unique connector keying to prevent mis-mating

> [!note] Harness Routing Summary
> The S1 (PFC control) and S5 (contactor control) harnesses route from the Controller board on the AC-Entry back face at the rear panel to the PFC board on the rear half of the heatsink — both are short (~100–150 mm). S2 (DAB control) is the longest harness, routing from the Controller at the rear to the DC-DC board at the front half of the heatsink (~200–250 mm). S4 (relay control) is the shortest harness — Controller to AC-Entry is a direct piggyback connection or <=50 mm jumper.

## 7. Grounding Strategy

```
                    ┌─────────────┐
                    │  Chassis PE │ (single-point bond to enclosure)
                    └──────┬──────┘
                           │
     ┌──────────┬──────────┼──────────┬───────────┐
     │          │          │          │           │
┌────┴────┐ ┌──┴───────┐ ┌┴────────┐ ┌┴─────────┐
│AC-Entry │ │ PFC      │ │ DC-DC   │ │DIN-Rail  │
│Power GND│ │ Power GND│ │ Power   │ │PSU       │
│(PE bond │ │ (PE bond │ │ GND     │ │WDR-120-24│
│ stud)   │ │  stud)   │ └─────────┘ │(PE term) │
└─────────┘ └──────────┘             └──────────┘
                                           │ 24V SELV bus
                                     ┌─────┴──────┐
                                     │ Controller │
                                     │ Logic GND  │
                                     │ (isolated  │
                                     │  DC-DC ref)│
                                     └────────────┘
```

- The AC-Entry board has its own PE bond stud for the AC input safety earth
- The PFC board has its own PE bond stud — required because it carries the Vienna PFC high-current ground and DC output contactor
- Each power board has its own ground plane, bonded to chassis PE via a single low-impedance point (M4 stud)
- The DIN-rail PSU (WDR-120-24) PE terminal connects to chassis; its 24 VDC output is SELV-isolated
- Controller logic GND connects to chassis through the 24V DC bus isolated DC-DC module (single reference point)
- No ground loops between boards — star topology from chassis PE
- Analog sense returns routed as dedicated wires in signal harness (not through power ground)

## 8. Design Verification Checklist

- [ ] Bus bar inductance P1b measured or simulated <8 nH
- [ ] Bus bar inductance P2 measured or simulated <5 nH
- [ ] All connector voltage ratings exceed working voltage + 20% margin
- [ ] Harness length <=150 mm for S1, S5; <=250 mm for S2; separation from bus bar >=20 mm
- [ ] S4 harness length <=50 mm (piggyback connection Controller to AC-Entry)
- [ ] Each isolation domain independently tested (hipot per IEC 62368-1)
- [ ] Connector keying prevents all possible mis-mating scenarios
- [ ] Thermal interface between PFC/DC-DC boards and heatsink validated (no air gaps)
- [ ] PFC board PE bond stud verified (star ground integrity)
- [ ] Controller piggyback mounting to AC-Entry verified (vibration, thermal)

## 9. Related Documents

- [[07-PCB-Layout/AC-Entry/__init|AC-Entry Board]] — AC input protection + EMI filter (Zones P+A only in AC-ENTRY-02)
- [[07-PCB-Layout/AC-Entry/00-Merger Rationale|Merger Rationale]] — Original merger analysis (now partially reversed)
- [[07-PCB-Layout/DC-DC/__init|DC-DC Board]] — DAB DC-DC converter layout
- [[07-PCB-Layout/Controller/__init|Controller Board]] — dsPIC33CH512MP506 signal conditioning
- [[01-Topology Selection]] — Circuit topology that defines the power stages
- [[02-Magnetics Design]] — Transformer and inductor specs for DC-DC board
- [[04-Thermal Budget]] — Loss allocation per board, cooling requirements
- [[05-EMI Filter Design]] — EMI filter on AC-Entry board, separation rules
- [[06-Firmware Architecture]] — Control signals mapped to harness pinouts
- [[08-Power-On Sequence and Inrush Management]] — Startup sequence, NTC/relay/contactor specifications
- [[10-Mechanical Integration - Layout Options]] — Enclosure layout analysis (Option A 3U rack recommended)

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to dsPIC33CH512MP506 / DAB topology: DC-DC changed from LLC to DAB, S2 harness expanded to 16-pin for 12 DAB PWM signals, HRTIM references replaced with HS-PWM |
| 0.3 | 2026-02-23 | Manas Pradhan | Merged Power Entry + AC-DC --> AC-Entry (AC-ENTRY-01): 5-->4 board architecture, eliminated P1b harness, updated diagrams, grounding, connector numbering, and cross-references |
| 0.4 | 2026-02-24 | Manas Pradhan | Added dimensional conflict callout and cross-reference to [[10-Mechanical Integration - Layout Options]] |
| 0.5 | 2026-02-24 | Manas Pradhan | Partial un-merger: 4-->5 board architecture for Option A 3U rack layout. AC-Entry (AC-ENTRY-02) retains Zones P+A only; new PFC board (PFC-01) carries Zones B/C/D. P1b bus bar returns (shorter, ~5–8 nH). New S5 harness for contactor control. S4 reduced to 6-pin (relay only). Controller piggyback on AC-Entry back face. Updated mechanical diagram, grounding (PFC PE bond), all interfaces and cross-references. |
| 0.6 | 2026-02-24 | Manas Pradhan | Aux PSU elimination: replaced AUX-PSU-02 with Meanwell WDR-120-24 DIN-rail PSU + 24V DC bus. Removed P4/P5 connectors, added 24V distribution bus (S4.6). S4 pin 4 changed to +12V_COIL. Updated grounding, mechanical diagram, harness rules, and cross-references. |
| 0.7 | 2026-02-24 | Manas Pradhan | Reverted relay coils to 24V (HE1AN-Q-DC24V): AC-Entry gets its own P6 24V bus drop (Drop 4), relay coils powered locally. S4 pin 4 changed from +12V_COIL to NC (spare). Controller 12V buck now fans only. Total 24V load updated to ~72W. |
| 0.8 | 2026-02-24 | Manas Pradhan | Reversed panel layout to industry-standard AC-rear/DC-front: AC-Entry + DIN-rail PSU move to rear panel (intake side), DC output + exhaust fans move to front panel. Airflow changed to rear-intake/front-exhaust. S1 and S5 harnesses shortened to ~100–150 mm (Controller and PFC both at rear). S2 harness lengthened to ~200–250 mm (Controller at rear → DC-DC at front). Max harness rule updated to <=250 mm. |
