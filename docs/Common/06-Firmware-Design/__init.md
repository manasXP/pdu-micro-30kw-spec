---
tags: [PDU, firmware, dsPIC33AK, dsPIC33CK, DAB, 3-leg-interleave, implementation, index]
created: 2026-02-22
updated: 2026-04-22
status: partial-stale — Rev 1.0 architecture banner added; per-sub-doc content refresh tracked in EP-03
---

# 06 – Firmware Design: Implementation Details

> [!warning] Rev 1.1 Migration — DC-DC Becomes Multi-MCU (4× dsPIC33CK)
> The DC-DC architecture changed materially in Rev 1.0/1.1 (2026-04-22): **single dsPIC33CK (Polymorphic) → 4 MCUs (1 supervisor dsPIC33CK + 3 leg dsPIC33CK)** per Microchip DS70005603A × 3 legs. Rev 1.1 retires the per-leg PIC16F1764 primary-aux + V_BUS opto sense chain that DS70005603A specifies — V_BUS is distributed on intra-module CAN-FD from PFC. This parent index and the child sub-docs (01–07) were written against the Rev 0.9 single-dsPIC33CK DC-DC partition. **Content below is frozen pending firmware-repo migration.** Use [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] (Rev 1.1) as the authoritative architecture source; the sub-doc-level HS-PWM / ADC / FSM refresh is tracked in [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-PM/Epics/EP-03 Firmware Bring-Up]].
>
> Key material changes that sub-docs will need to absorb in a follow-up refresh:
> - **State machines**: supervisor FSM (arbitrator) + per-leg FSM (identical across 3 legs) replaces single DC-DC FSM.
> - **Power-on**: sequential per-leg enable (Leg A → B → C at 100 ms intervals) + 1 V/ms V_OUT slew cap per DS70005603A §2.
> - **Faults**: per-leg OVP 950 V / OCP / OTP / DESAT aggregate into supervisor → system FSM. **Degraded-mode operation** (2/3 or 1/3 legs) is a first-class state.
> - **Light-load**: **phase-shedding** (3→2→1 active legs) + adaptive F_sw (100 → 230 kHz) replaces duty-cycle minimum pulse + burst.
> - **CAN**: 5 intra-module nodes (PFC, supervisor, 3 legs) vs 2 prior. Message IDs 0x101–103 (supervisor→leg) and 0x201–203 (leg→supervisor) standardized. PFC broadcasts V_BUS at 1 kHz on 0x001.
> - **ADC (per-leg dsPIC33CK)**: I_P, I_S, V_OUT, I_OUT, T_HS. V_BUS consumed from intra-module CAN-FD (not a local ADC channel). Aggregate V_OUT / I_OUT on supervisor via CAN-FD sum.
> - **NP balancing**: PFC-only; unchanged.
>
> The prior Rev 0.9 banner (PFC dsPIC33CH → dsPIC33AK migration) is also still open at sub-doc level — both migrations will be addressed in the firmware-repo refresh pass.

This sub-folder extends [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] with implementation-level detail needed to write production C code. The parent document defines the **PFC PIM + DC-DC controller architecture** (PFC PIM: MA330049 with dsPIC33CH512MP506 dual-core; DC-DC controller: dsPIC33CK256MP506 single-core on DC-DC board), HS-PWM resource mapping, ADC allocation, control loop structures, CAN frame formats (inter-module and intra-module), and protection thresholds. **These sub-documents do not duplicate that content** — they cover the gaps: state machine transitions, pseudocode, DMA configuration, fault recovery logic, light-load algorithms, and CAN master sequencing.

---

## Sub-Documents

| # | Document | Gap Addressed | Dependencies |
|---|----------|---------------|--------------|
| 01 | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/01-Application State Machine]] | PFC PIM FSM (11 states) + DC-DC controller FSM (6 states), transition tables, inter-controller CAN coordination | None (defines state vocabulary for all others) |
| 02 | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/02-Power-On Sequence and Ramp Control]] | PFC PIM orchestrates DC-DC controller startup via CAN; ramp profiles, lock detection | 01 (state names) |
| 03 | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/03-Fault State Machine and Recovery]] | Fault classification, inter-controller fault propagation via CAN, derate curves, logging, retry logic | 01 (FAULT/DERATE states) |
| 04 | [[04-DC-DC Light-Load Mode]] | Light-load duty-cycle reduction, burst mode | 01 (ONLINE sub-states) |
| 05 | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/05-CAN Master and Module Stacking]] | 2 nodes/module, intra-module CAN protocol, master FSM, enable sequencing, failover, redistribution | 01 (state vocabulary), 03 (fault handling) |
| 06 | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/06-ADC Pipeline and DMA Configuration]] | Per-controller ADC allocation, DMA buffers, inter-controller CAN data sharing (V_bus, V_out) | None |
| 07 | [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware-Design/07-Neutral Point Balancing]] | P-controller implementation, zero-sequence injection | None |

## Reading Order

1. **Start with 01** — it defines the state machines: PFC PIM FSM (11 states incl. `WAIT_DCDC_READY`) and DC-DC controller FSM (6 states) referenced everywhere else
2. **Then 02 + 03** — power-on sequence (PFC PIM orchestrates DC-DC controller via CAN) and fault handling (inter-controller fault propagation) flesh out the state transitions
3. **04–07 in any order** — each is self-contained once you know the state vocabulary

## Cross-References to Existing Documents

| Existing Document | Relevance |
|-------------------|-----------|
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]] | Parent specification — dual-PIM HS-PWM map, per-PIM ADC, control loops, intra/inter-module CAN frames |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/08-Power-On Sequence and Inrush Management]] | HW-side inrush (NTC, relay, contactor) — complementary to 02 (FW-side ramps) |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/09-Protection and Safety]] | Protection thresholds, insulation, compliance — complementary to 03 (FW fault FSM) |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] | Junction temperature limits and derating curves — input to 03 (thermal derate) |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] | DAB operating frequency, ZVS boundaries — input to 04 (light-load thresholds) |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/02-Magnetics Design]] | DAB transformer and series inductance — input to 04 and 07 |
| [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/06-dsPIC33CH Controller Architecture]] | Dual-core architecture, PWM generators, inter-core mailbox |

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft — 7 sub-documents |
| 0.2 | 2026-02-23 | Manas Pradhan | Updated for dsPIC33CH/DAB migration: renamed 04 (LLC Burst Mode → DAB Light-Load Mode), updated all cross-references |
| 0.3 | 2026-02-26 | Manas Pradhan | **Dual-PIM architecture:** updated all sub-document descriptions for split PFC PIM + DAB PIM FSMs, per-PIM ADC, inter-PIM CAN coordination, 2-node/module CAN stacking |
| 0.4 | 2026-03-12 | Manas Pradhan | DC-DC topology change: DAB PIM → DC-DC controller (dsPIC33CK256MP506 single-core). Updated all sub-document descriptions. DAB → DC-DC throughout. Phase-shift → duty-cycle. |
| **1.0** | **2026-04-22** | **Manas Pradhan** | **3-leg DAB architecture (DS70005603A × 3).** DC-DC MCU count 1 → 7. Supervisor + per-leg FSM architecture added to parent firmware doc. Sub-doc content refresh deferred to firmware-repo migration (EP-03). |
