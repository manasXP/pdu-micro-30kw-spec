---
tags: [PDU, mechanical, enclosure, layout, thermal, DAB, 3-leg-interleave]
created: 2026-02-24
updated: 2026-04-22
status: approved (Rev 1.0 form-factor update)
aliases: [Layout Options, Enclosure Layout Analysis]
---

# 10 — Mechanical Integration: Layout Options

## 1. Problem Statement

The original 4-board + dual-heatsink design (Option C, tiered shelf-bracket in a 455×300×106 mm enclosure) has been superseded by an open-frame Architecture A design with a single heatsink. **Rev 1.0 DAB migration (2026-04-22)** further grows the module envelope to accommodate 3 parallel DAB legs on DCDC-02. Key architectural landmarks:

1. **Single heatsink** ~**500×320 mm** (Rev 1.0, was 400×280 mm in Rev 0.8/0.9) spans PFC-02 + DCDC-02 (3 leg pockets).
2. **Open-frame module** (Architecture A) for managed cabinet; no standalone enclosure.
3. **Cabinet-level MCB** (63 A D-curve, 3-pole) on backplane, not on module.
4. **DCDC-02 Rev 1.0** hosts 3 bus-paralleled DAB legs (each per DS70005603A) arranged side-by-side with 120° PWM phase interleave.
5. **Module envelope ~480×340×120 mm**, ~12–14 kg (up ~40 mm / ~2 kg vs Rev 0.8/0.9).

This document retains the original dimensional conflict analysis and all three options for historical reference but Option A (open-frame, single heatsink) remains the preferred layout, now with the Rev 1.0 dimensional bump.

### 1.1 Dimensional Conflicts (Original Analysis)

**Floor plan overflow:**
The AC-Entry board (300 x 180 mm) and DC-DC board (250 x 180 mm) exceed the 452 mm internal width in a side-by-side arrangement (300 + 250 = 550 mm) and exceed the 297 mm internal depth if stacked along the y-axis (180 + 180 = 360 mm). Even with the AC-Entry rotated (180 mm along x), the combined x-dimension is 180 + 250 = 430 mm — feasible, but leaves only 22 mm for the P2 bus bar and zero margin for Controller and Aux PSU boards.

**PCB-heatsink misalignment:**
The AC-Entry board (300 x 180 mm) does not align with the PFC heatsink (150 x 280 mm). Rotating the AC-Entry to 180 x 300 mm helps (180 mm wide fits above the 150 mm heatsink), but the 300 mm depth exceeds the 297 mm internal dimension by 3 mm.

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

At 89.25 mm this barely fits in the 91 mm internal height — leaving only 1.75 mm top clearance, which is insufficient for wiring, thermal expansion, and manufacturing tolerance.

**No floor space for control boards:**
After placing the two power boards and two heatsinks, the remaining floor area is occupied by the air baffle zone. Controller (120 x 100 mm) and Aux PSU (100 x 80 mm) boards have no viable single-tier placement.

---

## 2. Option A: 3U 19" Rack — Single Heatsink + 5-Board Architecture — RECOMMENDED

**Approach:** Adopt a standard 3U 19" rack enclosure. Replace the dual PFC + DC-DC heatsinks with a single combined heatsink (~400 x 280 mm). Split the old AC-Entry board into a vertical rear-panel AC-Entry (zones P + A + MCB, ~280 x 130 mm) and a new heatsink-mounted PFC board (~250 x 180 mm, zones B/C/D). DC-DC board hosts a dsPIC33CK256MP506 controller. PFC PIM (MA330049, dsPIC33CH512MP506) plugs into PFC board.

### 2.1 Board Architecture (5 Boards)

| Board | Dimensions | Location | Content |
|-------|-----------|----------|---------|
| AC-Entry | ~280 x 130 mm | Vertical, rear panel | Zone P (power entry), Zone A (EMI filter), D-curve 63 A 3-pole MCB |
| PFC | ~250 x 180 mm | Heatsink-mounted (PFC zone) | Zone B (Vienna PFC), Zone C (DC bus), Zone D (DC output/contactor) |
| DC-DC | 250 x 180 mm | Heatsink-mounted (DC-DC zone) | Full-bridge DC-DC converter (4x MSC025SMA120B4 + SiC Schottky diodes + 1 transformer), dsPIC33CK256MP506 controller |
| DIN-Rail PSU | ~40 x 125 x 114 mm | DIN rail, near rear panel | Meanwell WDR-120-24, 24V/5A SELV supply (replaces former Aux PSU board) |

