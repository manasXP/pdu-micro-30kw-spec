---
tags: [PDU, mechanical, enclosure, thermal, heatsink]
created: 2026-02-22
updated: 2026-02-24
status: draft
aliases: [Mechanical Integration, Enclosure Design]
---

# 10 — Mechanical Integration

## 1. Overview

This document defines the mechanical integration of the 30 kW PDU module, covering how four PCBs (AC-Entry, PFC, DC-DC, Controller) and a DIN-rail industrial PSU (Meanwell WDR-120-24), a single heatsink (~400x280 mm), fan system, bus bars, signal harnesses, and external connectors are packaged into a 3U 19" full-width rack enclosure. The design accommodates the Microchip SiC module-based PFC (MSCSM120VR1M16CTPAG) and DAB DC-DC topology using discrete MSC080SMA120B MOSFETs. The AC-Entry board (AC-ENTRY-02, ~280x130 mm) mounts vertically behind the rear panel and acts as a natural air baffle separating the cool intake plenum from the hot power zone. The Controller board piggybacks on the AC-Entry back face in the cool plenum.

### 1.1 Scope

The mechanical design addresses:

- **Enclosure** — 3U 19" rack-mount sheet metal housing with EMC shielding, rear-to-front airflow, and serviceability features
- **Heatsink** — single forced-air cooled extrusion (~400x280 mm) shared between PFC and DC-DC boards
- **Fan system** — front-mounted exhaust fans with PWM speed control, rear-to-front airflow
- **Bus bars** — P1b (AC-Entry to PFC), P2 (PFC to DC-DC), and output bus bars
- **Board mounting** — vertical AC-Entry behind rear panel, controller piggyback, heatsink-mounted power boards
- **Connectors** — all external and internal electrical interfaces
- **DIN-rail PSU** — Meanwell WDR-120-24 (24 VDC / 120 W) mounted on DIN rail segment inside enclosure, replacing the former Aux PSU board
- **Airflow path** — rear-to-front forced convection through single heatsink fins

### 1.2 Form Factor

| Parameter | Value |
|-----------|-------|
| Dimensions (W x D x H) | 482 x 320 x 133.5 mm (external) |
| Internal dimensions | ~479 x 317 x 130 mm |
| Rack format | 3U x 19" full-width |
| Volume | 20.6 L |
| Power density | 1.46 kW/L |
| Weight target | ~18 kg |
| Module stacking | 5 modules per 150 kW rack (15U) |
| Insertion method | Slide-rail, blind-mate DC output |

### 1.3 Design Philosophy

1. **Single heatsink simplicity** — one combined heatsink (~400x280 mm) replaces the former dual PFC + DAB heatsinks, reducing BOM count, assembly steps, and thermal interface complexity. Uniform thermal spreading across the full surface area.
2. **Industry-standard panel layout** — AC input, CAN, and Ethernet at the rear panel; DC output and exhaust at the front panel. This AC-rear/DC-front convention matches commercial DC fast charger power modules (Phoenix Contact CHARX, ABB Terra HP, Kempower, Tritium), enabling system integrators to access DC bus bars from the front for cable routing to charging connectors while keeping AC mains wiring and CAN/Ethernet daisy-chains at the cabinet rear (installation side).
3. **Vertical AC-Entry as air baffle** — the AC-Entry board (AC-ENTRY-02, ~280x130 mm) mounts vertically behind the rear panel, naturally partitioning the cool intake plenum from the hot power zone. This eliminates the need for a dedicated air baffle part.
4. **Controller in the cool zone** — the Controller board piggybacks on the AC-Entry back face via nylon standoffs, operating at near-ambient temperature in the intake plenum rather than in the 70-85 C warm zone above power boards.
5. **MCB integration** — a D-curve 63 A 3-pole DIN-rail miniature circuit breaker on the AC-Entry board provides overcurrent protection, eliminating the need for an external breaker.
6. **Serviceability** — each board is independently replaceable. Signal harnesses use latching connectors for tool-free disconnect. Top cover removal provides full access.
7. **Thermal performance** — direct MOSFET-to-heatsink mounting with low-resistance TIM; heatsink sized for full 30 kW at 55 C ambient without derating. The module-based PFC (MSCSM120VR1M16CTPAG) simplifies mounting with its integrated baseplate.
8. **EMC shielding** — continuous conductive contact at all panel joints; filtered cable entries; vertical AC-Entry board acts as EMC partition between intake plenum and power zone.
9. **Manufacturability** — standard 3U 19" enclosure from commodity vendors; heatsink is a single extrusion cut to length.
10. **COTS auxiliary power** — a Meanwell WDR-120-24 DIN-rail PSU replaces the former custom Aux PSU board, eliminating custom flyback transformer design, hipot testing of custom isolation barriers, and PCB layout complexity. Per-board isolated DC-DC modules derive gate drive rails locally.

---

## 2. Enclosure Design

### 2.1 Material and Finish

| Property | Specification |
|----------|---------------|
| Material | Aluminum 6061-T6, 1.2 mm walls / 1.6 mm baseplate |
| Surface treatment | Chromate conversion coating (MIL-DTL-5541, Type I, Class 3) |
| Exterior finish | Powder coat, RAL 7016 (anthracite grey), 60-80 um |
| EMC conductivity | Chromate under powder coat on mating surfaces; bare aluminum or conductive gasket at panel joints |

> [!tip] Why 6061-T6?
> Provides good strength-to-weight ratio (yield 276 MPa), machinability, and corrosion resistance. 1.2 mm sheet keeps weight under budget while providing adequate stiffness for rack-mount loads. Standard 3U 19" enclosures are widely available from multiple vendors (Schroff, nVent, Hammond).

### 2.2 IP Rating

- **IP20 (baseline):** Rear panel has ventilation slots around AC-Entry board for intake airflow. Front panel has fan cutouts with finger guards. Top panel has ventilation slots. Suitable for indoor cabinet installations where the outer enclosure provides weather protection.
- **IP54 (option):** All ventilation sealed; cooling via air-to-air heat exchanger or sealed recirculating loop. Adds ~2.5 kg and ~15% thermal derating.

### 2.3 Panel Layout

**Front panel (482 x 133.5 mm):**
- DC output studs (M8, + / - / PE), center
- 2-3 x 80 mm or 92 mm exhaust fan cutouts with finger guards, spanning full width
- Status LEDs (Power, Fault, CAN Activity), right of center
- Extraction handle with latch mechanism, right side
- PE bonding stud (M6), bottom corner

**Left sidewall panel (320 x 133.5 mm):**
- No fan cutouts (cross-flow design removed)
- Solid panel for EMC shielding
- Rack slide rail mounting points

**Right sidewall panel (320 x 133.5 mm):**
- No fan cutouts (cross-flow design removed)
- Solid panel for EMC shielding
- Rack slide rail mounting points

**Rear panel (482 x 133.5 mm):**
- AC input connector (3-phase + N + PE), left side
- CAN bus port (DB-9 or M12), center-left
- Ethernet port (RJ45, shielded), center
- Ventilation slots (intake) around AC-Entry board area, ~40% open area
- AC-Entry board mounts vertically behind rear panel, with DIN-rail MCB visible through an access window or behind a hinged cover

**Top panel (482 x 320 mm):**
- Ventilation slots (IP20): 3 mm wide x 30 mm long, staggered pattern, >=40% open area over heatsink region
- Removable cover secured by 6x M3 captive screws (for board access and service)

**Bottom panel (482 x 320 mm):**
- Rack slide rail mounting points, 4x M4 tapped holes per side
- Solid baseplate (no intake slots — airflow enters through rear panel)

### 2.4 Rack Slide Rails

