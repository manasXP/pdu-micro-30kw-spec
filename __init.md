
**30 kW PDU Design Specification for DC Fast Charger (Rev 1.0)**

> [!warning] Rev 1.0 DAB Migration (2026-04-22)
> DC-DC stage migrated to **3-leg interleaved Dual Active Bridge** per Microchip **DS70005603A × 3**. Output ceiling **650 V → 900 V**, DC bus **700 V → 750 V**, V2G reclassified "dropped" → "firmware-disabled (hardware-capable)". Authoritative summary: [[__Workspaces/Energy/PDU/VISION]] §2.1 (programme Rev 2.0; carries this variant's Rev 1.0 spec). Many legacy list entries on this page still reference the Rev 0.8 Polymorphic design — treat those as historical.

A 30 kW Power Delivery Unit (PDU), often implemented as a modular DC charging power module, converts 3-phase AC input to adjustable DC output for EV fast charging, designed for parallel stacking to achieve higher total power like 150 kW with 5 units.

## Input Specifications

- Voltage: 260-530 VAC, 3-phase + PE (typically 3P+N+PE at 400/480 VAC).[[evcharging-station](https://www.evcharging-station.com/sale-12796897-1000v-constant-power-ev-charging-module-30-kw-for-dc-fast-charging-station.html)]​
    
- Current: Up to 60 A maximum per module; frequency 45-65 Hz.maxwellpower+1
    
- Power factor: ≥0.99; THDi: ≤5% at full load.[[evcharging-station](https://www.evcharging-station.com/sale-12796897-1000v-constant-power-ev-charging-module-30-kw-for-dc-fast-charging-station.html)]​
    

## Output Specifications (Rev 1.0)

- Rated power: 30 kW constant-power from ~500–900 VDC; current-limited (60 A) below 500 V.

- Voltage range: **150–900 VDC**; current range: 0–60 A.

- Accuracy: Voltage ±0.5 %, current ±1 %; ripple < 0.5 % RMS (triplen-cancelled).
    

## Efficiency and Performance

Efficiency exceeds 96% peak, with standby power under 8 W and MTBF >120,000 hours.[[evcharging-station](https://www.evcharging-station.com/sale-12796897-1000v-constant-power-ev-charging-module-30-kw-for-dc-fast-charging-station.html)]​  
Soft start ≤6 s prevents inrush; supports CC/CV modes per IEC 61851.webstore.iec+1

## Stacking and System Integration

Five modules stack in parallel via CAN bus for current sharing (imbalance ≤5%), enabling 150 kW total with smart allocation to 2 dispensers.cyberswitching+1  
Modular slot installation; complies with EN/IEC 61851-23 for DC EVSE.webstore.iec+1

## Physical and Environmental

- Module: Open-frame sub-assembly (~440 × 320 × 120 mm, ~12 kg) for managed cabinet; 5 modules per cabinet (150 kW).[[evcharging-station](https://www.evcharging-station.com/sale-12796897-1000v-constant-power-ev-charging-module-30-kw-for-dc-fast-charging-station.html)]​
    
- Temperature: -30°C to +55°C full load; IP20 enclosure (NEMA 3S/IP54 options).esolutions.free2move+1
    
- Protections: Over/under voltage, current, temperature, short circuit, surge; certifications CE, UL 2202.[[evcharging-station](https://www.evcharging-station.com/sale-12796897-1000v-constant-power-ev-charging-module-30-kw-for-dc-fast-charging-station.html)]​
    

## Communication and Safety

CAN protocol for module coordination; OCPP 1.6, ISO 15118 support in full system.esolutions.free2move+1
For medical/precision applications like your robotics work, prioritize SiC-based designs (e.g., >98% efficiency) and MISRA-compliant controls for reliability.[[wolfspeed](https://www.wolfspeed.com/products/power/reference-designs/crd30dd12n-k/)]​

## Design Documents

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] -- **Vienna PFC (per MSCSICPFC/REF5) + 3-leg interleaved DAB DC-DC (per Microchip 11 kW DAB DS70005603A × 3, 120° interleave)** (approved Rev 1.0)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/02-Magnetics Design]] -- 3× Payton 63166 main TX + 3× 63296 shim per module (one set per leg) (draft)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/DAB/03-DAB Power Transfer Analysis]] -- 3-leg DAB power transfer analysis, single phase-shift (SPS) operating map, 120° inter-leg ripple cancellation
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] -- System loss breakdown, junction temperatures, cooling design (draft)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/05-EMI Filter Design]] -- Input EMI filter for EN 55032 Class B, surge protection, inrush limiting (draft)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] -- Multi-MCU firmware (PFC: 1× dsPIC33AK per MSCSICPFC/REF5 DS50002952B + DC-DC: 1× dsPIC33CK256MP506 supervisor + 3× dsPIC33CK256MP506 per-leg slaves per Microchip 11 kW DAB DS70005603A): HS-PWM resource map, Vienna PFC dq control with double-precision FP, DC-DC SPS phase-shift control with 120° inter-leg sync, intra/inter-module CAN-FD protocol (5 nodes per module), protection, OCPP/ISO 15118 via external SECC
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/__init|06-Firmware Design]] -- Implementation details: application state machine, power-on sequencing, fault recovery, DC-DC light-load mode, CAN master stacking, ADC/DMA pipeline, neutral point balancing (7 sub-documents — *frozen pending Rev 1.1 firmware-repo refresh*)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/10-Mechanical Integration]] -- Enclosure design, 3-board mounting, shared ~500×320 mm heatsink attachment, bus bar routing, airflow path, fan system, connector panel layout, assembly sequence
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/07-BOM and Cost Analysis]] -- Per-module BOM (~$1,950 @100 qty / ~$1,550 @500 qty target), cost breakdown @100/@500 qty, procurement notes, alternates
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/__init|Components]] -- Board-wise component selection, quantities, and cost analysis: [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/01-AC-Entry Board|AC-Entry]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/PFC/02-PFC Board|PFC]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/DAB/03-DAB Board|DC-DC]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/04-Controller Board|Controllers]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/06-Thermal and Mechanical|Thermal & Mechanical]], [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/Common/07-Total Component Cost|Total Cost]]
- [[__Workspaces/Energy/PDU/PDU-ST/docs/07-PCB-Layout/__init|07-PCB Layout]] -- 4-board architecture (no PIMs): [[__Workspaces/PDU-ST/docs/07-PCB-Layout/AC-Entry/__init|AC-Entry]] (EMI + power entry), [[__Workspaces/PDU-ST/docs/07-PCB-Layout/PFC/__init|PFC-02]] (discrete Vienna PFC + DC bus + contactor + on-board dsPIC33AK), [[__Workspaces/PDU-ST/docs/07-PCB-Layout/DAB/__init|DC-DC]] (DCDC-02: 3-leg DAB + 3× on-board per-leg dsPIC33CK256MP506 on secondary side), [[__Workspaces/PDU-ST/docs/07-PCB-Layout/Controller/__init|Controller]] (~100×80 mm piggyback hosting 1× DC-DC supervisor dsPIC33CK256MP506 + intra-module CAN-FD hub + 120° SYNC distribution to DCDC-02 leg slaves); 6-layer stack-ups, power loop optimization, gate driver layout, thermal management, EMI-aware routing, creepage/clearance
- [[13-Cabinet Backplane Design]] -- Cabinet backplane concept: per-slot MCBs, AC/DC bus distribution, CAN backplane, mechanical slot definition, cooling
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/08-Power-On Sequence and Inrush Management]] -- Startup/shutdown sequence, inrush analysis, NTC pre-charge, output contactor, cold-start verification
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/09-Protection and Safety]] -- OVP/OCP/OTP/short-circuit/ground-fault protection design, insulation coordination, surge immunity, hipot requirements, safety compliance matrix (IEC 61851-23, IEC 62368-1, UL 2202)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-TCC/__init|Testing, Certification & Commissioning]] (sibling workspace) -- Board-level test procedure, end-to-end test plan, certification dossiers, commissioning procedure. See `../PDU-Micro-30KW-TCC/`.
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-PM/__init|Project Management]] (sibling workspace) -- 9 epics, 123 stories, 27 sprints, Gantt timeline, milestones, gate review process. Includes Budget Estimate and Risk Register. See `../PDU-Micro-30KW-PM/`.

