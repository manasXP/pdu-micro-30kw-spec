---
tags: [pdu, pcb-layout, ac-entry, gate-driver, superseded]
created: 2026-02-23
status: superseded
---

# 03 — Gate Driver Layout

> [!note] Content Moved
> Gate driver layout for the Vienna PFC has moved to the [[07-PCB-Layout/PFC/__init|PFC Board]] documentation. The AC-Entry board (AC-ENTRY-02) no longer contains any gate drivers — it carries only AC input protection (Zone P), EMI filter (Zone A), and MCB.
>
> The PFC Board (PFC-01, 250×180 mm, 6L, 3 oz) now hosts the MSCSM120VR1M16CTPAG module and all 6 isolated gate driver ICs. All gate loop analysis, Kelvin source routing, driver decoupling, dV/dt immunity layout measures, SPI bus routing, and DESAT detection routing documentation is maintained in the PFC board sub-documents.

**Superseded — see [[07-PCB-Layout/PFC/__init|PFC Board]].**

## Cross-References

- [[07-PCB-Layout/PFC/__init|PFC Board]] — Current location of gate driver layout documentation
- [[07-PCB-Layout/AC-Entry/00-Merger Rationale]] — Partial un-merger rationale (section 7)
- [[01-Topology Selection]] — Gate driver and module selection rationale

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to MSCSM120VR1M16CTPAG module / dsPIC33CH |
| 0.3 | 2026-02-23 | Manas Pradhan | Migrated to AC-Entry board; updated cross-references |
| 0.4 | 2026-02-24 | Manas Pradhan | Superseded — all gate driver content moved to PFC Board (PFC-01); AC-ENTRY-02 has no gate drivers |