- Type: Telescoping ball-bearing slides, 320 mm travel
- Load rating: >=30 kg per pair (provides margin for ~18 kg module)
- Hot-swap: module slides out for service; blind-mate DC connector at front engages automatically on insertion
- Latch: front panel latch locks module in operating position; lever releases for extraction
- Guide pins: 2x tapered guide pins on front panel align module to backplane before electrical contact
- Rack ears: standard 19" rack ears (482 mm width), included with enclosure

---

## 3. Internal Layout and Board Arrangement

### 3.1 Top-Down Layout Diagram

```
    <────────────────── 479 mm (internal) ──────────────────>

    FRONT PANEL [DC+] [DC−] [PE] [LEDs] [HANDLE] [FAN] [FAN] [FAN]
    ┌────────────────────────────────────────────────────────┐ ^
    │                                                        │ |
    │  │  ┌──DC-DC Board──────┐       ┌──PFC Board──────┐  │ │ |
    │  │  │  250 × 180        │  P2   │  ~250 × 180     │  │ │ |
    │  │  │  DAB converter    │ bus   │  Vienna PFC     │  │ │ |
    │  │  │                   │ bar   │  Zones B/C/D    │  │ │ |
    │  │  │  [Pri] [Xfmr]    │ ~50mm │  (MSCSM120VR..  │  │ │ | 317
    │  │  │  [Sec] [Out]     │       │   + EV200)      │  │ │ | mm
    │  │  └───────────────────┘       └─────────────────┘  │ │ |
    │  │                                                    │ │ |
    │  │  ═══ Single Heatsink (~400 × 280 mm) ═══════════  │ │ |
    │  │                                                    │ │ |
    │  ╠════════════════════════════════════════════════════╣ │ |
    │  │   COOL INTAKE PLENUM                               │ |
    │  │   (ambient air from rear panel vents)               │ |
    │  ╠════════════════════════════════╣                    │ |
    │  ║ AC-Entry (vertical, ~280×130)  ║                    │ |
    │  ║ AC-ENTRY-02                    ║                    │ |
    │  ║ Zone P │ Zone A │ MCB (DIN)    ║                    │ |
    │  ║ Controller on back face (120×100) ║                 │ |
    │  │   P1b bus bar          DIN-Rail PSU                │ │ |
    │  │   (~80-120mm)          WDR-120-24 on DIN rail      │ │ |
    │  │   AC-Entry → PFC       (near rear panel/MCB)       │ │ v
    └──│────────────────────────────────────────────────────│─┘
    REAR PANEL [AC IN] [CAN] [ETH]   intake vents
                                      (rear-to-front airflow)

    Airflow: REAR (intake) ───────────────────> FRONT (exhaust)
```

> [!note] Board Arrangement Summary
> The vertical AC-Entry board (AC-ENTRY-02, ~280x130 mm) sits behind the rear panel, acting as a natural air baffle between the cool intake plenum and the hot power zone. The Controller board (120x100 mm) piggybacks on the AC-Entry back face via nylon standoffs, staying in the cool intake plenum at near-ambient temperature. Beyond the plenum, the single heatsink (~400x280 mm) occupies most of the enclosure floor area. The PFC board (~250x180 mm) mounts nearest to the AC-Entry (rear half of heatsink) and the DC-DC board (250x180 mm) mounts adjacent to it (front half of heatsink). The Meanwell WDR-120-24 DIN-rail PSU mounts on a DIN rail segment near the rear panel area, adjacent to the MCB. The P1b bus bar (~80-120 mm) bridges the vertical AC-Entry board to the heatsink-mounted PFC board.

### 3.2 Side Profile (Cross-Section)

```
    <────────────── 317 mm (depth) ──────────────>

    FRONT                                          REAR
    ┌──────────────────────────────────────────────┐  ^ 130 mm
    │                                  ║AC-Entry║  │  | internal
    │          ← cool intake plenum → ║vert.  ║   │  |
    │                                  ║~130mm ║   │  |
    │              P1b                 ║+Ctrl  ║   │  |
    │            bus bar               ║on back║   │  |
    │──────────────────────────────────╠═══════╣   │  |
    │ ┌─ Power comps (15 mm) ──────────┐           │  |
    │ │══ PFC/DC-DC PCBs (1.8 mm) ═════│           │  |
    │ │── TIM (0.25 mm) ───────────────│           │  |
    │ │## HS BASE (8 mm) ##############│           │  |
    │ │|| HS FINS (40 mm) |||||||||||||│           │  |
    │ └────────────────────────────────┘           │  |
    │  ── BASEPLATE (1.6 mm) ──────────────────── │  v
    └──────────────────────────────────────────────┘
              ← airflow rear-to-front →
              EXHAUST                      INTAKE
              (front fans)                 (rear vents)
```

> [!note] DC-DC board dual-sided population
> The DAB topology requires active switches on both primary and secondary sides. The DC-DC board has components on both sides: primary H-bridge MOSFETs on the bottom (heatsink-facing) side and secondary H-bridge MOSFETs plus output filter components on the top side. The side profile must accommodate component height clearance on the top side (~15 mm) between the PCB top surface and the enclosure top cover. With 130 mm internal height, there is ~43 mm top clearance — ample for wiring, thermal expansion, and manufacturing tolerance.

### 3.3 Board Placement Rules

| Rule | Specification |
|------|---------------|
| AC-Entry board position | Vertical, behind rear panel, spanning ~280 mm height with edge-card guides top and bottom |
| Controller board position | Piggyback on AC-Entry back face, facing into intake plenum, via 4x M3 nylon standoffs |
| PFC board position | Heatsink-mounted, rear half of heatsink (nearest to AC-Entry), spanning ~250 mm |
| DC-DC board position | Heatsink-mounted, front half of heatsink (adjacent to PFC), spanning 250 mm |
| DIN-Rail PSU position | DIN rail segment inside enclosure, near rear panel adjacent to MCB, ~40 x 125 x 114 mm |
| Board-to-board clearance | >= 10 mm vertical, >= 5 mm horizontal (airflow channels) |
| Signal harness routing | Along enclosure side walls, physically separated >= 15 mm from bus bars |
| Creepage (AC to enclosure) | >= 8 mm (per IEC 62109-1 for 530 VAC working voltage) |
| Creepage (DC bus to enclosure) | >= 10 mm (920 VDC bus) |
| P1b bus bar clearance | >= 8 mm creepage from bus bar conductors to enclosure and signal harnesses |

### 3.4 Airflow Path

The airflow uses a **rear-to-front** architecture with the vertical AC-Entry board serving as a natural air baffle between the cool intake plenum and the hot power zone:

1. **Rear intake** — ambient air enters through rear panel ventilation slots surrounding the AC-Entry board area. The intake area provides ~40% open area for low-restriction airflow.

2. **Cool intake plenum** — air distributes across the full width of the enclosure in the plenum between the vertical AC-Entry board and the heatsink-mounted power boards. The Controller board (piggyback on AC-Entry back face) sits in this cool zone at near-ambient temperature.

3. **Heatsink passage** — air passes through the single heatsink fin channels (~400 mm length, 40 mm fin height, 6 mm pitch), absorbing the combined PFC + DAB heat load (1054 W total: 363 W PFC + 691 W DAB).

4. **Front exhaust** — warm air exits through front-panel exhaust fans (2-3x 80 mm or 92 mm axial fans) and is expelled from the enclosure.

**Key advantages of rear-to-front airflow:**
- Clean unidirectional airflow path — no recirculation or cross-flow complexity
- Vertical AC-Entry board acts as natural air baffle without a dedicated part
- Controller stays in the cool intake plenum (~ambient temperature)
- Industry-standard AC-rear/DC-front layout — compatible with cabinet-level airflow management and front-access DC bus bar servicing
- Single thermal zone simplifies fan control (one NTC, one PWM curve)