### 2.2 Layout (Top View)

```
    <──────────────────── 479 mm (internal) ────────────────────>

    FRONT PANEL [DC+] [DC−] [PE] [LEDs]        exhaust fans →
    ┌────────────────────────────────────────────────────────────┐ ^
    │  │                                                         │ |
    │  │  ═══════ Single Heatsink (~400 × 280 mm) ═══════       │ |
    │  │                                                         │ |
    │  │  ┌──DC-DC Board─────────┐  P2   ┌──PFC Board──┐       │ |
    │  │  │  250 × 180            │ bus   │  250 × 180  │       │ |
    │  │  │  DC-DC converter      │ bar   │  Vienna PFC │       │ |
    │  │  │                       │       │  Zones B/C/D│       │ |
    │  │  │                       │       │             │       │ | 317
    │  │  └───────────────────────┘       └─────────────┘       │ | mm
    │  │                                         P1b bus bar     │ |
    │  │                                         80-120mm        │ |
    │  ╠═══════════════════════════════╣                         │ |
    │  │   COOL INTAKE PLENUM          │                         │ |
    │  │   ←── airflow direction ──→   │                         │ |
    │  ╠═══════════════════════════════╣                         │ |
    │  ║ AC-Entry (vertical, 280×130)  ║   ← rear panel plane   │ |
    │  ║ P │ A │ MCB (DIN rail)        ║                         │ |
    │  ║ Controller on back face       ║                         │ |
    │  │                                 ┌──────────────┐     │ |
    │  │                                 │ WDR-120-24   │     │ |
    │  │                                 │ DIN-rail PSU │     │ v
    └────────────────────────────────────────────────────────────┘
    REAR PANEL  [AC IN] [CAN] [ETH]         ← intake air
```

### 2.3 Cross-Section (Side View)

```
    <────────── 317 mm (depth) ──────────>

    FRONT                                        REAR
    ┌─────────────────────────────────────────────┐  ^ 130 mm
    │                                 ║AC-Entry║  │  | internal
    │        ← cool intake plenum →   ║vert.  ║  │  |
    │                                 ║130mm  ║  │  |
    │                                 ║+Ctrl  ║  │  |
    │                                 ║on back║  │  |
    │──────────────────────────────────╠═══════╣  │  |
    │ ┌─ Power comps (15 mm) ─────────┐           │  |
    │ │══ PFC/DC-DC PCBs (1.8 mm) ═══│           │  |
    │ │── TIM (0.25 mm) ──────────────│           │  |
    │ │## HS BASE (8 mm) #############│           │  |
    │ │|| HS FINS (40 mm) ||||||||||||│           │  |
    │ └───────────────────────────────┘           │  |
    │  ── BASEPLATE (1.6 mm) ───────────────────  │  v
    └─────────────────────────────────────────────┘
              ↑ airflow rear-to-front ↑
```

### 2.4 Parameters

| Parameter | Value |
|-----------|-------|
| External | 482 x 320 x 133.5 mm (standard 3U) |
| Internal | 479 x 317 x 130 mm |
| Volume | 20.6 L |
| Power density | 1.46 kW/L |
| 5-module stack | 15U (3U x 5) |
| Heatsink | Single ~400 x 280 mm (replaces dual PFC + DC-DC) |
| Board count | 3 + DIN-rail PSU (AC-Entry, PFC, DC-DC + WDR-120-24) |
| Board changes | AC-Entry split into AC-Entry + PFC; others unchanged |
| P1b interconnect | Short bus bar, ~80-120 mm, ~5-8 nH |
| Cost delta | +$10-20/unit (3U enclosure offset by single heatsink savings) |

### 2.5 Assessment

