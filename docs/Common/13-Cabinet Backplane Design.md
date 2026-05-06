---
tags: [pdu-micro, cabinet, backplane, system-architecture, hot-swap]
created: 2026-02-26
status: concept
aliases: [Cabinet Backplane, Cabinet Design]
---

# 13 — Cabinet Backplane Design (Concept Specification)

> [!summary] Overview
> This document defines the concept-level specification for the managed cabinet that hosts up to 5 PDU modules (150 kW total). The cabinet provides per-slot AC protection, DC output aggregation, CAN bus distribution, auxiliary power, cooling, and mechanical slot interfaces. This is an interface contract — detailed PCB design of the backplane is out of scope for the current phase.

## 1. Cabinet Overview

| Parameter | Value |
|-----------|-------|
| Total system power | 150 kW (5 × 30 kW modules) |
| Cabinet type | Outdoor-rated (IP54) or indoor (IP20) |
| Approximate dimensions | ~600 × 600 × 1800 mm (W × D × H) or 19" rack equivalent |
| Module slots | 5 |
| AC input | 3-phase 260–530 VAC, up to 300 A (5 × 60 A) |
| DC output | **150–900 VDC** (Rev 1.0), up to 300 A (5 × 60 A) |
| Cooling | Cabinet-level fan tray, forced air |
| Communications | CAN-FD backplane bus, OCPP/ISO 15118 via external SECC |

## 2. AC Bus Distribution

### 2.1 Main Disconnect

| Component | Specification |
|-----------|--------------|
| Main disconnect switch | 3-pole, 300 A rated, manual handle on cabinet door |
| Function | De-energize all module AC inputs for service |
| Location | Cabinet top, accessible from front |

### 2.2 Per-Slot MCBs

| Component | Specification | Qty |
|-----------|--------------|-----|
| MCB | D-curve, 63 A, 3-pole, DIN-rail mount (e.g., Schneider iC60N C63A) | 5 |
| DIN rail | 35 mm top-hat, full cabinet width | 1 |
| Function | Per-module overcurrent protection (replaces former on-board MCB) |

Each slot has its own 63A 3-pole MCB on the cabinet DIN rail. The MCB provides:
- Overcurrent protection coordinated to module rating (63A)
- Selective tripping — only the faulted module loses AC input
- Firmware failure backstop — hardware-level protection
- Short-circuit protection (magnetic trip at 630–1260 A for D-curve)

> [!info] Authoritative Rating
> 63 A Type D is the authoritative per-slot MCB rating across both projects. The DCFC cabinet specs ([[__Workspaces/Energy/DCFC/DCFC-Spec/docs/Components/07 - AC Input and Protection|DCFC doc 07]] §2.3, [[__Workspaces/Energy/DCFC/DCFC-Spec/docs/Hardware/04 - Backplane Power Management|DCFC doc 04]] §4.1) have been brought into sync with this rating. Prior 50 A Type C entries in DCFC docs were inconsistent and are obsolete.

Per-slot K-PM contactors live on the cabinet downstream of the MCB; the Main ECU closes them with **≥150 ms stagger** between modules to bound aggregate AC inrush across 5 cold modules. See [[__Workspaces/Energy/DCFC/DCFC-Spec/docs/Hardware/04 - Backplane Power Management|DCFC backplane sequencing]] §5.1.

### 2.3 AC Bus Bars

| Parameter | Value |
|-----------|-------|
| Material | Copper, 3 mm thick, tin-plated |
| Phases | 3 (L1, L2, L3) + PE |
| Rating | 300 A total (5 × 60 A) |
| Distribution | Main disconnect → MCB rail → per-slot AC connectors |

## 3. Per-Slot AC Input Connector

The per-slot AC connector replaces the former P1a panel-mount M6 studs on the module rear panel.

| Parameter | Value |
|-----------|-------|
| Type | Blind-mate power connector, 3P+PE |
| Rating | 530 VAC, 60 A per phase |
| Connector option | TE MULTIGIG RT or Anderson Power Pole equivalent |
| Mating cycles | ≥500 (hot-swap rated) |
| Alignment | Tapered guide pins on module, receptacle on backplane |
| Keying | Mechanical keying prevents incorrect insertion |

