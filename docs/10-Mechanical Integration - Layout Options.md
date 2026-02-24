---
tags: [PDU, mechanical, enclosure, layout, thermal]
created: 2026-02-24
status: draft
aliases: [Layout Options, Enclosure Layout Analysis]
---

# 10 — Mechanical Integration: Layout Options

## 1. Problem Statement

The current enclosure (455 × 300 × 94 mm, internal 452 × 297 × 91 mm) cannot physically accommodate all 4 PCBs and 2 heatsinks. This analysis identifies the dimensional conflicts, evaluates 3 layout options, and recommends Option C (tiered shelf-bracket arrangement) as the best trade-off.

### 1.1 Dimensional Conflicts

**Floor plan overflow:**
The AC-Entry board (300 × 180 mm) and DC-DC board (250 × 180 mm) exceed the 452 mm internal width in a side-by-side arrangement (300 + 250 = 550 mm) and exceed the 297 mm internal depth if stacked along the y-axis (180 + 180 = 360 mm). Even with the AC-Entry rotated (180 mm along x), the combined x-dimension is 180 + 250 = 430 mm — feasible, but leaves only 22 mm for the P2 bus bar and zero margin for Controller and Aux PSU boards.

**PCB-heatsink misalignment:**
The AC-Entry board (300 × 180 mm) does not align with the PFC heatsink (150 × 280 mm). Rotating the AC-Entry to 180 × 300 mm helps (180 mm wide fits above the 150 mm heatsink), but the 300 mm depth exceeds the 297 mm internal dimension by 3 mm.

**Height conflict:**
A single-tier height stack through the DC-DC zone totals:

| Layer | Height (mm) |
|-------|-------------|
| Baseplate | 1.6 |
| Heatsink fins | 40.0 |
| Heatsink base | 8.0 |
| TIM | 0.25 |
| Power PCB | 1.8 |
| DC-DC components (MOSFETs) | 15.0 |
| Air gap (minimum) | 5.0 |
| Controller/Aux PCB + standoffs + components | 17.6 |
| **Total** | **89.25** |

At 89.25 mm this barely fits in the 91 mm internal height — leaving only 1.75 mm top clearance, which is insufficient for wiring, thermal expansion, and manufacturing tolerance. Adding the Controller and Aux PSU boards in the same tier pushes the stack to 85–95 mm depending on component height, with effectively zero margin.

**No floor space for control boards:**
After placing the two power boards and two heatsinks, the remaining floor area is occupied by the air baffle zone. Controller (120 × 100 mm) and Aux PSU (100 × 80 mm) boards have no viable single-tier placement.

---

## 2. Option A: 3U 19" Full-Width Enclosure

**Approach:** Enlarge to standard 3U 19" rack format. Keep all board and heatsink sizes unchanged. Mount all 4 boards in a single tier.

### 2.1 Layout

```
    <──────────────────── 479 mm (internal) ────────────────────>

    FRONT PANEL [AC IN] [CAN] [ETH] [LEDs]
    [fin fan PFC]                               [fin fan DAB]
    ┌────────────────────────────────────────────────────────────┐ ^
    │                                                            │ |
    │  ┌──AC-Entry───┐  P2   ┌──DC-DC──────────────────────┐     │ |
    │  │  180 × 300  │ 22mm  │  250 × 180                  │     │ |
    │  │  (rotated)  │ bus   │                             │     │ |
    │  │             │ bar   │                             │     │ |
    │  │  PFC HS     │       │  DAB HS                     │     │ |
    │  │  150 × 280  │ air   │  280 × 280                  │     │ | 317
    │  │             │ bfl   │                             │     │ | mm
    │  │             │       │                             │     │ |
    │  └─────────────┘       └─────────────────────────────┘     │ |
    │                                                            │ |
    │  ┌──────────┐  ┌───────┐    (50 mm gap from power zone)    │ |
    │  │ Aux PSU  │  │ Ctrl  │    y = 230–317 mm                 │ |
    │  │ 100 × 80 │  │120×100│                                   │ |
    │  └──────────┘  └───────┘                                   │ v
    └────────────────────────────────────────────────────────────┘
    REAR PANEL        [DC+] [DC−] [PE]
```

### 2.2 Parameters