## Repositories

No active repositories. The previous three (`pdu-micro-docs`, `pdu-pfc-firmware`, `pdu-dcdc-firmware`) were deleted from local disk and GitHub. Documentation lives entirely in this Obsidian vault (synced via iCloud) for now. Firmware repos to be re-created when implementation resumes — planned scope below for reference.

| Planned Repo | Target MCU(s) | Scope |
|------|-----|----------|
| **pdu-pfc-firmware** *(to recreate)* | dsPIC33AK (MSCSICPFC/REF5) | Vienna PFC control, system FSM, CAN master, relay/contactor/fan |
| **pdu-dcdc-firmware** *(to recreate)* | 1× dsPIC33CK256MP506 supervisor + 3× dsPIC33CK256MP506 leg slaves | 3-leg DAB per DS70005603A, CC/CV, 120° phase-lock, CAN-FD |

> [!note] Workspace sync
> This Obsidian vault syncs via iCloud. No git tracking is currently in place for the docs workspace.

## Research

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/PFC/01-3-Phase PFC Topology Selection]] -- Vienna rectifier vs B6, Swiss rectifier, two-level VSI
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/02-DC-DC Topology Trade Study]] -- LLC vs DAB vs PSFB vs CLLC vs SRC
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/05-Commercial Reference Designs Survey]] -- Wolfspeed, ST, Infineon, onsemi, TI, ADI platforms
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/PFC/10-Microchip Vienna PFC Reference Design]] -- Microchip Vienna PFC reference design evaluation
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/08-Microchip DAB Reference Design]] -- Microchip DAB reference design evaluation
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/03-Microchip SiC Device Selection]] -- Microchip SiC MOSFET selection and characterization
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/06-dsPIC33CH Controller Architecture]] -- Archived (Rev 0.9): retained for historical reference; PFC controller migrated to dsPIC33AK per MSCSICPFC/REF5 DS50002952B
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/18-Single DAB vs 3-Leg DAB 30kW Comparison]] -- First-principles comparison of single 30 kW DAB vs 3-leg interleaved DAB (verdict: 3-leg confirmed independent of DS70005603A turnkey reference)

