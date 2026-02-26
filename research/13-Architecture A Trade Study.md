---
tags: [pdu-micro, research, architecture, hot-swap, cabinet, backplane]
created: 2026-02-26
status: approved
---

# Architecture A Trade Study — Cabinet Backplane Migration

> [!tip] Decision: **ADOPT Architecture A** (hot-swap modular with managed cabinet backplane).
> The PDU module becomes an open-frame sub-assembly without its own enclosure. A managed cabinet backplane provides per-slot D-curve 63A MCBs, AC/DC bus distribution, CAN bus, and shared cooling. This aligns with industry practice (Huawei, Infypower, Winline, Mida) and enables hot-swap serviceability.

## 1. Why We Are Switching

### 1.1 Serviceability

The current 3U rack-mount design requires powering down the entire charger to replace a faulted module. With Architecture A, a technician slides out the faulted module and inserts a replacement while the remaining 4 modules continue charging at reduced power (120 kW). Mean time to repair drops from ~30 minutes (rack unmount + rewiring) to ~2 minutes (slide-out/slide-in).

### 1.2 Industry Alignment

As documented in [[12-MCB Retention Analysis]] §Industry Research, all major DC fast charger vendors shipping >100 kW systems use Architecture A:

| Vendor | Product | Module Rating | Architecture |
|--------|---------|---------------|-------------|
| Huawei | HiCharger | 30–40 kW | Hot-swap modules in managed cabinet |
| Infypower | IPM series | 20–40 kW | Slide-in modules, backplane bus |
| Winline | WL series | 30 kW | Hot-swap power modules |
| Mida | EV charger modules | 20–30 kW | Managed cabinet backplane |

No major vendor ships a self-contained rack-mount module for multi-module stacking — the cabinet always manages per-slot protection, bus distribution, and cooling.

### 1.3 Per-Slot Protection at Cabinet Level

The [[12-MCB Retention Analysis]] identified that the internal MCB could be safely removed **if** the cabinet provides per-module breakers. Architecture A satisfies this condition: the cabinet backplane includes one D-curve 63A 3-pole MCB per slot, providing identical overcurrent protection to the former on-board MCB but at the cabinet level. This meets all five safety conditions from the original analysis:

1. **Protection coordination** — per-slot 63A MCB matches module rating (was: single 300A main breaker)
2. **Selective tripping** — only the faulted slot trips (unchanged behavior)
3. **Firmware failure backstop** — hardware MCB per slot (unchanged)
4. **Short-circuit wiring protection** — 63A MCB magnetic trip (unchanged)
5. **Standards compliance** — per-module overcurrent protection present (location changed, not eliminated)

## 2. Architecture Comparison

| Aspect | Current (Self-Contained 3U) | Architecture A (Cabinet Backplane) |
|--------|----------------------------|-----------------------------------|
| Module form factor | 482×320×133.5mm enclosed 3U rack | Open-frame sub-assembly, ~440×320×120mm |
| Module enclosure | Sheet metal, IP20, panels, fans | None — cabinet provides enclosure |
| Per-module MCB | Internal on AC-Entry board | Cabinet backplane per-slot MCB |
| AC input | Panel-mount M6 studs (P1a) | Blind-mate backplane connector |
| DC output | Panel-mount M8 studs (P3b) | Blind-mate backplane connector |
| CAN bus | Daisy-chain front/rear panel connectors | Backplane bus with slot addressing |
| Cooling | Per-module front exhaust fans | Cabinet-level shared fan tray |
| Serviceability | Power-down, unmount from rack | Hot-swap slide-out/slide-in |
| Module weight | ~18 kg (with enclosure) | ~12 kg (open-frame, no fans/enclosure) |
| Module cost | ~$1,995 @100 | ~$1,806 @100 (saves $189) |

## 3. Cost Impact

### 3.1 Module Cost Savings

| Item Removed | Savings @100 |
|-------------|-------------|
| Internal MCB (Schneider iC60N D63A) | $18.00 |
| DIN rail segment | $1.50 |
| P1b MCB output connector | $10.00 |
| AC-Entry PCB area reduction (~280→~247mm) | $5.00 |
| Sheet metal enclosure (3U rack) | $90.00 |
| Front exhaust fans (2-3×) | $60.00 |
| Rack ears, handles, latches | $4.50 |
| **Module savings** | **~$189.00** |

### 3.2 Cabinet Amortized Cost (per module)

| Item Added | Cost @100 (5-slot cabinet) | Per-module amortized |
|-----------|--------------------------|---------------------|
| Cabinet enclosure (outdoor-rated) | $400.00 | $80.00 |
| Backplane PCB + connectors | $180.00 | $36.00 |
| 5× D-curve 63A MCBs | $90.00 | $18.00 |
| Main disconnect switch | $25.00 | $5.00 |
| Fan tray (4× 120mm fans) | $50.00 | $10.00 |
| DC output bus + contactors | $120.00 | $24.00 |
| CAN bus distribution | $15.00 | $3.00 |
| **Cabinet per-module cost** | | **~$176.00** |

### 3.3 Net Cost Impact

| Metric | Value |
|--------|-------|
| Module savings | −$189.00 |
| Cabinet amortized per module | +$176.00 |
| **Net savings per module** | **~$13.00** |
| Net savings per 5-module system | ~$65.00 |

> [!note] Value Proposition
> The net cost impact is approximately neutral (~$13/module savings). The primary value of Architecture A is **serviceability and modularity**, not cost reduction. Hot-swap capability, reduced MTTR, and industry-standard form factor justify the migration.

## 4. Impact on Module Design

### 4.1 AC-Entry Board (AC-ENTRY-03 → AC-ENTRY-04)

- **Zone MCB eliminated** — shrinks board from ~280mm to ~247mm
- **P1a connector changes** — from panel-mount M6 studs to backplane-mating connector
- MCB safety function moved to cabinet backplane (unchanged protection level)
- Board retains Zone P (power entry, NTC, relays) and Zone A (EMI filter)

### 4.2 Mechanical Changes

- No standalone 3U enclosure — module is open-frame sub-assembly
- Heatsink retained as module-level component (~400×280mm)
- Fans removed from module — cabinet provides shared cooling
- Slide-rail interface replaces rack ears
- AC-Entry board still mounts vertically within cabinet slot

### 4.3 CAN Bus

- Daisy-chain replaced by backplane bus with slot addressing
- Module retains 2 CAN nodes (PFC PIM + DAB PIM)
- Module ID set by backplane slot position (replaces DIP switch)

## 5. Conditions Satisfied from Original MCB Analysis

Cross-referencing [[12-MCB Retention Analysis]] §When Removal Would Be Safe:

> The MCB would only be safely removable if:
> - The charger cabinet provides **per-module breakers** (one 63 A D-curve per PDU slot) ✅
> - OR the PDU is always sold as part of an integrated system where per-module protection is guaranteed at the cabinet level ✅

Both conditions are now met by Architecture A.

## 6. Decision

**Adopt Architecture A.** The PDU module transitions from a self-contained 3U rack-mount unit to an open-frame sub-assembly designed for a managed cabinet backplane. The AC-Entry board is redesignated AC-ENTRY-04 with the MCB zone removed. A concept-level cabinet backplane specification is documented in [[13-Cabinet Backplane Design]].

## 7. References

- [[12-MCB Retention Analysis]] — Original MCB retention analysis (now superseded by this decision)
- [[13-Cabinet Backplane Design]] — Cabinet backplane concept specification
- [[10-Mechanical Integration]] — Updated module mechanical design
- [[00-Board Partitioning]] — Updated board architecture