| Parameter | Value |
|-----------|-------|
| External | 482 × 320 × 133.5 mm |
| Internal | 479 × 317 × 130 mm |
| Volume | 20.6 L (+61% vs current 12.8 L) |
| Power density | 1.46 kW/L |
| 5-module stack | 15U |
| Board changes | None |
| Heatsink changes | None |
| Cost delta | +$10–20/unit |

### 2.3 Assessment

**Pros:**
- No board or heatsink redesign required
- Standard 19" rack format — widely available enclosure vendors
- 43 mm top clearance provides massive thermal and wiring margin
- Room for future board expansion or additional filtering

**Cons:**
- 61% volume increase — poor space utilization for a 30 kW module
- Power density drops from 2.34 kW/L to 1.46 kW/L (uncompetitive)
- 150 kW stack requires 15U rack space (vs ~10U originally)
- Weight increases ~3 kg due to larger enclosure

**Verdict:** Viable but oversized. Acceptable only if rack space is not constrained.

---

## 3. Option B: Reduced Boards + Modest Enclosure Increase

**Approach:** Shrink both power board sizes by 20 mm per axis. Keep the 94 mm height. Increase enclosure width to 500 mm.

### 3.1 Board Size Changes

| Board | Current | Reduced | Change |
|-------|---------|---------|--------|
| AC-Entry | 300 × 180 | 280 × 160 | −20 mm each axis |
| DC-DC | 250 × 180 | 230 × 160 | −20 mm each axis |
| Controller | 120 × 100 | 120 × 100 | unchanged |
| Aux PSU | 100 × 80 | 100 × 80 | unchanged |

### 3.2 Critical Problem: Heatsink Thermal Failure

Heatsinks cannot shrink proportionally with the boards. Reducing the DAB heatsink from 280 × 280 mm to 230 × 160 mm cuts surface area by 53%, pushing thermal resistance from Rth_sa = 0.05 °C/W to approximately 0.14 °C/W.

**DAB heatsink temperature at full load (691 W):**

```
T_heatsink = T_ambient + (P_total × Rth_sa)
T_heatsink = 55 + (691 × 0.14) = 152 °C    ← THERMAL FAILURE
```

The heatsink would exceed the 95 °C absolute maximum surface temperature. Even at 45 °C ambient, T_heatsink = 142 °C — still catastrophic.

Keeping full-size heatsinks (150 × 280 + 280 × 280 = 430 mm along x, 280 mm along y) leaves zero floor space for Controller/Aux PSU boards even in the enlarged 500 × 315 mm enclosure. They must be bracket-mounted — which converges to Option C.

### 3.3 Parameters

| Parameter | Value |
|-----------|-------|
| External | 500 × 315 × 94 mm |
| Internal | 497 × 312 × 91 mm |
| Volume | 14.8 L (+16%) |
| Board changes | Significant PCB re-spins for both power boards |
| Cost delta | +$15–25/unit (PCB NRE + larger enclosure) |

### 3.4 Assessment

**Pros:**
- Maintains low profile (94 mm height)

**Cons:**
- Requires 2 major PCB re-spins (~$5k NRE each)
- 20 mm reductions stress component density on power boards
- Heatsink downsizing causes thermal failure at full load
- Full-size heatsinks don't fit with control boards in-plane

**Verdict:** Not viable as a standalone solution — converges toward Option C once heatsink constraints are respected.

---

## 4. Option C: Tiered Shelf-Bracket Arrangement — RECOMMENDED

**Approach:** Keep the existing 455 × 300 mm footprint. Add 12 mm to enclosure height. Mount Controller and Aux PSU on a shelf bracket above the DC-DC board. Apply minor board trims only (3–5 mm).

### 4.1 Floor Plan (Top View)