> [!warning] DAB secondary-side thermal consideration
> Unlike the LLC topology where the secondary uses passive diodes, the DAB secondary has active SiC MOSFETs generating switching and conduction losses. Total DC-DC losses remain similar (per [[04-Thermal Budget]]), but heat is distributed differently: more loss on the secondary side and less on the primary side compared to LLC. Top-side cooling of secondary MOSFETs requires adequate clearance and possibly a secondary heatsink bar or thermal pad to the enclosure top cover. The 43 mm top clearance in the 3U enclosure provides room for a top-side heatsink bar if needed.

---

## 4. Heatsink Design

### 4.1 Heatsink Geometry

A single heatsink extrusion is used, shared between the PFC and DC-DC boards:

| Parameter | Value |
|-----------|-------|
| Type | Extruded aluminum |
| Material | 6063-T5 (k = 201 W/m-K) |
| Length | ~400 mm |
| Width | 280 mm |
| Base thickness | 8 mm |
| Fin height | 40 mm |
| Fin thickness | 1.5 mm |
| Fin pitch | 6.0 mm (center-to-center) |
| Number of fins | ~65 |
| Combined heat load | 1054 W (363 W PFC + 691 W DAB) |
| Rth_sa (at 3 m/s) | 0.03-0.035 deg C/W |
| Mass | ~4 kg |

> [!note] Single heatsink advantages
> The single heatsink replaces the former dual PFC heatsink (150x280 mm) and DAB heatsink (280x280 mm) with one combined extrusion (~400x280 mm). This eliminates the air baffle between zones, reduces BOM count by 3 items (second heatsink, air baffle, gasket), simplifies assembly, and provides uniform thermal spreading across the full surface area. The PFC module (MSCSM120VR1M16CTPAG) has an integrated baseplate (~40x60 mm) that bolts directly to the heatsink, while the 12 primary-side DAB MOSFETs (TO-247-4) screw directly to the heatsink in the adjacent zone.

### 4.2 Thermal Calculation

**Combined heatsink temperature at worst case (55 C ambient, 1054 W total dissipation):**

```
T_heatsink = T_ambient + (P_total x Rth_sa)
T_heatsink = 55 + (1054 x 0.035) = 55 + 36.9 = 91.9 C
```

At Ths ~ 92 C and 55 C ambient, the heatsink temperature is within limits. The combined Rth_sa of 0.035 C/W is achievable with a standard 400 mm extruded aluminum profile at forced-air flow rates of 25-35 CFM through the front exhaust fans.

**At nominal ambient (45 C):**

```
T_heatsink = 45 + (1054 x 0.035) = 45 + 36.9 = 81.9 C
```

This provides comfortable margin for all components.

### 4.3 Thermal Interface Material (TIM)

| Property | Specification |
|----------|---------------|
| Material | Bergquist Gap Pad GP3000S30 (or equivalent) |
| Thermal conductivity | 3.0 W/m-K |
| Thickness | 0.25 mm (compressed) |
| Compressive force | 50-100 psi at rated thickness |
| Operating temperature | -40 C to +200 C |
| Dielectric breakdown | 10 kV/mm (2.5 kV at 0.25 mm) |

Alternative: Shin-Etsu MicroSi TC-30AG thermal grease (4.3 W/m-K) for lower Rth_cs but requires careful dispensing control during assembly. Preferred for the PFC module baseplate interface.

### 4.4 Thermal Resistance Budget

**DC-DC stage — per DAB MOSFET (MSC080SMA120B in TO-247-4):**

| Thermal Path | Symbol | Value (C/W) | Notes |
|--------------|--------|-------------|-------|
| Junction to case | Rth_jc | 0.53 | MSC080SMA120B datasheet maximum |
| Case to heatsink | Rth_cs | 0.12 | GP3000S, 0.25 mm, 1.3 cm2 contact |
| Heatsink to ambient | Rth_sa | 0.35 | Forced air, per device footprint |
| **Junction to ambient** | **Rth_ja** | **1.00** | **Total** |

**PFC stage — PFC module (MSCSM120VR1M16CTPAG):**

| Thermal Path | Symbol | Value (C/W) | Notes |
|--------------|--------|-------------|-------|
| Junction to case | Rth_jc | 0.35 | Module datasheet (per switch position) |
| Case to heatsink | Rth_cs | 0.08 | Module baseplate, direct bolt, thermal grease |
| Heatsink to ambient | Rth_sa | 0.25 | Forced air, larger module footprint |
| **Junction to ambient** | **Rth_ja** | **0.68** | **Total** |

> [!note] PFC module thermal advantage
> The MSCSM120VR1M16CTPAG power module has an integrated copper baseplate with factory-applied DBC substrate, providing lower Rth_jc than discrete TO-247 packages. The module bolts directly to the heatsink via 4 mounting holes with thermal grease, eliminating the need for individual MOSFET TIM pads on the PFC stage.

**Temperature check at worst case (55 C ambient, single DAB MOSFET dissipating 40 W):**

```
T_junction = T_ambient + (P_diss x Rth_ja)
T_junction = 55 + (40 x 1.00) = 95.0 C
```

This provides 80 C margin to the 175 C SiC junction limit, or 55 C margin to the 150 C design target.

### 4.5 Heatsink Mounting

- DAB MOSFET packages (TO-247-4) are screwed directly through the PCB mounting hole into tapped M3 holes in the heatsink base
- PFC module (MSCSM120VR1M16CTPAG) bolts to heatsink via 4x M4 mounting holes in the module baseplate, with screws passing through the PCB
- Screw (MOSFETs): M3 x 8 mm pan-head, zinc-plated steel
- Screw (PFC module): M4 x 10 mm pan-head, zinc-plated steel
- Washer: Belleville spring washer (maintains clamp force under thermal cycling)
- Torque (MOSFETs): 0.4-0.5 N-m
- Torque (PFC module): 0.8-1.0 N-m
- Additional PCB support: 4x M3 standoffs at board corners, 8 mm height, brass (nickel-plated), tapped into heatsink
- Heatsink to enclosure baseplate: 4-6x M4 x 10 flat-head screws from below, 1.2 N-m

> [!warning] Torque control is critical
> Under-torquing increases Rth_cs and risks thermal runaway. Over-torquing can crack the ceramic substrate in insulated packages or deform the PCB. Use a calibrated torque screwdriver during assembly.

---

## 5. Fan System

### 5.1 Fan Configuration

The design uses 2-3 front exhaust fans for rear-to-front airflow through the single heatsink:

| Group | Qty | Size | Location | Role |
|-------|-----|------|----------|------|
| Front exhaust fans | 2-3 | 80 x 80 x 25 mm or 92 x 92 x 25 mm, 12 V PWM | Front panel cutouts | Pull air rear-to-front through heatsink fins |
| **Total** | **2-3** | | | |

| Parameter | Front Exhaust Fans |
|-----------|-------------------|
| Voltage | 12 VDC |
| Speed control | PWM, 25 kHz, duty range 20-100% |
| Tachometer output | Open-drain pulse, 2 pulses/revolution |
| Bearing type | Dual ball bearing (>=70,000 hours at 60 C) |
| Current per fan | ~0.5-0.7 A |
| Total fan power | ~20 W |

> [!note] Simplified fan architecture
> The former 6-fan dual-zone cross-flow design (4x sidewall + 2x fin-channel) is replaced by 2-3 front exhaust fans. This eliminates sidewall fan cutouts, fin-channel fan brackets, per-zone PWM control, and 6 sets of fan wiring. A single thermal zone with one NTC sensor on the heatsink drives a single fan curve. The rear-to-front airflow path is naturally formed by the rear panel intake vents, the vertical AC-Entry air baffle, the heatsink fin channels, and the front exhaust fans.

### 5.2 Fan Candidates