**Pros:**
- **Single heatsink simplicity** — one heatsink replaces two, reducing BOM count, assembly steps, and thermal interface complexity
- **Vertical AC-Entry as natural air baffle** — separates the cool rear plenum from the hot power zone without a dedicated baffle part
- **MCB integration** — D-curve 63 A 3-pole DIN-rail MCB on the AC-Entry board provides overcurrent protection and rides through 75 A inrush (1.2x rated)
- **Standard 3U rack format** — widely available enclosure vendors, standard rack rails and mounting
- **Controller on DC-DC board** — dsPIC33CK256MP506 integrated on the DC-DC board; PFC PIM (MA330049, dsPIC33CH512MP506) on PFC board
- **Rear-to-front airflow** — clean unidirectional airflow path from rear intake plenum through heatsink fins to front exhaust; follows industry-standard AC-rear/DC-front convention for rack-mounted power equipment
- 43 mm top clearance provides ample thermal and wiring margin
- Room for future board expansion or additional filtering

**Cons:**
- 61% volume increase vs the original 455 x 300 x 94 mm enclosure
- Power density drops from 2.34 kW/L (original target) to 1.46 kW/L
- 150 kW stack requires 15U rack space (vs ~12U for Option C)
- Requires AC-Entry board split into two boards (AC-Entry + PFC) — one PCB re-spin
- P1b bus bar interconnect returns between AC-Entry and PFC boards

**Verdict:** Recommended. The single-heatsink simplification, natural air baffle from the vertical AC-Entry, MCB integration, and standard 3U form factor outweigh the volume and power density trade-offs.

---

## 3. Option B: Reduced Boards + Modest Enclosure Increase

**Approach:** Shrink both power board sizes by 20 mm per axis. Keep the 94 mm height. Increase enclosure width to 500 mm.

### 3.1 Board Size Changes

| Board | Current | Reduced | Change |
|-------|---------|---------|--------|
| AC-Entry | 300 x 180 | 280 x 160 | -20 mm each axis |
| DC-DC | 250 x 180 | 230 x 160 | -20 mm each axis |
| Controller | 120 x 100 | 120 x 100 | unchanged |
| Aux PSU | 100 x 80 | 100 x 80 | unchanged |

### 3.2 Critical Problem: Heatsink Thermal Failure

Heatsinks cannot shrink proportionally with the boards. Reducing the DC-DC heatsink from 280 x 280 mm to 230 x 160 mm cuts surface area by 53%, pushing thermal resistance from Rth_sa = 0.05 C/W to approximately 0.14 C/W.

**DC-DC heatsink temperature at full load (375 W):**

```
T_heatsink = T_ambient + (P_total x Rth_sa)
T_heatsink = 55 + (375 x 0.14) = 107.5 C    <- EXCEEDS LIMIT
```

The heatsink would exceed the 95 C absolute maximum surface temperature at 55 C ambient. At 45 C ambient, T_heatsink = 97.5 C — still marginal. The reduced DC-DC losses (375 W vs former 691 W) make this less catastrophic than before but still unacceptable.

Keeping full-size heatsinks (150 x 280 + 280 x 280 = 430 mm along x, 280 mm along y) leaves zero floor space for Controller/Aux PSU boards even in the enlarged 500 x 315 mm enclosure.

### 3.3 Parameters

| Parameter | Value |
|-----------|-------|
| External | 500 x 315 x 94 mm |
| Internal | 497 x 312 x 91 mm |
| Volume | 14.8 L (+16%) |
| Board changes | Significant PCB re-spins for both power boards |
| Cost delta | +$15-25/unit (PCB NRE + larger enclosure) |

### 3.4 Assessment

**Pros:**
- Maintains low profile (94 mm height)

**Cons:**
- Requires 2 major PCB re-spins (~$5k NRE each)
- 20 mm reductions stress component density on power boards
- Heatsink downsizing causes thermal failure at full load
- Full-size heatsinks don't fit with control boards in-plane

**Verdict:** Not viable as a standalone solution — converges toward shelf-bracket mounting once heatsink constraints are respected.

---

## 4. Option C: Tiered Shelf-Bracket Arrangement — SUPERSEDED

> [!warning] Superseded
> Option A (3U rack with single heatsink and 5-board architecture) is now recommended. Option C is retained for reference.

**Approach:** Keep the existing 455 x 300 mm footprint. Add 12 mm to enclosure height. Mount Controller and Aux PSU on a shelf bracket above the DC-DC board. Apply minor board trims only (3-5 mm).