```
    <──────────────── 452 mm (internal) ──────────────>

    FRONT PANEL [AC IN] [CAN] [ETH] [LEDs]
    [fin fan PFC]                        [fin fan DAB]
    ┌─────────────────────────────────────────────────┐ ^
    │                                                 │ |
    │  ┌─AC-Entry──┐  P2  ┌──DC-DC────────────────┐   │ |
    │  │ 177×295   │ 22mm │  247×180              │   │ |
    │  │ (rotated) │ bus  │                       │   │ |
    │  │           │ bar  │  [DC bus input]       │   │ |
    │  │ Zone P 55 │      │  [Primary H-bridges]  │   │ |
    │  │ Zone A 42 │      │  [Transformers]       │   │ | 297
    │  │ Zone B 100│      │  [Secondary bridges]  │   │ | mm
    │  │ Zone C 50 │      │  [Output caps]        │   │ |
    │  │ Zone D 48 │      │                       │   │ |
    │  │           │      │  ····shelf above····  │   │ |
    │  │ PFC HS    │ air  │  [Ctrl]  [Aux PSU]    │   │ |
    │  │ 150×280   │ bfl  │  DAB HS 280×280       │   │ |
    │  └───────────┘      └───────────────────────┘   │ |
    │                                                 │ v
    └─────────────────────────────────────────────────┘
    REAR PANEL        [DC+] [DC−] [PE]

    x-axis: 177 + 22 + 247 = 446 mm (6 mm margin)
    y-axis: AC-Entry 295 mm in 297 mm (2 mm margin)
```

### 4.2 Cross-Section (Side View, Through DC-DC Zone)

```
    <────────── 297 mm (depth) ──────────>
    ┌─────────────────────────────────────┐  ^ 103 mm
    │  TOP COVER                          │  |  internal
    │                              12 mm  │  |  clearance
    │  ┌─Controller PCB─┐ ┌─Aux PSU─┐     │  |  ↕ 20 mm
    │  │  120 × 100     │ │ 100 × 80│     │  |  (bracket
    │  └────────────────┘ └─────────┘     │  |   assembly)
    │  ════ shelf bracket (Al, slotted) ═ │  |  ↕ 2 mm
    │           5 mm air gap              │  |
    │  ┌─DC-DC comps (15 mm MOSFETs)────┐ │  |
    │  │====== DC-DC PCB (1.8 mm) ======│ │  |
    │  │────── TIM (0.25 mm) ───────────│ │  |
    │  │###### HS BASE (8 mm) ##########│ │  |
    │  │|||||| HS FINS (40 mm) |||||||||│ │  |
    │  └────────────────────────────────┘ │  |
    │  ── BASEPLATE (1.6 mm) ──────────   │  v
    └─────────────────────────────────────┘
```

### 4.3 Height Stack Verification

| Layer | Height (mm) | Cumulative (mm) |
|-------|-------------|-----------------|
| Baseplate | 1.6 | 1.6 |
| Heatsink fins | 40.0 | 41.6 |
| Heatsink base | 8.0 | 49.6 |
| TIM | 0.25 | 49.85 |
| Power PCB | 1.8 | 51.65 |
| DC-DC components (MOSFETs) | 15.0 | 66.65 |
| Air gap | 5.0 | 71.65 |
| Shelf bracket | 2.0 | 73.65 |
| Ctrl/Aux standoffs | 6.0 | 79.65 |
| Ctrl/Aux PCB | 1.6 | 81.25 |
| Ctrl/Aux components | 10.0 | 91.25 |
| **Top clearance** | **11.75** | **103.0** |

> [!tip] Height margin
> 11.75 mm top clearance provides adequate room for wire harness routing above the Controller board and manufacturing tolerance. The original 91 mm internal height left only 1.75 mm — the 12 mm height increase resolves this critical constraint.

### 4.4 Board Dimensional Changes (Minor)

| Board | Current | Revised | Delta | How |
|-------|---------|---------|-------|-----|
| AC-Entry | 300 × 180 | 295 × 177 | −5 mm, −3 mm | Trim Zone P (−5 mm along y), trim short side (−3 mm along x) |
| DC-DC | 250 × 180 | 247 × 180 | −3 mm, 0 | Trim output zone (−3 mm along x) |
| Controller | 120 × 100 | unchanged | 0 | — |
| Aux PSU | 100 × 80 | unchanged | 0 | — |

These are minor edge trims that do not require zone re-architecture or component relocation. The AC-Entry Zone P reduction removes a small amount of copper pour margin around the bypass relay area. The DC-DC trim reduces the output capacitor spacing by 3 mm, well within standard placement tolerances.

### 4.5 Shelf Bracket Specification