---

## Revision History

| Rev | Date       | Author        | Changes       |
| --- | ---------- | ------------- | ------------- |
| 0.1 | 2025-06-02 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to dsPIC33CH / DAB / Microchip ecosystem |
| 0.3 | 2026-02-23 | Manas Pradhan | Updated for 4-board architecture (AC-Entry merger), removed KiCad references (superseded by Rev 0.5 5-board restructure) |
| 0.4 | 2026-02-24 | Manas Pradhan | Added Components folder with board-wise component selection, quantities, cost analysis |
| 0.5 | 2026-02-24 | Manas Pradhan | Restructured to 5-board architecture (AC-Entry + PFC split), single heatsink, 3U rack enclosure (482 x 320 x 133.5 mm) |
| 0.6 | 2026-02-26 | Manas Pradhan | **Dual-PIM architecture:** CTRL-01 eliminated, replaced by 2× MA330049 PIMs on PFC and DAB boards. Firmware split into pdu-pfc-firmware + pdu-dab-firmware. Updated PCB layout, component, and firmware references. |
| 0.7 | 2026-02-26 | Manas Pradhan | **Architecture A migration:** Module becomes open-frame sub-assembly for managed cabinet. AC-Entry MCB removed (→ cabinet backplane per-slot MCB). AC-ENTRY-03 → AC-ENTRY-04 (~247mm). Added cabinet backplane design doc. |
| 0.8 | 2026-03-12 | Manas Pradhan | **Polymorphic DC-DC migration:** Replaced 3-phase interleaved DAB with Asymmetric Dual Full-Bridge (Microchip Polymorphic reference, DS00005741A). Output narrowed to 150-650 VDC / 0-60 A. DC-DC controller changed to dsPIC33CK256MP506 (single-core). 4× MSC025SMA120B4 + SiC Schottky diodes replace 24× MSC080SMA120B. DC bus ~700V. Firmware repo renamed pdu-dcdc-firmware. ~$300/module savings. |
| 0.9 | 2026-04-21 | Manas Pradhan | **PFC reference re-aligned to MSCSICPFC/REF5 (DS50002952B):** PFC power stage moves from MSCSM120VR1M16CTPAG triple Vienna module to discrete 6× 700 V mSiC MOSFETs + 12× 1200 V mSiC Schottky diodes per the current Microchip reference. PFC controller migrates from dsPIC33CH512MP506 (MA330049 PIM, dual-core) to dsPIC33AK DSC (single-core, double-precision FP, integrated CAN-FD). 140 kHz switching, 98.6% peak η, 700 V DC bus retained. MA330049 PIM carrier eliminated. Downstream docs (thermal, BOM/cost, PCB layout, firmware-design sub-docs, PM epics) flagged for refresh. DC-DC stage unchanged. |
