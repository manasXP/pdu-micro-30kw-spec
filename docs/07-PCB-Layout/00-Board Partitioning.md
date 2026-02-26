---
tags: [PDU, PCB, architecture, multi-board, dual-PIM]
created: 2026-02-22
status: draft
---

# 00 – Board Partitioning: Multi-Board Architecture

> [!summary] Overview
> The 30 kW PDU is an **open-frame module designed for cabinet backplane installation**, split into **3 PCBs plus 2 off-the-shelf PIMs (MA330049) and a DIN-rail industrial PSU** (Meanwell WDR-120-24). The former custom Controller board (CTRL-01) has been **eliminated** and replaced by two Microchip MA330049 Digital Power Plug-In Modules — one on the PFC board (PFC PIM) and one on the DAB board (DAB PIM). Each PIM contains a complete dsPIC33CH512MP506 dual-core DSC.
>
> This architecture eliminates long PWM signal harnesses (S1, S2), resolves the PWM generator shortage (9 PGs needed vs 8 on one chip), and enables independent firmware development for PFC and DAB stages. CAN-FD bus connects the two PIMs within a module and daisy-chains across modules in a 5-unit stack.

## 1. Rationale for Multi-Board + Dual-PIM Architecture

| Driver | Single-Controller Problem | Dual-PIM Solution |
|--------|--------------------------|-------------------|
| PWM resource shortage | 9 PGs needed (3 PFC + 6 DAB), only 8 on one chip → PG8 output swapping hack | PFC PIM has 8 PGs (uses 3), DAB PIM has 8 PGs (uses 6) — no shortage |
| Signal integrity | Long PWM harnesses (100–250 mm) carry 3.3V switching signals through EMI-rich enclosure | PIM plugs directly into power board — PWM path <5 mm |
| Thermal zoning | PFC and DAB hot spots on one heatsink require careful airflow | Separate PIMs on separate boards; each PIM ~0.5W dissipation |
| EMI isolation | High dV/dt switching nodes couple into controller analog/digital | PIM signal conditioning is local to each power board |
| Firmware coupling | Single firmware project must coordinate PFC slave + DAB master on same chip | Independent firmware projects; inter-stage comms via CAN-FD |
| Serviceability | Controller failure requires extracting piggyback from AC-Entry | PIMs are socketed — field-replaceable in minutes |
| Vertical AC-Entry mounting | AC-Entry board mounts vertically as air baffle — no room for piggyback controller | No piggyback needed — PIMs are on heatsink-mounted power boards |

> [!note] CTRL-01 Eliminated
> The custom Controller board (120×100mm, 4-layer) has been replaced by two off-the-shelf MA330049 PIMs. The W5500 Ethernet (OCPP) and QCA7000 PLC (ISO 15118) formerly on CTRL-01 are also eliminated — OCPP/ISO 15118 is handled by an external SECC communicating via CAN. See [[MA330049-PIM-Evaluation]] for the full PIM evaluation.

## 2. Board Summary