**80 mm front exhaust fans:**

| Model | Size | Max CFM | Max Pressure | Noise (max) | Current | MTBF |
|-------|------|---------|-------------|-------------|---------|------|
| Sanyo Denki 9GA0812P4G01 | 80x25 mm | 67.9 CFM | 11.2 mm H2O | 52 dBA | 0.58 A | 70k hr |
| Delta FFB0812EH | 80x25 mm | 57.2 CFM | 9.1 mm H2O | 50 dBA | 0.51 A | 70k hr |
| NMB 3115RL-04W-B86 | 80x25 mm | 55.0 CFM | 7.8 mm H2O | 43 dBA | 0.65 A | 100k hr |

**92 mm front exhaust fans (if space permits):**

| Model | Size | Max CFM | Max Pressure | Noise (max) | Current | MTBF |
|-------|------|---------|-------------|-------------|---------|------|
| Sanyo Denki 9GA0912P4G01 | 92x25 mm | 86.0 CFM | 10.5 mm H2O | 50 dBA | 0.70 A | 70k hr |
| Delta AFB0912HH | 92x25 mm | 80.0 CFM | 8.8 mm H2O | 48 dBA | 0.55 A | 70k hr |

> [!tip] Fan selection
> **Baseline:** 3x 80 mm front exhaust fans (Sanyo Denki 9GA0812P4G01). Three fans provide N+1 redundancy — the system can derate gracefully on loss of one fan. **Alternative:** 2x 92 mm fans provide equivalent airflow with lower noise but no redundancy without derating. Final selection depends on front panel space allocation and noise budget.

### 5.3 Noise Budget

| Condition | Fan Duty | Fans Active | Noise |
|-----------|----------|-------------|-------|
| Standby | Off | 0 | 0 dBA |
| Light load (< 15 kW, T_amb <= 35 C) | 30% | 2-3 | < 35 dBA |
| Half load (15 kW, T_amb <= 45 C) | 50% | 2-3 | < 42 dBA |
| Full load (30 kW, T_amb <= 45 C) | 70% | 2-3 | < 48 dBA |
| Full load, high ambient (30 kW, T_amb = 55 C) | 100% | 2-3 | ~55 dBA |
| Emergency derating | 100% | 2-3 | ~55 dBA |

Combined noise at 100% (3x 80 mm fans): 3 x 52 dBA = ~57 dBA (well within 65 dBA spec, ~8 dBA margin).

### 5.4 Fan Speed Control Algorithm

The controller board (dsPIC33CH512MP506) reads heatsink temperature via a single NTC thermistor (bonded to heatsink base near the DAB zone hotspot) and applies a piecewise-linear fan curve:

**Single-zone fan curve (all front exhaust fans):**
```
Heatsink Temp (C)      Fan PWM Duty (%)
-----------------      ----------------
      <= 40                  20  (minimum)
       50                    40
       60                    60
       70                    80
      >= 75                 100
      >= 90            FAULT -> OTP shutdown
```

Fan tachometer feedback is monitored continuously on all fans. Fan-fail detection:
- **Single fan loss (3-fan config):** increase remaining fans to 100%, derate to 80% power
- **Single fan loss (2-fan config):** increase remaining fan to 100%, derate to 50% power
- **All fans lost:** immediate OTP shutdown

### 5.5 Fan Mounting

**Front exhaust fans (2-3 x 80 mm or 92 mm):**
- Mounted in cutouts on the front enclosure panel
- 4x M4 screws per fan with silicone rubber grommets at each mounting point
- Grommets decouple fan vibration from the enclosure, reducing structure-borne noise by ~5 dBA
- Finger guards on the exhaust side (external)
- All fans face inward (pull configuration — exhaust air forward)

Wire routing: fan power cables routed along the enclosure floor from the Controller board (12V buck output, near rear panel) to the front panel (~300 mm). PWM and tachometer signal cables routed to Controller board via F7 harness.

> [!note] Fan cable length (AC-rear/DC-front layout)
> The reversed panel layout places the Controller board at the rear and exhaust fans at the front, increasing fan cable length from ~50-100 mm (former front-AC layout) to ~300 mm. These are 12V SELV power cables and low-frequency tach/PWM signals — not signal-critical. The additional length is acceptable and does not require shielding or impedance control.

### 5.6 Dust Filter and Intake Screens

**Rear panel intake (primary):**
- Location: rear panel ventilation slots surrounding AC-Entry board area
- Media: polyester mesh, 45 PPI (pores per inch), ~80% open area
- Frame: snap-in plastic frame behind rear panel vents, tool-free removal for cleaning
- Replacement interval: every 6 months (or as indicated by pressure differential)
- Pressure drop (clean): < 0.5 mm H2O
- Pressure drop (dirty, replacement threshold): 2.0 mm H2O

**Top panel ventilation slots:**
- Mesh screens (stainless steel, 20 mesh) behind top panel slots
- Secondary intake path for service access and passive ventilation when fans are off
- Pressure drop: < 0.3 mm H2O

---

## 6. Bus Bar Design

### 6.1 P1b AC Bus Bar (AC-Entry -> PFC)

The P1b bus bar carries the 3-phase filtered AC current (up to 60 A per phase) from the vertical AC-Entry board to the heatsink-mounted PFC board. This interconnect returns with the 5-board architecture (it was eliminated in the former 4-board AC-Entry merger).

| Parameter | Specification |
|-----------|---------------|
| Type | Rigid copper bus bar, 3-phase (L1/L2/L3) |
| Material | Electrolytic copper, C11000, tin-plated (3-5 um) |
| Conductor thickness | 2.0 mm per phase |
| Conductor width | 10 mm per phase (~30 mm total for 3 phases) |
| Insulation | Kapton HN polyimide film, 0.2 mm between phases (rated 7 kV/mm) |
| Length | ~80-120 mm (vertical AC-Entry edge to PFC board input) |
| DC resistance | < 0.10 mR per phase |
| Inductance | ~5-8 nH (rigid bus bar, short path) |
| Current rating | 60 A continuous per phase (< 20 C rise) |
| Voltage rating | 530 VAC (working), 2500 VAC (hipot test) |
| Mounting | M4 hex-flange bolts, 2 per end (6 total for 3 phases) |
| Torque | 1.0-1.2 N-m |

> [!note] P1b inductance improvement
> The P1b bus bar at ~80-120 mm is significantly shorter than the original P1b harness (~200 mm in the early 5-board design) and benefits from rigid bus bar construction rather than flexible cable. At ~5-8 nH, the parasitic inductance is well within acceptable limits for the 66 kHz Vienna rectifier switching frequency.

### 6.2 P2 DC Bus Bar (PFC -> DC-DC)

The P2 bus bar carries the full DC bus current (~35 A at 30 kW, 920 VDC) between the PFC board output capacitors (Zone C) and the DC-DC board primary input. Both boards are heatsink-mounted and adjacent, allowing a very short interconnect.

| Parameter | Specification |
|-----------|---------------|
| Type | Laminated bus bar pair (DC_BUS+ / DC_BUS-) |
| Material | Electrolytic copper, C11000, tin-plated (3-5 um) |
| Conductor thickness | 2.0 mm per layer |
| Conductor width | 25 mm |
| Insulation | Kapton HN polyimide film, 0.2 mm (rated 7 kV/mm) |
| Total stack height | 2.0 + 0.2 + 2.0 = 4.2 mm |
| Length | ~50 mm (center-to-center, board gap — both on heatsink) |
| DC resistance | < 0.10 mR |
| Inductance | <= 2 nH (laminated pair, very short path) |
| Current rating | 40 A continuous (< 20 C rise in still air) |
| Voltage rating | 1000 VDC (working), 2500 VDC (hipot test) |
| Mounting | M4 hex-flange bolts, 2 per end |
| Torque | 1.0-1.2 N-m |