> [!note] Interface Contract
> The module AC-Entry board (AC-ENTRY-04) terminates in a board-edge or short-cable connector that mates with the backplane AC connector when the module is inserted. The specific connector family will be selected during detailed design.

## 4. DC Output Bus Aggregation

### 4.1 Per-Slot DC Connector

| Parameter | Value |
|-----------|-------|
| Type | Blind-mate power connector, 2P (DC+ / DC−) + PE |
| Rating | **1000 VDC** (Rev 1.0 — supports 900 V output ceiling), 100 A per module |
| Connector option | Anderson SB175 or TE MULTIGIG equivalent |
| Mating cycles | ≥500 |

### 4.2 DC Output Bus

| Parameter | Value |
|-----------|-------|
| Rating | **1000 VDC, 300 A total** (Rev 1.0 — supports 5 × 60 A at 900 V) |
| Material | Copper laminated bus bar, **5 mm thick** (uprated for 900 V insulation per IEC 62368-1 reinforced) |
| Output contactor | Each module has its own output contactor (on PFC board) — backplane aggregates post-contactor DC |
| Paralleling | Natural current sharing via CAN-coordinated CC/CV loops; imbalance ≤5% |

### 4.3 System Output

| Parameter | Value |
|-----------|-------|
| Connector | High-current terminal block or cable gland, 2P + PE |
| Rating | **1000 VDC, 300 A** (Rev 1.0) |
| Location | Cabinet bottom or side panel |

## 5. CAN Bus Distribution

### 5.1 Backplane CAN Bus

The cabinet backplane replaces the former inter-module daisy-chain CAN with a backplane bus.

| Parameter | Value |
|-----------|-------|
| Protocol | CAN-FD, 500 kbps arbitration / 2 Mbps data |
| Topology | Linear bus on backplane PCB, stub per slot |
| Stub length | ≤50 mm per slot (backplane connector to bus) |
| Termination | 120 Ω at each end of the backplane bus |
| Nodes per slot | 2 on inter-module bus (PFC master + DC-DC supervisor). 4-node intra-module bus (PFC + supervisor + 3 legs) stays inside each module. |
| Total inter-module nodes | 10 (5 modules × 2) + 1 cabinet controller = 11 |

### 5.2 Per-Slot CAN Connector

| Parameter | Value |
|-----------|-------|
| Type | Blind-mate signal connector (part of multi-pin backplane connector) |
| Pins | CANH, CANL, GND, +24V_AUX (optional) |
| Module ID | Derived from slot position (backplane hardwires slot ID via address pins) |

> [!note] Module ID Migration
> The 3-bit DIP switch on the PFC board is replaced by slot-position address pins from the backplane. The PFC PIM reads these pins at startup to determine its CAN node address. No manual configuration required.

### 5.3 Cabinet Controller

An optional cabinet controller (external SECC or dedicated board) connects to the backplane CAN bus for:
- OCPP 1.6 / ISO 15118 communication
- Module discovery and power allocation
- System-level fault management
- Fan speed control based on module telemetry

## 6. 24V Auxiliary Bus

### 6.1 Option A: Centralized Cabinet PSU (Recommended)

| Parameter | Value |
|-----------|-------|
| PSU | Meanwell WDR-120-24 or equivalent, cabinet-mounted |
| Output | 24 VDC / 5 A per module (25 A total for 5 modules) |
| Distribution | Backplane 24V bus bar, per-slot fused (5 A fuse per slot) |
| Module impact | Remove per-module WDR-120-24 (saves $55/module, ~2.5 kg) |

### 6.2 Option B: Per-Module PSU (Current Design, Retained)

Each module keeps its own Meanwell WDR-120-24. The backplane provides AC power to each module's PSU via the per-slot AC connector.

> [!tip] Recommendation
> Option A (centralized) is preferred for mature production. For initial prototyping, retain Option B to minimize changes. The backplane design supports both — the per-slot AC connector provides power regardless.

## 7. Mechanical Slot Definition