| Parameter | Value |
|-----------|-------|
| Material | Aluminum 6063-T5, 2 mm sheet |
| Dimensions | 247 × 180 mm (matches DC-DC board footprint) |
| Surface treatment | Chromate conversion + conductive finish |
| Perforation | Slotted pattern, 3 mm × 15 mm slots, 40% open area |
| Mounting | 4× M3 standoffs to DC-DC board corner standoffs or heatsink posts |
| Standoff height | 5 mm (above tallest DC-DC component) |
| Board mounting | 8× M3 tapped holes for Controller (4) + Aux PSU (4) standoffs |
| Weight | ~0.15 kg |
| Cost | ~$5–8 per unit |

> [!note] EMC shielding benefit
> The grounded aluminum bracket provides an EMC shield plane between the power section (DC-DC board below) and the control section (Controller/Aux PSU above). This supplements the optional internal EMC partition described in [[10-Mechanical Integration#10. EMC Enclosure Considerations]].

### 4.6 Summary

| Parameter | Value | Change vs Current |
|-----------|-------|--------------------|
| External | 455 × 300 × 106 mm | +12 mm height only |
| Internal | 452 × 297 × 103 mm | +12 mm height only |
| Volume | 14.4 L | +12.5% |
| Power density | 2.08 kW/L | competitive |
| 5-module stack | ~12U | acceptable |
| Heatsink changes | None | Rth_sa preserved |
| Board re-spins | Minor trims (no re-architecture) | Low NRE |
| New BOM item | Shelf bracket (~$5–8) | +$8–13/unit total |

---

## 5. Trade-Off Comparison

| Criterion | Option A (3U Rack) | Option B (Reduced Boards) | Option C (Shelf Bracket) |
|-----------|-------------------|--------------------------|-------------------------|
| External dimensions | 482 × 320 × 133.5 | 500 × 315 × 94 | **455 × 300 × 106** |
| Volume increase | +61% | +16% | **+12.5%** |
| Power density (kW/L) | 1.46 | 2.03 | **2.08** |
| Board changes | None | 2 major re-spins | **Minor trims only** |
| Heatsink changes | None | Thermal failure or bracket needed | **None** |
| NRE cost | ~$0 | ~$10k | **~$0** |
| Per-unit cost delta | +$10–20 | +$15–25 | **+$8–13** |
| 5-module stack height | 15U | ~11U | **~12U** |
| Thermal integrity | Preserved | **Compromised** | Preserved |
| Footprint change | +6%, +7% | +10%, +5% | **0%** |
| Serviceability | Good | Good | Acceptable (+5 min) |

> [!tip] Recommendation
> **Option C is recommended.** It preserves the existing 455 × 300 mm footprint, maintains thermal integrity of both heatsinks, requires only minor board trims (no re-architecture), and adds the least cost. The 12 mm height increase is the minimum change needed to resolve the dimensional conflict.

---

## 6. Option C — Detailed Justification

### 6.1 Same Footprint

The 455 × 300 mm footprint is preserved, meaning rack rail mounting points, backplane connectors, and inter-module spacing remain unchanged. A 150 kW stack of 5 modules increases from ~10U to ~12U — a 2U penalty that is acceptable for most DC fast charging cabinet designs.

### 6.2 Thermal Integrity

Both heatsinks remain at their validated sizes:
- PFC heatsink: 150 × 280 mm, Rth_sa = 0.12 °C/W → T_hs = 98.6 °C at worst case ✓
- DAB heatsink: 280 × 280 mm, Rth_sa = 0.05 °C/W → T_hs = 89.6 °C at worst case ✓

No thermal re-analysis is needed. All junction temperature margins from [[04-Thermal Budget]] remain valid.

### 6.3 Short S2 Harness

The Controller board sits directly above the DC-DC board on the shelf bracket. The S2 harness (Controller → DC-DC, 16-pin DAB PWM + sense) drops ~50 mm vertically through a slot in the bracket. This is well within the 200 mm harness length limit specified in [[07-PCB-Layout/00-Board Partitioning#6. Harness Design Rules]].

### 6.4 EMC Shielding

The grounded aluminum shelf bracket provides a conductive shield plane between the high-dV/dt power switching below and the sensitive analog/digital circuits above. Combined with the slotted perforation for airflow, it acts as a waveguide-below-cutoff EMC filter for frequencies above ~5 GHz.

### 6.5 Lowest Incremental Cost

| Cost Item | Delta |
|-----------|-------|
| Enclosure height increase (12 mm taller stamping) | +$3–5/unit |
| Shelf bracket (machined Al, slotted) | +$5–8/unit |
| **Total** | **+$8–13/unit** |

No PCB re-spin NRE. No heatsink tooling changes. Minimal BOM additions.

---

## 7. Option C — BOM Addition

### 7.1 Shelf Bracket Assembly

| Item | Description | Qty | Unit Cost (@100) | Ext Cost |
|------|-------------|-----|-------------------|----------|
| Shelf bracket | 6063-T5 Al, 2 mm, 247×180 mm, slotted, chromate | 1 | $5.00–8.00 | $5.00–8.00 |
| M3 × 10 standoffs (bracket to heatsink posts) | Brass, nickel-plated, female-female | 4 | $0.15 | $0.60 |
| M3 × 6 standoffs (Controller to bracket) | Nylon, M3, female-female | 4 | $0.10 | $0.40 |
| M3 × 6 standoffs (Aux PSU to bracket) | Brass, M3, nickel-plated | 4 | $0.15 | $0.60 |
| M3 × 5 screws (bracket mounting) | Pan-head, zinc-plated | 4 | $0.03 | $0.12 |
| M3 × 5 screws (board mounting) | Pan-head (Controller: nylon; Aux: steel) | 8 | $0.04 | $0.32 |
| **Subtotal** | | | | **$7.04–10.04** |

This bracket assembly replaces the former floor-mounted standoffs for the Controller and Aux PSU boards (saving ~$1.50 in floor standoffs and screws), for a net BOM delta of approximately **+$5.50–8.50/unit**.

---

## 8. Option C — Risk Register

| # | Risk | Severity | Mitigation |
|---|------|----------|------------|
| R1 | **Controller/Aux PSU in warm zone** — ambient above DC-DC may reach 70–85 °C at full load | Medium | All passive components rated ≥105 °C; dsPIC33CH512MP506 rated to 125 °C (already spec'd); bracket perforation allows convective airflow; add small heatsink to MCU if needed |
| R2 | **S1 harness length** — Controller-to-AC-Entry PFC harness at ~200 mm routing limit | Low | Route along heatsink top surface and air baffle edge; if >200 mm, add mid-span ferrite bead for EMI suppression |
| R3 | **Bracket airflow restriction** — solid bracket would block convective cooling of DC-DC top-side components | Medium | 40% open area slotted pattern ensures adequate convection; validate with CFD simulation |
| R4 | **Serviceability** — must remove bracket + small boards to access DC-DC board | Low | Adds ~5 min to service time; bracket uses 4 captive screws for tool-free quick release; Controller/Aux disconnect via latching connectors |
| R5 | **Vibration coupling** — bracket may amplify vibration to control boards | Low | Bracket natural frequency >200 Hz (thin Al plate, short standoffs); silicone dampers at mounting points if resonance detected during vibration testing |

---

## 9. Updated Assembly Sequence (Option C Modifications)

The assembly sequence from [[10-Mechanical Integration#11. Assembly Sequence]] is modified as follows:

| Step | Change |
|------|--------|
| 9 (was: install Aux PSU standoffs on floor) | **Replaced:** Install shelf bracket onto DC-DC heatsink posts (4× M3 × 10 standoffs) |
| 10 (was: mount Aux PSU on floor) | **Replaced:** Mount Aux PSU onto shelf bracket (4× M3 × 6 brass standoffs + screws) |
| 11 (was: install Controller standoffs on floor) | **Replaced:** Mount Controller onto shelf bracket (4× M3 × 6 nylon standoffs + screws) |
| 12 (was: mount Controller on floor) | **Removed** (merged into step 11) |

All subsequent harness connections (steps 13–26) remain unchanged. The S2 harness (step 14) routes vertically through a bracket slot rather than horizontally across the enclosure floor.

---

## 10. Cross-References

- [[10-Mechanical Integration]] — Parent mechanical integration document
- [[07-PCB-Layout/00-Board Partitioning|00-Board Partitioning]] — Board dimensions, harness specifications
- [[04-Thermal Budget]] — Loss allocation validating heatsink sizing
- [[Components/__init|Component Cost Summary]] — Per-module cost breakdown
- [[Components/05-Thermal and Mechanical]] — Heatsink, fan, and enclosure component selection

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-24 | Manas Pradhan | Initial draft — dimensional conflict analysis, 3 layout options, Option C recommendation with shelf-bracket design |