```
CROSS-SECTION (P2 BUS BAR):

    +------------------------+
    |  DC_BUS+ (Cu, 2 mm)   |  <- bolts to PFC board DC bus pad
    +========================+
    |  Kapton (0.2 mm)       |  <- dielectric insulation
    +========================+
    |  DC_BUS- (Cu, 2 mm)   |  <- bolts to PFC board DC bus pad
    +------------------------+
    <-------- 25 mm -------->
```

> [!tip] Short P2 bus bar advantage
> With both PFC and DC-DC boards mounted on the same heatsink side by side, the P2 bus bar is only ~50 mm long (down from ~65 mm in the former layout). This reduces parasitic inductance to ~2 nH, well below the 5 nH target, minimizing voltage overshoot during MOSFET switching on the DC-DC primary side.

### 6.3 P3b Output Bus Bar (DC-DC Board -> Front Panel)

The P3b output bus bar carries the DC output current from the PFC board contactor (Zone D, EV200 contactor) to the front panel DC output studs.

| Parameter | Specification |
|-----------|---------------|
| Rating | 100 A continuous |
| Material | Copper, C11000, tin-plated |
| Thickness | 3.0 mm |
| Width | 30 mm |
| Length | ~250-300 mm (PFC board Zone D to front panel studs) |
| DC resistance | < 0.30 mR |
| Current density | < 3.3 A/mm2 (< 25 C rise) |
| Insulation | Kapton sleeve or heat-shrink, rated 1000 VDC |
| Mounting (board side) | M5 bolts to PCB bus bar pads, 1.5 N-m |
| Mounting (panel side) | M8 studs through front panel, insulating bushings |

Two bars are required: DC_OUT+ and DC_OUT-. A third PE bar or braid bonds the DC output ground reference to the enclosure PE stud.

> [!note] P3b Length Trade-Off (AC-Rear/DC-Front Layout)
> The reversed panel layout increases P3b from ~150 mm to ~250-300 mm, as DC output now routes from the PFC board (rear half of heatsink) to the front panel. This adds ~0.15 mR resistance (~1.5 W at 100 A full load) and ~$3-5 bus bar cost. The additional loss is <0.005% of rated power — fully acceptable for the system integration benefits of front-accessible DC output.

### 6.4 AC Input Interconnect

| Parameter | Specification |
|-----------|---------------|
| Type | Direct PCB-to-connector via vertical AC-Entry board mounting |
| Notes | AC-Entry board Zone P (power entry) sits directly behind the rear panel AC input connector. Wire length is minimized to ~30-50 mm between the panel connector and the board edge. Connections route through the DIN-rail MCB on the AC-Entry board before reaching Zone A (EMI filter). |

> [!note] Simplified AC input path
> The vertical mounting of the AC-Entry board behind the rear panel greatly shortens the AC input wiring. The former ~200 mm cable run from the panel connector to the horizontal AC-Entry board is replaced by a ~30-50 mm direct connection, reducing wiring losses and simplifying assembly.

---

## 7. Connector Specifications

### 7.1 External Connectors

| ID | Connector | Type | Rating | Location | Mating Cycles |
|----|-----------|------|--------|----------|---------------|
| J1 | AC Input (L1/L2/L3/N/PE) | Phoenix COMBICON GMSTBA 2.5/5-ST or M6 studs | 530 VAC, 60 A | Rear panel | 100+ (studs) |
| J2 | DC Output (+) | M8 stud, flanged, insulated bushing | 1000 VDC, 100 A | Front panel | 500 (blind-mate option) |
| J3 | DC Output (-) | M8 stud, flanged, insulated bushing | 1000 VDC, 100 A | Front panel | 500 |
| J4 | PE Output | M6 stud, direct bonded to enclosure | — | Front panel | — |
| J5 | CAN Bus | DB-9 male (CANopen pinout) or M12-A 5-pin | 1 Mbps, 5 VDC | Rear panel | 500 |
| J6 | Ethernet (OCPP) | RJ45, shielded, Cat5e | 100 Mbps | Rear panel | 750 |

> [!tip] CAN/Ethernet at Rear — Stacking Benefit
> Placing CAN (J5) and Ethernet (J6) on the rear panel simplifies 5-module rack daisy-chain wiring. Infrastructure cabling (AC mains, CAN bus, Ethernet) stays at the cabinet rear (installation side), physically separated from the front DC output zone where charging cables are routed. This matches standard 19" rack cabling practice and reduces installation time.

### 7.2 Internal Connectors (Board-to-Board)

| ID | Connector | Mating Pair | Rating | From -> To |
|----|-----------|-------------|--------|-----------|
| P1b | Bus bar (bolted) | M4 bolted pads | 530 VAC, 60 A/phase | AC-Entry -> PFC |
| P2 | Bus bar (bolted) | M4 bolted pads | 920 VDC, 40 A | PFC -> DC-DC |
| P6 | Molex Micro-Fit 3.0, 2-pin (43025-0200) | 43020-0201 | 24 VDC, 3 A | WDR-120-24 -> PFC, DC-DC, Controller, AC-Entry (x4 drops) |
| S1 | Molex Pico-Lock 12-pin (504050-1200) or board-to-board connector | 504051-1201 | 3.3 V signal, 50 mA | Controller -> AC-Entry (PFC PWM, ADC, fault) — short flex cable or direct B2B |
| S2 | Molex Pico-Lock 16-pin (504050-1600) | 504051-1601 | 3.3 V signal, 50 mA | Controller -> DC-DC (DAB PWM, ADC, fault) |
| S4 | Molex Pico-Lock 6-pin (504050-0600) | 504051-0601 | 3.3 V signal, 50 mA | Controller -> AC-Entry (relay drives only; pin 4 = NC spare) |
| S5 | Molex Pico-Lock 8-pin (504050-0800) | 504051-0801 | 3.3 V signal, 50 mA | Controller -> AC-Entry (MCB status, AC sense) |
| F1 | JST PH 2-pin (B2B-PH-K-S) | PHR-2 | 12 VDC, 0.7 A | Controller (12V buck) -> Front fan 1 power |
| F2 | JST PH 2-pin (B2B-PH-K-S) | PHR-2 | 12 VDC, 0.7 A | Controller (12V buck) -> Front fan 2 power |
| F3 | JST PH 2-pin (B2B-PH-K-S) | PHR-2 | 12 VDC, 0.7 A | Controller (12V buck) -> Front fan 3 power (optional, 3-fan config) |
| F7 | JST PH 6-pin (B6B-PH-K-S) or 8-pin | PHR-6/8 | 5 V signal | Controller -> fan tach (2-3 inputs) + PWM (1 output) |
| T1 | JST PH 2-pin | PHR-2 | NTC signal | Heatsink NTC -> Controller ADC |

> [!note] Connector changes from 4-board design
> Key changes in the 5-board connector set:
> - **P1b added** — 3-phase AC bus bar between vertical AC-Entry and heatsink-mounted PFC board
> - **P4/P5 eliminated** — replaced by P6 (24V DC bus from DIN-rail PSU)
> - **S4 reduced** — relay drives only (pin 4 = NC spare; contactor control moved to PFC board); reduced from Micro-Fit to 6-pin Pico-Lock
> - **S5 added** — new harness for MCB status and AC sensing between Controller and AC-Entry
> - **S1 simplified** — Controller piggybacks on AC-Entry, so S1 can be a short flex cable or direct board-to-board connector
> - **F1-F3 reduced** — 2-3 front fans replace 4 sidewall + 2 fin-channel fans (F4-F6 eliminated); fan power now sourced from Controller board 12V buck output
> - **F7 reduced** — 6-pin or 8-pin (2-3 tach + 1 PWM) replaces 10-pin (6 tach + 2 zone PWM)
> - **T1 only** — single NTC (single thermal zone) replaces T1+T2 (dual-zone)