### 4.1 Floor Plan (Top View)

```
    <──────────────── 452 mm (internal) ──────────────>

    FRONT PANEL [AC IN] [CAN] [ETH] [LEDs]
    [fin fan PFC]                        [fin fan DC-DC]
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
    │  │ 150×280   │ bfl  │  DC-DC HS 280×280     │   │ |
    │  └───────────┘      └───────────────────────┘   │ |
    │                                                 │ v
    └─────────────────────────────────────────────────┘
    REAR PANEL        [DC+] [DC−] [PE]

    x-axis: 177 + 22 + 247 = 446 mm (6 mm margin)
    y-axis: AC-Entry 295 mm in 297 mm (2 mm margin)
```

### 4.2 Summary

| Parameter | Value | Change vs Current |
|-----------|-------|--------------------|
| External | 455 x 300 x 106 mm | +12 mm height only |
| Internal | 452 x 297 x 103 mm | +12 mm height only |
| Volume | 14.4 L | +12.5% |
| Power density | 2.08 kW/L | competitive |
| 5-module stack | ~12U | acceptable |
| Heatsink changes | None | Rth_sa preserved |
| Board re-spins | Minor trims (no re-architecture) | Low NRE |
| New BOM item | Shelf bracket (~$5-8) | +$8-13/unit total |

### 4.3 Assessment

**Pros:**
- Preserves 455 x 300 mm footprint
- Maintains thermal integrity of both heatsinks
- Minor board trims only (no re-architecture)
- Lowest per-unit cost delta (+$8-13)

**Cons:**
- Dual heatsinks add assembly complexity and require air baffle between zones
- Controller/Aux PSU mounted in warm zone above DC-DC (70-85 C ambient)
- Shelf bracket adds serviceability overhead (~5 min per access)
- 4-board architecture constrains AC-Entry board routing density

**Verdict:** Superseded by Option A. While Option C offered the smallest footprint, the dual-heatsink complexity, warm-zone control board placement, and tight margins have been resolved more cleanly by the Option A 5-board + single-heatsink approach.

---

## 5. Trade-Off Comparison

| Criterion | Option A (3U Rack) RECOMMENDED | Option B (Reduced Boards) | Option C (Shelf Bracket) |
|-----------|-------------------------------|--------------------------|-------------------------|
| External dimensions | **482 x 320 x 133.5** | 500 x 315 x 94 | 455 x 300 x 106 |
| Volume | 20.6 L (+61%) | 14.8 L (+16%) | **14.4 L (+12.5%)** |
| Power density (kW/L) | 1.46 | 2.03 | **2.08** |
| Heatsink architecture | **Single (~400 x 280)** | Thermal failure | Dual (PFC + DC-DC) |
| Board count | 5 | 4 | 4 |
| Board changes | AC-Entry split (1 re-spin) | 2 major re-spins | **Minor trims only** |
| NRE cost | ~$3-5k | ~$10k | **~$0** |
| Per-unit cost delta | +$10-20 | +$15-25 | **+$8-13** |
| 5-module stack height | 15U | ~11U | **~12U** |
| Thermal integrity | **Preserved (single HS)** | **Compromised** | Preserved (dual HS) |
| Airflow architecture | **Rear-to-front, natural baffle** | Cross-flow | Cross-flow + air baffle |
| Controller thermal zone | **On DC-DC board** | Floor-mounted | Warm (above DC-DC) |
| MCB integration | **Yes (DIN-rail on AC-Entry)** | No | No |
| Serviceability | **Good** | Good | Acceptable (+5 min) |

> [!tip] Recommendation
> **Option A is recommended.** The single-heatsink simplification, natural air baffle from the vertical AC-Entry board, controller placement in the cool intake plenum, MCB integration, and standard 3U rack format provide a cleaner overall architecture than the dual-heatsink shelf-bracket approach of Option C. The volume and power density trade-offs are acceptable for DC fast charging cabinet installations where 19" rack mounting is standard.

---

## 6. Option A — Detailed Justification

### 6.1 Single Heatsink

The dual PFC heatsink (150 x 280 mm, 363 W) and DC-DC heatsink (280 x 280 mm, 375 W) are replaced by a single combined heatsink (~400 x 280 mm, ~738 W total dissipation).

