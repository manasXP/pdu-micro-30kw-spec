---
tags: [PDU, firmware, dsPIC33CH, implementation, index]
created: 2026-02-22
---

# 06 – Firmware Design: Implementation Details

This sub-folder extends [[06-Firmware Architecture]] with implementation-level detail needed to write production C code. The parent document defines the **dual-PIM architecture** (PFC PIM + DAB PIM, each an MA330049 with dsPIC33CH512MP506), per-PIM HS-PWM resource mapping, dual-core ADC allocation, control loop structures, CAN frame formats (inter-module and intra-module), and protection thresholds. **These sub-documents do not duplicate that content** — they cover the gaps: state machine transitions, pseudocode, DMA configuration, fault recovery logic, light-load algorithms, and CAN master sequencing.

---

## Sub-Documents

| # | Document | Gap Addressed | Dependencies |
|---|----------|---------------|--------------|
| 01 | [[01-Application State Machine]] | Split PFC PIM FSM (11 states) + DAB PIM FSM (6 states), transition tables, inter-PIM CAN coordination | None (defines state vocabulary for all others) |
| 02 | [[02-Power-On Sequence and Ramp Control]] | PFC PIM orchestrates DAB PIM startup via CAN; ramp profiles, lock detection | 01 (state names) |
| 03 | [[03-Fault State Machine and Recovery]] | Fault classification, inter-PIM fault propagation via CAN, derate curves, logging, retry logic | 01 (FAULT/DERATE states) |
| 04 | [[04-DAB Light-Load Mode]] | Light-load phase-shift reduction, pulse-skipping | 01 (RUN sub-states) |
| 05 | [[05-CAN Master and Module Stacking]] | 2 nodes/module, intra-module CAN protocol, master FSM, enable sequencing, failover, redistribution | 01 (state vocabulary), 03 (fault handling) |
| 06 | [[06-ADC Pipeline and DMA Configuration]] | Per-PIM ADC allocation, DMA buffers, inter-PIM CAN data sharing (V_bus, V_out) | None |
| 07 | [[07-Neutral Point Balancing]] | P-controller implementation, zero-sequence injection | None |

## Reading Order

1. **Start with 01** — it defines the dual-PIM state machines: PFC PIM FSM (11 states incl. `WAIT_DAB_READY`) and DAB PIM FSM (6 states) referenced everywhere else
2. **Then 02 + 03** — power-on sequence (PFC PIM orchestrates DAB PIM via CAN) and fault handling (inter-PIM fault propagation) flesh out the state transitions
3. **04–07 in any order** — each is self-contained once you know the state vocabulary

## Cross-References to Existing Documents

| Existing Document | Relevance |
|-------------------|-----------|
| [[06-Firmware Architecture]] | Parent specification — dual-PIM HS-PWM map, per-PIM ADC, control loops, intra/inter-module CAN frames |
| [[08-Power-On Sequence and Inrush Management]] | HW-side inrush (NTC, relay, contactor) — complementary to 02 (FW-side ramps) |
| [[09-Protection and Safety]] | Protection thresholds, insulation, compliance — complementary to 03 (FW fault FSM) |
| [[04-Thermal Budget]] | Junction temperature limits and derating curves — input to 03 (thermal derate) |
| [[01-Topology Selection]] | DAB operating frequency, ZVS boundaries — input to 04 (light-load thresholds) |
| [[02-Magnetics Design]] | DAB transformer and series inductance — input to 04 and 07 |
| [[06-dsPIC33CH Controller Architecture]] | Dual-core architecture, PWM generators, inter-core mailbox |

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft — 7 sub-documents |
| 0.2 | 2026-02-23 | Manas Pradhan | Updated for dsPIC33CH/DAB migration: renamed 04 (LLC Burst Mode → DAB Light-Load Mode), updated all cross-references |
| 0.3 | 2026-02-26 | Manas Pradhan | **Dual-PIM architecture:** updated all sub-document descriptions for split PFC PIM + DAB PIM FSMs, per-PIM ADC, inter-PIM CAN coordination, 2-node/module CAN stacking |