### 7.3 Connector Placement Rules

- High-voltage connectors (P1b, P2, J1, J2, J3): minimum 10 mm creepage to enclosure and to any signal connector
- Signal harnesses (S1, S2, S4, S5, F7, T1): routed in a dedicated channel along the enclosure side wall, separated >= 15 mm from any power conductor
- 24V DC harness (P6): routed from DIN-rail PSU near rear panel along enclosure sidewall to heatsink-mounted boards and AC-Entry board (4 drops total), 20 AWG, SELV voltage
- S2 harness (Controller -> DC-DC): maximum length 250 mm (longer than former ~150-200 mm due to Controller at rear, DC-DC at front half of heatsink)
- All connectors must be keyed or polarized to prevent mis-mating
- Locking/latching connectors required for all harnesses subject to vibration (Micro-Fit 3.0 and Pico-Lock both have latches)

---

## 8. Board Mounting and Standoffs

### 8.1 Mounting Summary

| Board | Mount Surface | Mount Method | Standoff Type | Fastener | Count |
|-------|--------------|-------------|---------------|----------|-------|
| AC-Entry | Vertical, rear panel | L-brackets top and bottom, edge-card guides | Aluminum L-bracket, 2 mm | M3 x 6 pan-head to rear panel frame | 4 brackets (2 top, 2 bottom) |
| Controller | AC-Entry back face | Nylon standoffs, piggyback | Nylon, M3 x 12, female-female | M3 nylon screw | 4 corner |
| PFC | Heatsink (rear half, PFC zone) | Module screws + corner standoffs | Brass, M3/M4, nickel-plated | M4 x 10 module + M3 x 6 corner | 4 module + 4 corner |
| DC-DC | Heatsink (front half, DAB zone) | MOSFET screws + corner standoffs | Brass, M3, nickel-plated | M3 x 8 pan-head + Belleville | 12 primary MOSFET + 4 corner |
| DIN-Rail PSU | DIN rail segment, near rear panel | DIN rail clip (snap-on) | Standard 35 mm DIN rail | — | 1 clip |

> [!note] AC-Entry vertical mounting
> The AC-Entry board (~280x130 mm) mounts vertically behind the rear panel using aluminum L-brackets at the top and bottom edges. The brackets bolt to the rear panel frame structure, providing rigid support. Edge-card guides along the left and right sides prevent lateral movement. The board mass is < 200 g (excluding MCB), so the mounting loads are modest. The DIN-rail MCB (~250 g) mounts on a DIN rail segment that is bolted directly to the rear panel frame (not the PCB), transferring the MCB's mass to the enclosure structure rather than the board.

> [!note] Controller piggyback mounting
> The Controller board (120x100 mm) mounts on the back face of the vertical AC-Entry board via 4x M3 nylon standoffs (12 mm length). The nylon standoffs provide electrical isolation between the digital ground plane and the AC-Entry board, while the low thermal conductivity of nylon prevents heat conduction from the AC-Entry board (Zone P/A dissipation < 5 W). The Controller faces into the cool intake plenum, receiving ambient-temperature airflow.

> [!note] DC-DC board high MOSFET count
> The DAB topology uses 24 discrete MOSFETs (12 primary + 12 secondary). Only the 12 primary-side MOSFETs (bottom side) mount directly to the heatsink via M3 screws. The 12 secondary-side MOSFETs are on the top side of the PCB and are cooled via thermal vias and an optional top-side heatsink bar. For designs where individual MOSFET screw mounting of 12 devices is impractical, consider daughter card sub-assemblies for each H-bridge leg.

> [!note] Controller board isolation
> The Controller board uses nylon standoffs to prevent ground loops between the digital ground plane and the chassis/power ground. A single-point chassis connection is made via a dedicated grounding pad on the Controller PCB, bonded to the enclosure with a short braid.

### 8.2 Standoff Details

**Brass standoffs (power boards):**

| Dimension | Value |
|-----------|-------|
| Thread | M3 x 0.5, female-female |
| Length | 8 mm (power boards) |
| Material | CDA 360 brass, nickel-plated |
| Hex width | 5.5 mm across flats |
| Mounting to heatsink | M3 x 5 mm flat-head screw from below |

**Nylon standoffs (Controller board):**

| Dimension | Value |
|-----------|-------|
| Thread | M3 x 0.5, female-female |
| Length | 12 mm (piggyback spacing from AC-Entry) |
| Material | Nylon 6/6, UL94 V-2 rated |
| Hex width | 5.5 mm across flats |
| Temperature rating | -40 C to +85 C |

**Aluminum L-brackets (AC-Entry vertical mount):**

| Dimension | Value |
|-----------|-------|
| Material | Aluminum 6061-T6, 2 mm sheet |
| Size | ~20 x 30 mm L-profile |
| Mounting | M3 screws to rear panel frame |
| Quantity | 4 (2 top edge, 2 bottom edge) |

### 8.3 Vibration and Shock Requirements

Per IEC 60068-2-6 and IEC 60068-2-27 (referenced by IEC 61851-23 for EV charging equipment):

| Test | Specification |
|------|---------------|
| Sinusoidal vibration | 10-150 Hz, 2g peak, 2 hours per axis (3 axes) |
| Mechanical shock | 30g, 11 ms half-sine, 3 shocks per direction (18 total) |
| Random vibration (transport) | 5-200 Hz, 1.5 grms, 30 min per axis |

Design features for vibration resistance:

- All screws use spring washers (Belleville for MOSFET screws, split lock for standoffs) or thread-locking compound (Loctite 243, medium strength)
- PCB mass is supported at >= 4 points, limiting maximum unsupported span to < 80 mm
- Heavy components (inductors, transformers) have supplemental adhesive bonding (Dow Corning 3145 RTV) to PCB in addition to solder joints
- Fan mounting uses silicone rubber grommets to decouple vibration
- Wire harnesses have strain relief at both connector ends and tie-down points every 50 mm along the routing path
- Vertical AC-Entry board secured with edge-card guides for lateral stability; natural frequency > 150 Hz
- DIN-rail MCB bolted to rear panel frame structure, not cantilevered from PCB

---

## 9. Thermal Derating and Airflow Validation

### 9.1 CFD Simulation Targets

| Parameter | Target | Limit |
|-----------|--------|-------|
| Max heatsink surface temp (at hottest MOSFET) | < 92 C at 55 C ambient, full load | 95 C absolute max |
| Max MOSFET junction temp | < 150 C | 175 C (device rating) |
| Max transformer hotspot | < 130 C | 155 C (Class F insulation) |
| Max DC bus capacitor temp | < 85 C | 105 C (rated life) |
| Airflow velocity over fins | >= 2.0 m/s | 1.5 m/s minimum |
| Total enclosure pressure drop | < 8 mm H2O | 10 mm H2O (fan stall margin) |
| Air temperature rise (inlet to outlet) | < 30 C | 35 C |

### 9.2 Thermal Derating Table

| Ambient Temp (C) | Max Output Power (kW) | % of Rated | Fan Speed (%) | Heatsink Temp (C) | T_j Estimate (C) |
|---|---|---|---|---|---|
| <= 35 | 30.0 | 100% | 30-50 | <= 67 | <= 107 |
| 40 | 30.0 | 100% | 50-60 | <= 72 | <= 112 |
| 45 | 30.0 | 100% | 60-80 | <= 82 | <= 122 |
| 50 | 25.0 | 83% | 80-90 | <= 85 | <= 130 |
| 55 | 20.0 | 67% | 100 | <= 92 | <= 140 |
| 60 | 15.0 | 50% | 100 | <= 92 | <= 140 |
| 65 | 0 (shutdown) | 0% | 100 -> off | — | — |