**Thermal calculation:**

```
Heatsink area:    400 x 280 = 112,000 mm^2
Rth_sa (forced):  ~0.035 C/W (extruded Al, 40 mm fins, forced air)
T_heatsink:       55 + (738 x 0.035) = 55 + 25.8 = 80.8 C
Margin to 200 C:  119 C   (Tj_max for SiC MOSFETs)
```

At Ths ~ 81 C and 55 C ambient, the heatsink temperature is well within limits. The reduced DC-DC losses (375 W vs former 691 W) provide substantial thermal margin. The combined Rth_sa of 0.035 C/W is achievable with a standard 400 mm extruded aluminum profile at forced-air flow rates of 25-35 CFM.

**Advantages over dual heatsinks:**
- One heatsink vs two: fewer BOM lines, simpler mounting, single TIM interface per board
- No air baffle needed between PFC and DC-DC zones — the vertical AC-Entry board serves this function
- Uniform thermal spreading across the full heatsink surface area

### 6.2 Vertical AC-Entry as Air Baffle

The AC-Entry board (~280 x 130 mm) mounts vertically on the rear panel, oriented perpendicular to the heatsink-mounted power boards. This serves a dual purpose:

1. **Air baffle** — physically separates the cool intake plenum (rear) from the hot power zone (front), forcing rear-to-front airflow through the heatsink fin channels
2. **EMI filter plane** — Zone A (EMI filter components) sits between the AC input and the power section, providing a natural EMI boundary

The vertical mounting eliminates the need for a dedicated air baffle part (previously required in Option C between PFC and DC-DC zones). The AC-Entry board itself is the baffle.

### 6.3 Distributed Controller Architecture (PIM-on-Board)

The standalone Controller board is eliminated. Control is distributed across two PIMs:

- **PFC PIM** (MA330049, dsPIC33CH512MP506) — plugs into the PFC board via Samtec MECF card-edge socket. Handles PFC current control (slave core), system FSM, bus voltage loop, relay/contactor/fan control, and inter-module CAN-FD (master core).
- **DC-DC PIM** (dsPIC33CK256MP506) — plugs into the DC-DC board via the same card-edge interface. Handles DC-DC phase-shift control and CC/CV loop.
- **CAN_INT** — internal twisted pair (~200-250 mm) connects the two PIMs for intra-module communication.

This eliminates the former Controller board, its S1/S2/S5 signal harnesses, and the associated warm-zone placement concern from Option C.

### 6.4 MCB Integration

A D-curve 63 A 3-pole DIN-rail miniature circuit breaker mounts on the AC-Entry board (Zone P area):

- **Inrush ride-through** — D-curve trip characteristic tolerates 10-20x rated current for short durations; the 75 A worst-case inrush (1.2x rated at 63 A) is well within the D-curve hold region
- **Overcurrent protection** — provides thermal-magnetic protection upstream of the Vienna PFC, replacing the need for external breaker coordination
- **DIN-rail mounting** — standard 35 mm DIN rail segment on the AC-Entry board, ~70 mm width for 3-pole MCB

### 6.5 PFC Board (New)

The old AC-Entry zones B (Vienna PFC), C (DC bus), and D (DC output/contactor) split off onto a dedicated PFC board (~250 x 180 mm):

- **Heatsink-mounted** — the PFC board sits directly on the single heatsink (PFC zone), with SiC module thermal pads interfacing through TIM
- **P1b bus bar** — a short (~80-120 mm) copper bus bar connects the AC-Entry board output to the PFC board input, carrying 3-phase filtered AC at up to 60 A per phase
- **P1b inductance** — estimated ~5-8 nH for an 80-120 mm bus bar, acceptable for the Vienna rectifier switching frequency (~66 kHz)
- **Routing simplification** — the PFC board no longer needs to accommodate zones P and A, freeing significant area for power component spacing and copper pours

### 6.6 5-Module Stack

Five modules in a 3U rack format stack to 15U (3U x 5 = 15U, or 667.5 mm). This is 3U more than the Option C stack (~12U) but remains within a standard 20U-24U DC fast charging cabinet. For installations using a 42U server rack, five modules occupy 36% of available height — leaving ample room for the charge controller, power distribution, and cable management.

### 6.7 P1b Bus Bar Interconnect