### 7.1 Module Envelope

| Parameter | Value |
|-----------|-------|
| Module dimensions (max) | ~440 × 320 × 120 mm (W × D × H) |
| Module weight (max) | 15 kg |
| Heatsink | Module-level, ~400 × 280 mm (retained) |
| Enclosure | None — open-frame sub-assembly |

### 7.2 Slide Rail Interface

| Parameter | Value |
|-----------|-------|
| Rail type | Telescoping ball-bearing slides |
| Travel | Full module depth (~320 mm) |
| Load rating | ≥20 kg per pair |
| Mounting | Rails fixed to cabinet sidewalls, module slides on rails |
| Alignment | Tapered guide pins (2×) on module front face, engage backplane receptacles |

### 7.3 Retention

| Parameter | Value |
|-----------|-------|
| Primary | Captive thumbscrews (2×) on module front plate |
| Secondary | Slide-rail lock detent at fully-inserted position |
| Anti-vibration | Rubber bumpers on rail stops |

### 7.4 Connector Mating Sequence

When inserting a module:
1. Module slides on rails, guide pins engage backplane alignment receptacles
2. Signal connector mates first (CAN, address pins, 24V aux)
3. AC power connector mates second (requires more force, deeper engagement)
4. DC power connector mates last (heaviest pins, final engagement)
5. Thumbscrews secure module in operating position

This sequence ensures signal connections are established before power, and DC (downstream) before AC (upstream), preventing uncontrolled energization.

## 8. Cooling

### 8.1 Cabinet Fan Tray

| Parameter | Value |
|-----------|-------|
| Fans | 4 × 120 mm axial fans (or 2 × 172 mm) |
| Airflow | Bottom-to-top or front-to-rear, depending on cabinet orientation |
| Total airflow | ~200 CFM (sufficient for 5 × 738 W = 3690 W total heat load) |
| Control | PWM, driven by cabinet controller based on module temperature telemetry |
| Redundancy | N+1 (4 fans, system operates at reduced power with 3) |

### 8.2 Module Airflow Interface

Each module's heatsink fins are oriented to align with the cabinet airflow direction. The cabinet provides ducting to direct airflow through each module's heatsink. Modules do not have their own fans.

> [!note] Fan Migration
> Per-module fans (2-3× 80/92mm, ~$60/module) are eliminated. The cabinet fan tray provides shared cooling at lower total cost and higher reliability (larger fans, N+1 redundancy). The K7812MT fan buck converter on the PFC board is repurposed or removed.

## 9. Approximate Cabinet Cost

| Item | Cost @100 (5-slot cabinet) |
|------|--------------------------|
| Cabinet enclosure (sheet metal, IP54) | $400.00 |
| Backplane PCB + connectors (5 slots) | $180.00 |
| 5× D-curve 63A MCBs + DIN rail | $92.00 |
| Main disconnect switch (300A, 3-pole) | $25.00 |
| Fan tray (4× 120mm fans + controller) | $50.00 |
| DC output bus bars + system contactor | $120.00 |
| CAN bus (backplane traces + termination) | $15.00 |
| Slide rails (5 pairs) | $75.00 |
| Wiring, miscellaneous | $50.00 |
| **Cabinet Total** | **~$1,007.00** |
| **Per-module amortized** | **~$201.00** |

> [!note] Cost Context
> The cabinet cost is amortized across 5 modules. Per-module savings from removing the enclosure, fans, and MCB (~$189) roughly offset the cabinet amortized cost (~$201). The net cost delta is approximately +$12/module — the value proposition is serviceability, not cost reduction.

## 10. Related Documents

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/13-Architecture A Trade Study]] — Decision rationale for Architecture A adoption
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/12-MCB Retention Analysis]] — Original MCB analysis (conditions for removal now met)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/10-Mechanical Integration]] — Module-level mechanical design (updated for open-frame)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Design/PCB/00-Board Partitioning]] — Board architecture and inter-board interfaces
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Design/PCB/AC-Entry/__init|AC-Entry Board]] — AC-ENTRY-04 (MCB zone removed)