> [!tip] Derating is applied gradually
> The controller implements a continuous derating curve (not step changes) by reducing the maximum current command proportionally as heatsink temperature rises above the 75 C threshold. This avoids abrupt power transients during charging sessions. See [[09-Protection and Safety]] for OTP threshold definitions.

### 9.3 Airflow Resistance Estimate

**Rear-to-front path (intake to exhaust):**

```
Component                  Pressure Drop (mm H2O)
-----------------------    ----------------------
Rear panel intake vents          0.5
Dust filter (clean)               0.5
Intake plenum (low velocity)      0.2
Heatsink fin channels             3.5
  (~400 mm long, 40 mm fins,
   6 mm pitch, at 2.5 m/s)
PCB component obstructions        0.5
Front panel exhaust grille        0.3
----------------------------------------------
Rear-to-front total               5.5 mm H2O
```

At 5.5 mm H2O system impedance, 3x 80 mm exhaust fans (Sanyo Denki 9GA0812P4G01, push-pull equivalent at ~9 mm H2O max static pressure) deliver approximately 35-45 CFM combined, sufficient for the 1054 W total dissipation. The rear-to-front path is simpler than the former cross-flow + fin-channel dual-path design, with lower total pressure drop (5.5 vs ~5.8 mm H2O per path).

---

## 10. EMC Enclosure Considerations

### 10.1 Shielding Effectiveness Targets

| Frequency Range | Target SE | Method |
|----------------|-----------|--------|
| 150 kHz - 30 MHz (conducted) | N/A (handled by EMI filter on AC-Entry Zone A) | — |
| 30 MHz - 200 MHz | >= 40 dB | Panel joint continuity, gaskets |
| 200 MHz - 1 GHz | >= 30 dB | Slot control, waveguide vents |
| > 1 GHz | >= 20 dB | Aperture size control |

### 10.2 Panel Joint Design

- All panel edges have continuous conductive contact via one of:
  - Finger stock gasket (BeCu, tin-plated) on removable covers
  - Conductive EMI gasket (Chomerics CHO-SEAL 1285) on permanent joints
  - Direct metal-to-metal contact with chromate-coated mating surfaces (screw spacing <= 30 mm)
- Maximum slot length at any panel joint: < 15 mm (lambda/4 at 5 GHz)
- Screw spacing along panel joints: <= 30 mm for panels, <= 50 mm for non-critical covers
- Solid left and right sidewall panels (no fan cutouts) provide excellent lateral shielding

### 10.3 Cable Entry EMC

| Entry Point | EMC Treatment |
|-------------|---------------|
| AC input (J1) | Shielded cable, shield terminated 360 deg at rear panel bulkhead via EMC cable gland |
| DC output (J2/J3) | Studs with insulated bushings; cable shield bonded to PE stud at front panel exit |
| CAN bus (J5) | Shielded DB-9 with conductive backshell bonded to rear panel |
| Ethernet (J6) | Shielded RJ45 jack with integrated common-mode choke, shell bonded to rear panel |
| Fan wires (internal) | Ferrite bead on each fan wire pair, placed within 20 mm of board connector |

### 10.4 Ventilation EMC

For rear panel and top panel ventilation slots to maintain shielding effectiveness:

- Slot geometry: 3 mm wide x 30 mm long (waveguide below cutoff above ~5 GHz)
- Slots oriented perpendicular to longest enclosure dimension
- For frequencies below 1 GHz: slot length must be < 75 mm (lambda/4 at 1 GHz); the 30 mm slots satisfy this
- Front fan cutouts: honeycomb EMI filter panels (cell size 3 mm, depth 10 mm) behind fan guards for applications requiring > 40 dB SE at high frequencies
- Optional: honeycomb EMI filter panels on rear intake vents for high-EMC-requirement installations

### 10.5 Internal Partitioning — Vertical AC-Entry as EMC Shield

The vertical AC-Entry board provides natural EMC partitioning between the intake plenum (Controller board) and the power zone (PFC + DC-DC boards):

- **AC-Entry ground plane** acts as a shield plane spanning ~280x130 mm between the control and power sections
- **Zone A (EMI filter)** on the AC-Entry board sits at the boundary, filtering conducted emissions before they reach the intake plenum
- Signal harness pass-throughs (S1 flex cable from Controller to AC-Entry) have minimal exposure since the boards are physically adjacent (piggyback mounting)
- S2 harness (Controller to DC-DC) routes along the enclosure sidewall with ferrite beads at both ends
- 24V DC harness (P6) from DIN-rail PSU is SELV voltage — no EMC concern for pass-through

> [!note] EMC improvement over former layout
> The vertical AC-Entry board provides better EMC isolation than the former optional internal shield (0.5 mm aluminum sheet). The AC-Entry board's ground plane is a multi-layer copper pour (6-layer stackup, 3 oz outer layers) with lower impedance than a plain aluminum sheet, and the board's physical location naturally spans the full partition between control and power zones.

---

## 11. Assembly Sequence

### 11.1 Assembly Procedure

| Step | Action | Fastener/Tool | Torque |
|------|--------|--------------|--------|
| 1 | Install single heatsink into enclosure baseplate | 4-6x M4 x 10 flat-head, from below | 1.2 N-m |
| 2 | Apply thermal grease to heatsink at PFC module location | Shin-Etsu TC-30AG, stencil-applied | — |
| 3 | Install PFC board corner standoffs into heatsink | 4x M3 brass standoffs, threaded insert | Hand-tight |
| 4 | Mount PFC board onto heatsink (rear half) | 4x M4 x 10 module mounting screws + Belleville washers; 4x M3 x 6 at corner standoffs | 0.9 N-m (module) / 0.3 N-m (corners) |
| 5 | Apply TIM pads to heatsink at DAB primary MOSFET locations | Pre-cut GP3000S pads, peel-and-place | — |
| 6 | Install DC-DC board corner standoffs | 4x M3 brass standoffs | Hand-tight |
| 7 | Mount DC-DC board onto heatsink (front half) | 12x M3 x 8 primary MOSFET screws + Belleville washers; 4x M3 x 6 at corner standoffs | 0.45 N-m |
| 8 | Install P2 DC bus bar (PFC -> DC-DC) | 4x M4 hex-flange bolts (2 per board) | 1.0 N-m |
| 9 | Install DIN rail segment on rear panel frame | 2x M4 bolts to rear panel structure | 1.0 N-m |
| 10 | Snap D-curve 63 A MCB onto DIN rail | DIN-rail clip, click-to-lock | — |
| 11 | Install WDR-120-24 PSU onto DIN rail | DIN-rail clip, snap-on | — |
| 12 | Mount AC-Entry board vertically behind rear panel | 4x aluminum L-brackets (2 top, 2 bottom), M3 x 6 screws; install edge-card guides | 0.3 N-m |
| 13 | Connect AC input cables from rear panel connector through MCB to AC-Entry board Zone P | Ring terminals, M6 stud nuts | 2.0 N-m |
| 14 | Mount Controller board on AC-Entry back face | 4x M3 nylon standoffs (12 mm) + M3 nylon screws | 0.2 N-m |
| 15 | Connect S1 harness or flex cable (Controller -> AC-Entry) | Pico-Lock or board-to-board connector, click-to-lock | — |
| 16 | Install P1b bus bar (AC-Entry -> PFC) | 6x M4 hex-flange bolts (2 per phase, 3 phases) | 1.0 N-m |
| 17 | Connect S2 harness (Controller -> DC-DC) | Pico-Lock 16-pin, click-to-lock | — |
| 18 | Connect S4 harness (Controller -> PFC relay drives) | Pico-Lock 6-pin, click-to-lock | — |
| 19 | Connect S5 harness (Controller -> AC-Entry MCB status) | Pico-Lock 8-pin, click-to-lock | — |
| 20 | Connect 24V DC harness (P6) from WDR-120-24 to PFC, DC-DC, Controller, and AC-Entry boards | Micro-Fit 3.0 2-pin x4, click-to-lock | — |
| 21 | Install front exhaust fans (2-3x 80 mm or 92 mm) | 4x M4 screws per fan with rubber grommets | 0.5 N-m |
| 22 | Connect fan power harnesses (F1-F3) from Controller board | JST PH 2-pin connectors | — |
| 23 | Connect fan signal harness (F7) | JST PH 6-pin or 8-pin connector | — |
| 24 | Connect NTC harness (T1) | JST PH connector | — |
| 25 | Install output bus bars (PFC Zone D contactor -> front panel DC studs) | 2x M5 bolts (board side), M8 nuts (panel side) | 1.5 N-m / 3.0 N-m |
| 26 | Route and secure all harnesses with tie-down points | Cable ties, every 50 mm | — |
| 27 | Close top cover | 6x M3 captive screws | 0.3 N-m |
| 28 | Final inspection: verify all panel screws torqued, harnesses seated, no loose hardware | Visual + torque check | — |