The P1b interconnect (eliminated in the 4-board AC-Entry merger) returns as a short bus bar between the vertical AC-Entry board and the heatsink-mounted PFC board:

| Parameter | Value |
|-----------|-------|
| Length | ~80-120 mm |
| Width | ~30 mm (3-phase, 10 mm per phase) |
| Material | Copper, tin-plated, 2 mm thick |
| Inductance | ~5-8 nH |
| Current rating | 60 A per phase (continuous) |
| Mounting | Bolted M4 studs on both boards |

This is significantly shorter than the original P1b harness (which was ~200 mm in the 5-board era) and benefits from rigid bus bar construction rather than flexible cable.

---

## 7. Option A — BOM Changes

### 7.1 Heatsink

| Item | Description | Qty | Unit Cost (@100) | Ext Cost |
|------|-------------|-----|-------------------|----------|
| Single heatsink | Extruded Al, ~400 x 280 x 48 mm, 40 mm fins | 1 | $85-100 | $85-100 |

Replaces the dual heatsinks ($55-65 PFC + $65-75 DC-DC = $120-140 combined). **Net heatsink saving: ~$35-40/unit.**

### 7.2 Enclosure

| Item | Description | Qty | Unit Cost (@100) | Ext Cost |
|------|-------------|-----|-------------------|----------|
| 3U 19" enclosure | Sheet steel, 482 x 320 x 133.5 mm, with rack ears | 1 | $85-95 | $85-95 |

Replaces the custom 455 x 300 x 106 mm enclosure (~$75-85). **Net enclosure delta: +$10-15/unit.**

### 7.3 Removed Items (vs Option C)

| Item | Savings |
|------|---------|
| Shelf bracket (Al, slotted, 247 x 180 mm) | -$5-8 |
| Air baffle partition | -$3-5 |
| Second heatsink mounting hardware | -$2-3 |

### 7.4 Added Items

| Item | Description | Qty | Unit Cost (@100) | Ext Cost |
|------|-------------|-----|-------------------|----------|
| DIN rail segment | 35 mm, 100 mm length, steel | 1 | $1.50 | $1.50 |
| D-curve MCB | 63 A, 3-pole, DIN-mount | 1 | $12-18 | $12-18 |
| P1b bus bar | Cu, tin-plated, 80-120 mm | 1 | $3-5 | $3-5 |
| Board-to-board standoffs (Ctrl to AC-Entry) | M3 x 12, nylon | 4 | $0.12 | $0.48 |

### 7.5 Net BOM Delta Summary

| Category | Delta vs Option C |
|----------|-------------------|
| Heatsink | -$35-40 |
| Enclosure | +$10-15 |
| Shelf bracket/baffle removed | -$10-16 |
| MCB + DIN rail | +$13.50-19.50 |
| P1b bus bar | +$3-5 |
| Standoffs/hardware | ~$0 (shift, not addition) |
| **Net delta** | **-$18.50 to -$16.50/unit** |

> [!note] Cost benefit
> Option A is approximately $17-19 per unit cheaper than Option C, primarily due to the single heatsink replacing two. The MCB and bus bar additions are offset by the removed shelf bracket and air baffle.

---

## 8. Option A — Risk Register

| # | Risk | Severity | Mitigation |
|---|------|----------|------------|
| R1 | **Single heatsink thermal coupling** — PFC and DC-DC share a heatsink; one subsystem's fault could thermally stress the other | Medium | Independent thermal zones on heatsink (PFC left, DC-DC right); per-zone NTC monitoring; firmware thermal derating acts per-zone independently |
| R2 | **P1b bus bar inductance** — 5-8 nH adds loop inductance to the PFC input path | Low | 80-120 mm rigid bus bar is well within acceptable range for 66 kHz Vienna rectifier; snubber network on PFC board input if ringing observed |
| R3 | **Vertical AC-Entry board vibration** — rear-panel vertical mounting may see vibration from fan motors | Low | Board secured at top and bottom with edge-card guides; mass < 200 g; natural frequency > 150 Hz |
| R4 | **Controller thermal coupling to AC-Entry** — piggyback mounting conducts heat from AC-Entry through standoffs | Low | Nylon standoffs (low thermal conductivity); AC-Entry Zone P/A dissipation < 5 W; Controller in intake plenum airstream |
| R5 | **MCB mechanical stress** — DIN-rail MCB adds ~250 g cantilevered mass to vertical AC-Entry board | Medium | DIN rail bolted to rear panel frame (not just PCB); MCB center of gravity within 40 mm of board plane; vibration test per IEC 60068-2-6 |
| R6 | **15U stack height** — 3U more than Option C per 5-module stack | Low | Standard 20U-24U cabinets accommodate 15U stack with margin; for space-constrained sites, 4-module (12U, 120 kW) stacks available |