| PCB | Designation | Layer Count | Estimated Size (mm) | Cu Weight |
|-----|----------|-------------|----------------------|-----------|
| **[[07-PCB-Layout/AC-Entry/__init\|AC-Entry]]** (AC-ENTRY-04) | AC input protection (NTC, bypass relay), EMI filter | 4 | ~247 x 130 | 2 oz |
| **[[07-PCB-Layout/PFC/__init\|PFC]]** (PFC-02) | Vienna PFC, DC bus caps, DC output contactor, **PFC PIM socket**, CAN transceiver, fan buck, aux voltage dividers | 6 | ~250 x 180 | 3 oz outer, 2 oz inner power, 1 oz signal |
| **[[07-PCB-Layout/DAB/__init\|DAB]]** (DAB-02) | DAB DC-DC converter, **DAB PIM socket**, CAN transceiver | 6 | 250 x 180 | 2 oz (4 oz power layers optional) |
| **PFC PIM** (custom PIM-equiv #1) | dsPIC33CH512MP506: PFC control, system FSM, CAN master, relay/contactor/fan control | Custom | 51 x 38.5 | — |
| **DAB PIM** (custom PIM-equiv #2) | dsPIC33CH512MP506: DAB phase-shift control, CC/CV loop, CAN slave | Custom | 51 x 38.5 | — |
| **DIN-Rail PSU** (WDR-120-24) | Meanwell 24 VDC / 5 A (120 W) centralized SELV supply | — | ~40 x 125 x 114 | — |

## 3. Mechanical Arrangement

```
┌─────────────────────────────────────────────────────────────────────┐
│  CABINET SLOT (open-frame sub-assembly, forced-air cooled)          │
│                                                                     │
│  DC OUTPUT SIDE                                    BACKPLANE SIDE   │
│  ┌───────────┐                                    ┌───────────────┐ │
│  │           │     ┌─────────────────────────────┐│ AC-Entry      │ │
│  │ DC Output │     │   SHARED HEATSINK            ││ (vertical     │ │
│  │ (P3b)     │     │   (~400 × 280 mm)            ││  247×130)     │ │
│  │           │     │                               ││               │ │
│  │ CAN Out   │     │  ┌──────────┐ ┌──────────┐  ││ [NTC]         │ │
│  │           │     │  │ DAB      │ │ PFC Board│  ││ [EMI Filter]  │ │
│  │           │     │  │ Board    │ │ PFC-02   │  ││               │ │
│  │           │     │  │ DAB-02   │ │ +PFC PIM │  ││ CAN In        │ │
│  │           │     │  │ +DAB PIM │ │ +CAN xcvr│  ││               │ │
│  │           │     │  │ +CAN xcvr│ │ [Vienna] │  ││ P1a: Backplane│ │
│  │           │     │  │ [DAB]    │ │ [DC Caps]│  ││ connector     │ │
│  │           │     │  │ [Xfmrs]  │ │ [Contctr]│  ││ (3P+PE, 60A) │ │
│  │           │     │  └──────────┘ └──────────┘  ││               │ │
│  └───────────┘     └─────────────────────────────┘│               │ │
│                            P1b (bus bar) ════════>│               │ │
│                                                    └───────────────┘ │
│  24V PSU: cabinet-level or per-module DIN-rail (WDR-120-24)         │
│                                                                     │
│  Airflow direction per cabinet design →                             │
└─────────────────────────────────────────────────────────────────────┘
```

> [!note] No Controller Piggyback
> The AC-Entry board no longer carries a piggyback Controller board. Each PIM (51 × 38.5 mm, per DS50002853A) plugs vertically into a Samtec MECF-30-01-L-DV-WT card-edge socket on its respective power board, standing ~47 mm above the board surface (8 mm socket + 38.5 mm PIM). Height budget: heatsink (~50 mm) + board (1.6 mm) + PIM (~47 mm) = ~99 mm vs 133.5 mm available — 34 mm margin, adequate clearance. CAN connectors are on both front and rear panels (was only on CTRL-01 north edge).

> [!note] Custom PIM-Equivalent for Both Roles
> A single custom PIM-equivalent board (51 × 38.5 mm, same Samtec MECF-30-01-L-DV-WT card-edge) is used for both PFC and DAB PIMs. It routes all 8 slave PWM generators (PG1–PG8) to the gold fingers, including PG5 which the COTS MA330049 omits. The custom PIM costs ~$17.50 @100 vs ~$60 for the COTS dev board, saving $85/module. Firmware determines the role — no hardware variants. See [[MA330049-PIM-Evaluation]] §9 and [[04-Controller Board]].

## 4. Power Interfaces

### 4.1 P1a: AC Mains --> AC-Entry Board (Cabinet Backplane Input)

| Pin | Signal | Rating | Connector |
|-----|--------|--------|-----------|
| 1 | L1 (Phase A) | 530 VAC, 60 A | Blind-mate backplane connector, 3P+PE, 60A, 530 VAC |
| 2 | L2 (Phase B) | 530 VAC, 60 A | — |
| 3 | L3 (Phase C) | 530 VAC, 60 A | — |
| 4 | PE (Protective Earth) | Safety ground | Integrated PE contact, bonded to chassis |

> [!note] Cabinet Backplane Mating
> P1a is a blind-mate connector on the AC-Entry board that mates with the cabinet backplane when the module is slid into its slot. The backplane provides 3-phase AC distribution from the cabinet-level MCB/contactor. Connector alignment is guided by the slot rails — no manual cable attachment is required during module insertion. See [[13-Cabinet Backplane Design]] for the backplane connector specification and pinout.

### 4.2 P1b: AC-Entry Board --> PFC Board (3-Phase AC Bus)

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
- Parasitic inductance: ~5–8 nH

### 4.3 P2: PFC Board --> DAB Board (DC Bus)

> [!warning] Critical Interface
> This is a high-current, high-voltage bus bar connection. Parasitic inductance must be minimized (<5 nH) to avoid voltage overshoot on the DAB primary.

| Pin | Signal | Rating | Implementation |
|-----|--------|--------|----------------|
| 1 | DC_BUS+ | 920 VDC, 40 A | Laminated bus bar, M4 bolted |
| 2 | DC_BUS- | 920 VDC, 40 A | Laminated bus bar, M4 bolted |
| 3 | DC_BUS_MID (optional) | Vienna midpoint | For balancing sense |

**Bus bar specification:**
- Material: Copper, 2 mm thick, tin-plated
- Width: >=20 mm (for 40 A with <30 deg C rise)
- Laminated pair (+ and - sandwiched with 0.2 mm Kapton) for low inductance
- Length: <=80 mm between boards (PFC and DAB are adjacent on heatsink)

### 4.4 P3a: DAB Board --> PFC Board (Internal, Pre-Contactor)

DAB output returns to the PFC board where the output contactor (TE EV200) resides.

| Pin | Signal | Rating | Connector |
|-----|--------|--------|-----------|
| 1 | DC_PRE_CONT+ | 150–1000 VDC, 100 A | M8 stud or bus bar, 8 AWG min |
| 2 | DC_PRE_CONT- | 150–1000 VDC, 100 A | M8 stud or bus bar |

### 4.5 P3b: PFC Board --> DC Output (External)

| Pin | Signal | Rating | Connector |
|-----|--------|--------|-----------|
| 1 | DC_OUT+ | 150–1000 VDC, 100 A | M8 stud or Anderson SB175 |
| 2 | DC_OUT- | 150–1000 VDC, 100 A | M8 stud or Anderson SB175 |
| 3 | PE | Safety ground | M6 stud |

### 4.6 24V DC Bus: DIN-Rail PSU --> All Boards

The Meanwell WDR-120-24 DIN-rail PSU provides a centralized 24 VDC / 5 A (120 W) SELV output. A 24V DC harness distributes power to all boards via 2-pin Molex Micro-Fit 3.0 connectors.

| Drop | From | To | Connector | Notes |
|------|------|----|-----------|-------|
| 1 | WDR-120-24 | PFC board | Micro-Fit 3.0 2-pin | Mornsun QA2403C-R3S (gate drive), R-78E5.0-0.5 (5V for PIM), K7812MT (12V fans) |
| 2 | WDR-120-24 | DAB board | Micro-Fit 3.0 2-pin | 3x Mornsun QA2403C-R3S (gate drive), R-78E5.0-0.5 (5V for PIM) |
| 3 | WDR-120-24 | AC-Entry board | Micro-Fit 3.0 2-pin (P6) | Bypass relay coil power (3× HE1AN-Q-DC24V, ~7.5 W) |

> [!tip] SELV Voltage
> The 24 VDC bus is Safety Extra-Low Voltage (SELV) per IEC 62368-1. No creepage/clearance concerns between 24V conductors and accessible parts.

## 5. Signal Interfaces

### 5.1 Eliminated Harnesses (formerly Controller → Power Boards)

| Harness | Pins | Length | Reason for Elimination |
|---------|------|--------|------------------------|
| **S1** (PFC PWM + sense) | 12-pin Pico-Lock | ~100–150 mm | PFC PIM plugs directly into PFC board |
| **S2** (DAB PWM + sense) | 16-pin Pico-Lock | ~200–250 mm | DAB PIM plugs directly into DAB board |
| **S5** (contactor control) | 4-pin Micro-Fit | ~100–150 mm | Contactor on PFC board, driven by PFC PIM on-board |

### 5.2 S3: CAN Bus (External — Daisy Chain)

The CAN bus daisy-chains through all modules. Each module has two external CAN connectors:

| Connector | Location | Board | Direction |
|-----------|----------|-------|-----------|
| CAN In (rear) | Rear panel | PFC board edge | External CAN input from upstream module / charger controller |
| CAN Out (front) | Front panel | DAB board edge | External CAN output to downstream module |

| Pin | Signal | Type | Connector |
|-----|--------|------|-----------|
| 1 | CAN_H | CAN-FD, 500k/2M | Molex Micro-Fit 3.0, 4-pin |
| 2 | CAN_L | CAN-FD, 500k/2M | — |
| 3 | GND | CAN ground | — |
| 4 | Shield | Cable shield | — |

### 5.3 CAN Internal: PFC Board ↔ DAB Board

A short twisted-pair wire (~200–250 mm) connects the CAN transceivers on the two power boards, linking both PIMs to a shared CAN bus segment within the module.

| Wire | Signal | Gauge | Notes |
|------|--------|-------|-------|
| 1 | CANH | 24 AWG twisted pair | Characteristic impedance ~120 Ω |
| 2 | CANL | 24 AWG twisted pair | — |
| 3 | GND | 24 AWG | Reference ground |

Both boards have solder-jumper selectable 120Ω termination resistors. Termination is enabled only on end nodes of the daisy chain.

### 5.4 S4': PFC Board --> AC-Entry Board (Relay Control)

With the Controller eliminated, relay drive signals now originate from the PFC PIM and route from the PFC board to the AC-Entry board. This harness is longer than the former S4 (which was a ~50mm piggyback connection).

| Pin | Signal | Type | Connector |
|-----|--------|------|-----------|
| 1 | RELAY_A_DRV | 3.3 V GPIO → MOSFET on AC-Entry | Molex Micro-Fit 3.0, 4-pin |
| 2 | RELAY_B_DRV | 3.3 V GPIO → MOSFET on AC-Entry | — |
| 3 | RELAY_C_DRV | 3.3 V GPIO → MOSFET on AC-Entry | — |
| 4 | GND | Signal ground reference | — |

> [!note] S4' Harness
> The S4' harness routes from the PFC board (on heatsink) to the AC-Entry board (rear panel) — approximately 100–150 mm. The N-channel MOSFET coil drivers remain on the AC-Entry board. Relay coil power is 24V from the AC-Entry P6 bus drop.

### 5.5 Debug Interfaces (ICSP)

Each PIM has an on-board ICSP/PICkit header for independent programming and debugging. No debug harness is needed between boards.

| PIM | Access Point | Notes |
|-----|-------------|-------|
| PFC PIM | On-board 6-pin header | Accessible through enclosure service opening or with lid removed |
| DAB PIM | On-board 6-pin header | Same |

## 6. Harness Design Rules

> [!warning] EMI-Critical Routing
> With PIMs plugged directly into power boards, the main remaining signal harness is S4' (relay drives) and the CAN internal wire.

1. **S4' relay drive signals:** 3.3V GPIO level, low frequency — standard unshielded wire adequate
2. **CAN internal wire:** Twisted pair (CANH/CANL/GND), ~120 Ω impedance, ~200–250 mm
3. **Power bus bars:** 20 AWG for 24V DC distribution; P1b/P2 per specifications above
4. **Separation:** Maintain >=20 mm between power bus bars and signal wires
5. **Connector keying:** Each connector uses unique keying to prevent mis-mating

> [!note] Harness Simplification
> The elimination of S1, S2, and S5 removes all high-speed PWM and analog sense harnesses from the enclosure. Only low-speed signals (CAN, relay GPIO) route between boards — a major EMI improvement.

## 7. Grounding Strategy

```
                    ┌─────────────┐
                    │  Chassis PE │ (single-point bond to enclosure)
                    └──────┬──────┘
                           │
     ┌──────────┬──────────┼──────────┬───────────┐
     │          │          │          │           │
┌────┴────┐ ┌──┴───────┐ ┌┴────────┐ ┌┴─────────┐
│AC-Entry │ │ PFC      │ │ DAB     │ │DIN-Rail  │
│Power GND│ │ Power GND│ │ Power   │ │PSU       │
│(PE bond │ │ (PE bond │ │ GND     │ │WDR-120-24│
│ stud)   │ │  stud)   │ └─────────┘ │(PE term) │
└─────────┘ └──────────┘             └──────────┘
                 │              │
           ┌─────┘        ┌────┘
           │ PFC PIM      │ DAB PIM
           │ Logic GND    │ Logic GND
           │ (local to    │ (local to
           │  PFC board)  │  DAB board)
           └──────────────┘
```

- Each power board has its own ground plane, bonded to chassis PE via a single low-impedance point (M4 stud)
- PIM logic GND connects to the host board ground plane through the card-edge socket — no separate ground wire needed
- CAN bus GND wire between boards provides a signal reference, not a power ground
- No ground loops between boards — star topology from chassis PE
- The DIN-rail PSU PE terminal connects to chassis; its 24 VDC output is SELV-isolated

## 8. CAN Bus Topology — Daisy Chain

### 8.1 Physical Wiring

```
                    ┌─── Module N ──────────────────────────────────┐
                    │                                               │
External CAN ──────┤                                               ├────── External CAN
(rear panel,       │  PFC Board          wire        DAB Board     │  (front panel,
 on PFC board)     │  ┌────────┐    ~200-250mm     ┌────────┐     │   on DAB board)
                    │  │MCP2562 │◄──────────────────►│MCP2562 │     │
                    │  │  PFC   │   CANH/CANL/GND   │  DAB   │     │
                    │  │  PIM   │                    │  PIM   │     │
                    │  └────────┘                    └────────┘     │
                    │   120Ω*                           120Ω*      │
                    └──────────────────────────────────────────────┘

* 120Ω termination solder-jumper selectable — enable only on end nodes of the chain
```

In a 5-module stack, the bus daisy-chains: Module 1 rear → Module 1 front → Module 2 rear → ... → Module 5 front.

### 8.2 Node Addressing (2 nodes per module)

| Module ID (DIP switch) | PFC PIM CAN Node | DAB PIM CAN Node |
|------------------------|------------------|------------------|
| 0 | 0x00 | 0x01 |
| 1 | 0x02 | 0x03 |
| 2 | 0x04 | 0x05 |
| 3 | 0x06 | 0x07 |
| 4 | 0x08 | 0x09 |

Module ID set by 3-bit DIP switch on the PFC board. Each PIM reads this and derives its CAN address: PFC = ID×2, DAB = ID×2+1.

### 8.3 Bus Load Analysis

| Traffic Type | Nodes | Frame Size | Rate | Throughput |
|-------------|-------|-----------|------|------------|
| Inter-module status | 10 nodes × 8B | 8 bytes | 100 Hz | ~64 kbps |
| Intra-module PFC↔DAB | 5 modules × 2 frames × 8B | 8 bytes | 1 kHz | ~640 kbps |
| **Total** | | | | **~704 kbps** |

At CAN-FD 2 Mbps data phase: **35% utilization** — acceptable with headroom.

## 9. Design Verification Checklist

- [x] PIM edge connector pinout verified against DS50002853A (2026-02-26): PG1–PG4, PG6 on edge; **PG5/PG7/PG8 missing**. PFC PIM OK (needs PG1–PG3). DAB PIM requires custom PIM-equivalent (needs PG5).
- [ ] Bus bar inductance P1b measured or simulated <8 nH
- [ ] Bus bar inductance P2 measured or simulated <5 nH
- [x] PIM height clearance confirmed: heatsink (50 mm) + PCB (1.6 mm) + PIM (47 mm) = 99 mm (adequate margin for cabinet slot)
- [x] CAN bus load analysis verified with 5-module / 10-node configuration (704 kbps / 35% at 2 Mbps)
- [ ] S4' harness length measured ~100–150 mm (PFC board to AC-Entry)
- [ ] CAN internal wire ~200–250 mm (PFC board to DAB board)
- [ ] All connector voltage ratings exceed working voltage + 20% margin
- [ ] Each isolation domain independently tested (hipot per IEC 62368-1)
- [ ] Connector keying prevents all possible mis-mating scenarios
- [ ] Thermal interface between PFC/DAB boards and heatsink validated
- [ ] PFC board PE bond stud verified (star ground integrity)
- [ ] 24V bus load with PIMs verified (PIMs draw less than former CTRL-01)
- [ ] Backplane AC connector alignment verified (P1a blind-mate, guided by slot rails)
- [ ] P1a blind-mate connector pinout verified against cabinet backplane spec

## 10. Related Documents

- [[MA330049-PIM-Evaluation]] — PIM pinout analysis, edge connector mapping, go/no-go evaluation
- [[07-PCB-Layout/AC-Entry/__init|AC-Entry Board]] — AC input protection + EMI filter (AC-ENTRY-04)
- [[07-PCB-Layout/PFC/__init|PFC Board]] — Vienna PFC + PFC PIM socket (PFC-02)
- [[07-PCB-Layout/DAB/__init|DAB Board]] — DAB converter + DAB PIM socket (DAB-02)
- [[01-Topology Selection]] — Circuit topology that defines the power stages
- [[02-Magnetics Design]] — Transformer and inductor specs for DAB board
- [[04-Thermal Budget]] — Loss allocation per board, cooling requirements
- [[05-EMI Filter Design]] — EMI filter on AC-Entry board, separation rules
- [[06-Firmware Architecture]] — Dual-PIM firmware split (PFC + DAB)
- [[05-CAN Master and Module Stacking]] — CAN protocol with 2 nodes per module
- [[08-Power-On Sequence and Inrush Management]] — Startup sequence, NTC/relay/contactor
- [[10-Mechanical Integration - Layout Options]] — Enclosure layout analysis (Option A 3U rack)
- [[13-Cabinet Backplane Design]] — Cabinet backplane concept specification

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to dsPIC33CH512MP506 / DAB topology |
| 0.3 | 2026-02-23 | Manas Pradhan | Merged Power Entry + AC-DC --> AC-Entry (AC-ENTRY-01): 5-->4 board architecture |
| 0.4 | 2026-02-24 | Manas Pradhan | Added dimensional conflict callout |
| 0.5 | 2026-02-24 | Manas Pradhan | Partial un-merger: 4-->5 board architecture for Option A 3U rack layout |
| 0.6 | 2026-02-24 | Manas Pradhan | Aux PSU elimination: WDR-120-24 DIN-rail PSU + 24V DC bus |
| 0.7 | 2026-02-24 | Manas Pradhan | Reverted relay coils to 24V, S4 pin 4 = NC |
| 0.8 | 2026-02-24 | Manas Pradhan | Reversed panel layout to AC-rear/DC-front |
| 0.9 | 2026-02-26 | Manas Pradhan | **Dual-PIM architecture:** eliminated CTRL-01, replaced with 2× MA330049 PIMs on power boards. Removed S1/S2/S5 harnesses, modified S4→S4' (PFC board→AC-Entry). Added CAN internal wire, dual external CAN connectors, PIM socket integration, 2-node-per-module CAN addressing. Updated mechanical diagram, grounding, all interfaces. |
| 1.0 | 2026-02-26 | Manas Pradhan | **Architecture A migration:** AC-ENTRY-03→AC-ENTRY-04 (MCB removed, ~280→~247mm). P1a changed from panel-mount M6 studs to backplane-mating connector. Module is now open-frame sub-assembly for cabinet installation. Added cabinet backplane reference. |