### 11.2 Disassembly for Board Replacement

**To replace the PFC board:**

1. Remove top cover (6x captive screws)
2. Disconnect S4 harness (Pico-Lock)
3. Disconnect 24V DC harness P6 (Micro-Fit 3.0 2-pin, release tab)
4. Remove P1b bus bar (6x M4 bolts — AC-Entry side)
5. Remove P2 bus bar (4x M4 bolts — 2 bolts on PFC side)
6. Disconnect output bus bar from Zone D contactor
7. Remove 4x module mounting screws and 4x corner standoff screws
8. Lift PFC board vertically off heatsink
9. Clean and replace thermal grease / TIM pads on heatsink
10. Install replacement board (reverse of above)

**To replace the DC-DC board:**

1. Remove top cover
2. Disconnect S2 harness (Pico-Lock 16-pin)
3. Remove P2 bus bar (2 bolts on DC-DC side)
4. Remove 12x primary MOSFET screws and 4x corner standoff screws
5. Lift DC-DC board vertically off heatsink
6. Clean and replace TIM pads
7. Install replacement board (reverse of above)

**To replace the Controller board:**

1. Remove top cover
2. Disconnect S1 (flex cable / board-to-board), S2, S4, S5 harnesses
3. Disconnect 24V DC harness P6 (Micro-Fit 3.0 2-pin)
4. Disconnect F7 and T1 harnesses
5. Remove 4x M3 nylon screws from AC-Entry back face standoffs
6. Lift Controller board off standoffs
7. Install replacement board (reverse of above)

**To replace the AC-Entry board:**

1. Remove top cover
2. Remove Controller board first (see above)
3. Disconnect S5 harness
4. Remove P1b bus bar (6x M4 bolts)
5. Disconnect AC input cables from MCB/Zone P (M6 stud nuts)
6. Remove 4x L-bracket screws and edge-card guides
7. Slide AC-Entry board out from rear panel
8. Install replacement board (reverse of above)

Estimated field replacement time: < 15 minutes per board (Controller < 10 minutes).

---

## 12. Cross-References

- [[07-PCB-Layout/00-Board Partitioning|00-Board Partitioning]] — Board dimensions, layer counts, connector pinout definitions, harness specifications (updated for 5-board architecture)
- [[04-Thermal Budget]] — Loss allocation per board, thermal derating curves, CFD simulation parameters
- [[07-PCB-Layout/__init|07-PCB Layout]] — PCB-level thermal and mechanical constraints, keepout zones
- [[07-PCB-Layout/AC-Entry/04-Thermal Layout|AC-Entry Thermal Layout]] — AC-Entry-02 vertical board layout, Zone P/A thermal budget
- [[07-PCB-Layout/PFC/04-Thermal Layout|PFC Thermal Layout]] — PFC module pad placement, heatsink mounting hole pattern, TIM application area
- [[07-PCB-Layout/DC-DC/04-Thermal Layout|DC-DC Thermal Layout]] — DAB MOSFET thermal interface, primary/secondary heatsink mounting
- [[09-Protection and Safety]] — Fan failure detection logic, OTP thresholds, fault response matrix
- [[08-Power-On Sequence and Inrush Management]] — Startup sequence, MCB integration, pre-charge contactor mechanical placement
- [[04-SiC Device Thermal Parameters]] — Package thermal resistance data (Rth_jc, Rth_jb) for MSC080SMA120B and MSCSM120VR1M16CTPAG
- [[10-Mechanical Integration - Layout Options]] — Layout options analysis; recommends Option A (3U rack, single heatsink, 5-board architecture)
- [[Components/__init|Component Cost Summary]] — Per-module cost breakdown including single heatsink and 3U enclosure
- [[Components/05-Thermal and Mechanical]] — Heatsink, fan, and enclosure component selection

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (ST/LLC topology) |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to Microchip SiC + DAB topology: updated PFC to module-based MSCSM120VR1M16CTPAG mounting, DAB 24-MOSFET heatsink layout, S2 connector expanded to 16-pin, controller updated to dsPIC33CH512MP506, dual-sided DC-DC board notes, updated thermal resistance budget with new part numbers, revised cross-references |
| 0.3 | 2026-02-23 | Manas Pradhan | Merged Power Entry + AC-DC -> AC-Entry: updated from 5 to 4 boards, revised layout diagram, board placement, airflow path, connector table, mounting summary, assembly/disassembly sequence, cross-references |
| 0.4 | 2026-02-24 | Manas Pradhan | Cooling redesign: dual separate heatsinks with air baffle, 6-fan push-pull cross-flow (4x80mm sidewall + 2 fin-channel), per-zone thermal management, updated panel layout, layout diagram, airflow path, heatsink spec, fan system, connector table (F1-F7), pressure drop budget, assembly sequence |
| 0.5 | 2026-02-24 | Manas Pradhan | Added cross-reference to Layout Options for enclosure dimensional conflict resolution |
| 0.6 | 2026-02-24 | Manas Pradhan | Major rewrite for 3U rack / single heatsink / 5-board architecture (Option A): AC-Entry-02 vertical behind front panel as air baffle, Controller piggyback on AC-Entry back face, single ~400x280 mm heatsink, PFC board split from AC-Entry, front-to-rear airflow with 2-3 rear exhaust fans, P1b bus bar returns, solid sidewalls (no cross-flow), single thermal zone fan control, 482x320x133.5 mm 3U enclosure, complete assembly/disassembly rewrite |
| 0.7 | 2026-02-24 | Manas Pradhan | Aux PSU elimination: removed AUX-PSU-02 board from heatsink, added Meanwell WDR-120-24 DIN-rail PSU. Updated layout diagrams, connector table (removed P4/P5, added P6 24V bus), assembly sequence, board mounting, fan power routing, EMC partitioning, and cross-references. |
| 0.8 | 2026-02-24 | Manas Pradhan | Panel layout reversal to industry-standard AC-rear/DC-front: AC input (J1), CAN (J5), Ethernet (J6) moved to rear panel; DC output (J2/J3/J4) and exhaust fans moved to front panel. Airflow reversed to rear-to-front. AC-Entry board and Controller now behind rear panel; DIN-Rail PSU near rear panel. DC-DC board on front half of heatsink, PFC on rear half. P3b output bus bar lengthened to ~250-300 mm (+~1.5 W loss, acceptable). S2 harness max 250 mm. Fan cables ~300 mm (SELV, acceptable). S1/S5 harnesses shorter (~100-150 mm, improvement). Added industry alignment rationale, stacking benefit callout, and P3b trade-off note. |