---

## 9. Option A — Assembly Sequence

| Step | Action | Notes |
|------|--------|-------|
| 1 | Install heatsink in enclosure baseplate | Single heatsink, 4x M4 bolts to baseplate |
| 2 | Apply TIM to PFC zone of heatsink | Left side (~150 x 280 mm area) |
| 3 | Mount PFC board on heatsink | 4x M3 standoffs + screws; SiC module thermal pads on TIM |
| 4 | Apply TIM to DC-DC zone of heatsink | Right side (~250 x 280 mm area) |
| 5 | Mount DC-DC board on heatsink | 4x M3 standoffs + screws; MOSFET thermal pads on TIM |
| 6 | Install P1b bus bar | Bolt AC-Entry output studs to PFC board input studs; torque to 1.5 Nm |
| 7 | Install DIN rail on rear panel | 2x M4 bolts to rear panel frame |
| 8 | Snap MCB onto DIN rail | D-curve 63 A, 3-pole |
| 9 | Mount AC-Entry board on rear panel | Vertical, edge-card guides top and bottom; connect AC input terminals to MCB output |
| 10 | Mount Controller board on AC-Entry back face | 4x M3 nylon standoffs; board-to-board connector or flex cable for S1 harness |
| 11 | Install WDR-120-24 DIN-rail PSU | Snap onto DIN rail near rear panel; connect 24V DC bus harness to PFC, DC-DC, and AC-Entry boards |
| 12 | Connect CAN_INT twisted pair (PFC <-> DC-DC) | ~200-250 mm routed along heatsink edge |
| 13 | Connect P2 bus bar (PFC DC output to DC-DC input) | ~22 mm direct connection between adjacent boards |
| 14 | Connect fan power and PWM cables | Route to front fan mounts |
| 15 | Connect CAN bus, AC input, and DC output terminals | CAN and AC input on rear panel; DC output on front panel |
| 16 | Install top cover | 6x M3 screws |

---

## 10. Cross-References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/10-Mechanical Integration]] — Parent mechanical integration document
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Design/PCB/00-Board Partitioning|00-Board Partitioning]] — Board dimensions, harness specifications
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] — Loss allocation validating heatsink sizing
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/__init|Component Cost Summary]] — Per-module cost breakdown
- [[Components/05-Thermal and Mechanical]] — Heatsink, fan, and enclosure component selection

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-24 | Manas Pradhan | Initial draft — dimensional conflict analysis, 3 layout options, Option C recommendation with shelf-bracket design |
| 0.2 | 2026-02-24 | Manas Pradhan | Recommendation changed to Option A (3U rack, single heatsink, 5-board architecture); Option C marked as superseded; added detailed Option A justification, BOM, risk register, and assembly sequence |
| 0.3 | 2026-02-24 | Manas Pradhan | Reversed panel layout to industry-standard AC-rear/DC-front convention; AC-Entry and DIN-rail PSU moved to rear panel; DC output and exhaust fans moved to front panel; airflow direction changed to rear-to-front; updated diagrams, assembly sequence, and risk register |
| 0.4 | 2026-03-12 | Manas Pradhan | Polymorphic: DC-DC loss ~375 W, module ~10 kg. |
| **1.0** | **2026-04-22** | **Manas Pradhan** | **Rev 1.0 DAB migration.** Module envelope grows to ~480×340×120 mm, ~12–14 kg. Heatsink uprated 400×280 → **500×320 mm**. DCDC-02 hosts 3 DAB legs (~460×300 mm PCB, 3 thermal pockets). DC-DC loss ~600 W (up from 375 W). PIM sockets retired (on-PCB MCU placement). DC-DC supervisor added to Controller board. |
