---
tags: [PDU, mechanical, cabinet, thermal, heatsink, open-frame, DAB, 3-leg-interleave]
created: 2026-02-22
updated: 2026-04-22
status: approved
aliases: [Mechanical Integration, Enclosure Design]
---

# 10 — Mechanical Integration

## 1. Overview

This document defines the mechanical integration of the 30 kW PDU module, covering how three PCBs (AC-Entry, PFC-02, **DCDC-02 Rev 1.0 = 3-leg interleaved DAB**), a Controller board, a shared heatsink (~**500×320 mm** — uprated Rev 1.0), bus bars, signal harnesses, and external connectors are configured as an open-frame sub-assembly for installation in a managed cabinet (Architecture A). The design accommodates:
- **PFC-02** — discrete Microchip SiC (MSCSICPFC/REF5 DS50002952B: 6× 700 V mSiC + 12× 1200 V mSiC Schottky) with dsPIC33AK on-board.
- **DCDC-02** — **3-leg interleaved DAB** per DS70005603A × 3 (24× MSC025SMA120B4 + 3× Payton 63166 main TX + 3× Payton 63296 shim + 3× dsPIC33CK per-leg). V_BUS consumed from PFC intra-module CAN-FD; no primary-side MCU.
- **Controller board** — dsPIC33AK (PFC) co-located with DC-DC supervisor dsPIC33CK + CAN-FD/SYNC distribution.

The AC-Entry board (AC-ENTRY-04, ~247×130 mm) mounts vertically at the rear face of the module frame. PIM sockets (card-edge) are eliminated in Rev 1.0 — MCUs placed directly on-PCB for cost and reliability.

### 1.1 Scope

The mechanical design addresses:

- **Module frame** — open-frame sub-assembly (no standalone enclosure; cabinet provides housing, EMC shielding, and IP protection)
- **Heatsink** — single forced-air cooled extrusion (~500×320 mm) shared between PFC and DC-DC boards
- **Cooling interface** — module heatsink fins aligned with cabinet airflow (fans provided by cabinet fan tray)
- **Bus bars** — P1b (AC-Entry to PFC), P2 (PFC to DC-DC), and output bus bars
- **Board mounting** — vertical AC-Entry at rear face, PIM-on-board mounting via card-edge sockets, heatsink-mounted power boards
- **Connectors** — all external and internal electrical interfaces
- **DIN-rail PSU** — Meanwell WDR-120-24 (24 VDC / 120 W) mounted at cabinet level (option to mount on module or cabinet backplane)
- **Airflow path** — rear-to-front forced convection through single heatsink fins

### 1.2 Form Factor

| Parameter | Value |
|-----------|-------|
| Dimensions (W × D × H) | ~**480 × 340 × 120 mm** (open-frame module, Rev 1.0) |
| Form factor | Open-frame module for cabinet slot |
| Volume | ~19.6 L |
| Power density | ~1.53 kW/L |
| Weight target | ~**12–14 kg** (no enclosure panels, Rev 1.0) |
| Module stacking | 5 modules per cabinet (150 kW) |
| Insertion method | Slide-rail, blind-mate DC output + AC input via cabinet backplane |

### 1.3 Design Philosophy

1. **Single heatsink simplicity** — one combined heatsink (~500×320 mm) replaces the former dual PFC + DC-DC heatsinks, reducing BOM count, assembly steps, and thermal interface complexity. Uniform thermal spreading across the full surface area.
2. **Industry-standard face layout** — AC input and CAN at the rear face (blind-mate to cabinet backplane); DC output and CAN (front port) at the front face. This AC-rear/DC-front convention matches commercial DC fast charger power modules (Phoenix Contact CHARX, ABB Terra HP, Kempower, Tritium), enabling system integrators to access DC bus bars from the front for cable routing to charging connectors while keeping AC mains wiring and CAN/Ethernet daisy-chains at the cabinet rear (installation side).
3. **Vertical AC-Entry as air baffle** — the AC-Entry board (AC-ENTRY-04, ~247x130 mm) mounts vertically at the rear face of the module frame, naturally partitioning the air intake zone from the power conversion zone within the cabinet slot.
4. **On-PCB controller integration (Rev 1.0)** — PIM sockets retired; dsPIC33AK (PFC, per MSCSICPFC/REF5 DS50002952B) and all dsPIC33CK instances (DC-DC supervisor on Controller board + 3 per-leg slaves on DCDC-02) are placed directly on-PCB. No primary-side MCU per leg (Rev 1.1); primary-side island on each leg carries only SiC gate drivers + UCC28600D 12 V bias supply. This reduces BOM (no Samtec sockets), cuts vertical stack height by ~47 mm vs PIM, and improves reliability (no card-edge contact).
5. **MCB at cabinet level** — per-module overcurrent protection (D-curve 63A MCB) is provided by the cabinet backplane. No MCB on the module. See [[13-Cabinet Backplane Design]].
6. **Serviceability** — cabinet hot-swap slide-out design: the entire module slides out of the cabinet slot on rails for field service. Each board and PIM is independently replaceable once the module is extracted. PIMs unplug from their card-edge socket (no tools required). Signal harnesses use latching connectors for tool-free disconnect.
7. **Thermal performance** — direct MOSFET-to-heatsink mounting with low-resistance TIM; heatsink sized for full 30 kW at 55 C ambient without derating. The module-based PFC (MSCSM120VR1M16CTPAG) simplifies mounting with its integrated baseplate.
8. **EMC shielding** — continuous conductive contact at all panel joints; filtered cable entries; vertical AC-Entry board acts as EMC partition between intake plenum and power zone.
9. **Manufacturability** — open-frame sub-assembly; module frame is simple bent sheet metal or extruded rails. Heatsink is a single extrusion cut to length.
10. **COTS auxiliary power** — a Meanwell WDR-120-24 DIN-rail PSU replaces the former custom Aux PSU board, eliminating custom flyback transformer design, hipot testing of custom isolation barriers, and PCB layout complexity. Per-board isolated DC-DC modules derive gate drive rails locally.

---

## 2. Enclosure Design

> [!warning] Enclosure Eliminated (Architecture A)
> The module no longer has its own 3U rack enclosure. The cabinet provides the outer enclosure (IP54). This section describes the module-level mechanical frame (open-frame sub-assembly) and its interface to the cabinet slot.

### 2.1 Material and Finish

| Property | Specification |
|----------|---------------|
| Material | Aluminum 6061-T6, 1.2 mm walls / 1.6 mm baseplate |
| Surface treatment | Chromate conversion coating (MIL-DTL-5541, Type I, Class 3) |
| Exterior finish | Powder coat, RAL 7016 (anthracite grey), 60-80 um |
| EMC conductivity | Chromate under powder coat on mating surfaces; bare aluminum or conductive gasket at panel joints |

> [!tip] Why 6061-T6?
> Provides good strength-to-weight ratio (yield 276 MPa), machinability, and corrosion resistance. 1.2 mm sheet keeps weight under budget while providing adequate stiffness for slide-rail loads. The open-frame module uses simple bent sheet metal or extruded rails rather than a full enclosed chassis.

### 2.2 IP Rating

- **Module level:** The open-frame module has no IP rating of its own. Finger protection (IP20 equivalent) is provided by connector plates on the front and rear faces.
- **Cabinet level (IP54):** The managed cabinet provides IP54 protection for all installed modules. Dust filtration, rain ingress protection, and EMC shielding are cabinet responsibilities. See [[13-Cabinet Backplane Design]].

### 2.3 Module Face Layout

**Front face (~440 x 120 mm) — connector plate:**
- DC output studs (M8, + / - / PE), center
- CAN bus port (front, Molex Micro-Fit 3.0 4-pin, on DC-DC board), center-right
- Status LEDs (Power, Fault, CAN Activity), right of center
- Extraction handle with latch mechanism, right side
- PE bonding stud (M6), bottom corner
- Open mesh or perforated plate for airflow pass-through (no module-level fans)

**Left and right side rails (320 x 120 mm):**
- Open-frame extruded rails or bent sheet metal
- Slide rail mounting points for cabinet slot
- No solid panels — cabinet provides lateral enclosure

**Rear face (~440 x 120 mm) — connector plate:**
- AC input connector (3-phase + PE), blind-mate to cabinet backplane
- CAN bus port (DB-9 or M12), center-left — rear CAN connector is on PFC board
- AC-Entry board mounts vertically behind rear face connector plate
- Open mesh or perforated plate for cabinet airflow intake

**Top (open):**
- No top panel — open-frame; cabinet provides top cover
- Module accessible from above when extracted from cabinet slot

**Bottom (baseplate, ~440 x 320 mm):**
- Slide rail mounting points, 4x M4 tapped holes per side
- Baseplate supports heatsink and provides structural rigidity

### 2.4 Cabinet Slide Rails

- Type: Telescoping ball-bearing slides, 320 mm travel
- Load rating: >=30 kg per pair (provides margin for ~10 kg module)
- Hot-swap: module slides out of cabinet slot for service; blind-mate DC and AC connectors engage automatically on insertion
- Latch: front face latch locks module in operating position; lever releases for extraction
- Guide pins: 2x tapered guide pins on front face align module to cabinet backplane before electrical contact
- Rails attach to module side rails and cabinet slot guides

---

## 3. Internal Layout and Board Arrangement

### 3.1 Top-Down Layout Diagram

```
    <────────────────── ~440 mm (module width) ─────────────>

    FRONT FACE [DC+] [DC−] [PE] [LEDs] [HANDLE] [mesh]
    ┌────────────────────────────────────────────────────────┐ ^
    │                                                        │ |
    │  │  ┌──DC-DC Board──────┐       ┌──PFC Board──────┐  │ │ |
    │  │  │  DCDC-02            │  P2   │  PFC-02          │  │ │ |
    │  │  │  250 × 180        │ bus   │  ~250 × 180     │  │ │ |
    │  │  │  DC-DC converter    │ bar   │  Vienna PFC     │  │ │ |
    │  │  │  [4x MOSFET][Xfmr]│ ~50mm │  Zones B/C/D    │  │ │ | 320
    │  │  │  [Diodes] [Out]   │       │  (MSCSM120VR..  │  │ │ | mm
    │  │  │  [DC-DC PIM]       │ CAN   │  [PFC PIM]      │  │ │ |
    │  │  │  (dsPIC33CK)      │ int.  │  (MA330049)     │  │ │ |
    │  │  └───────────────────┘ wire  └─────────────────┘  │ │ |
    │  │                                                    │ │ |
    │  │  ═══ Single Heatsink (~400 × 280 mm) ═══════════  │ │ |
    │  │                                                    │ │ |
    │  ╠════════════════════════════════════════════════════╣ │ |
    │  │   AIR INTAKE ZONE                                  │ |
    │  │   (cabinet airflow enters from rear)                │ |
    │  ╠═══════════════════════════╣                         │ |
    │  ║ AC-Entry (vert, ~247×130) ║                         │ |
    │  ║ AC-ENTRY-04               ║                         │ |
    │  ║ Zone P │ Zone A           ║                         │ |
    │  │   P1b bus bar                                      │ │ |
    │  │   (~80-120mm)                                      │ │ |
    │  │   AC-Entry → PFC                                   │ │ v
    └──│────────────────────────────────────────────────────│─┘
    REAR FACE [AC IN] [CAN]  (blind-mate to cabinet backplane)

    Airflow: REAR (cabinet intake) ──────────> FRONT (cabinet exhaust)
```

> [!note] Board Arrangement Summary
> The vertical AC-Entry board (AC-ENTRY-04, ~247×130 mm) sits at the rear face of the module frame, partitioning the air intake zone from the power conversion zone. Beyond the intake zone, the single heatsink (~500×320 mm) occupies most of the module baseplate area. The PFC board (PFC-02, ~250×180 mm) mounts nearest to the AC-Entry (rear portion of heatsink) with its dsPIC33AK directly on PCB, and the **DCDC-02 board (~460×300 mm)** — hosting **three interleaved DAB legs side-by-side** — mounts adjacent to it, occupying the remaining heatsink span. Each DAB leg has its own Payton transformer + Payton shim + 8× MSC025SMA120B4 FETs in a dedicated heatsink pocket (~150×300 mm per pocket). The Controller board (hosting the DC-DC supervisor dsPIC33CK + intra-module CAN-FD hub + 120° SYNC distribution to DCDC-02 leg slaves) is piggybacked on a low-profile daughterboard. The PFC dsPIC33AK is *not* on the Controller board — it sits directly on PFC-02 per MSCSICPFC/REF5; only the DC-DC supervisor lives on the Controller board. Internal CAN-FD + SYNC wiring connects PFC → supervisor → 3 legs.

### 3.2 Side Profile (Cross-Section)

```
    <────────────── 320 mm (depth) ──────────────>

    FRONT FACE                                     REAR FACE
    ┌──────────────────────────────────────────────┐  ^ 120 mm
    │                                  ║AC-Entry║  │  | module
    │          ← air intake zone ──→  ║vert.  ║   │  | height
    │                                  ║~130mm ║   │  |
    │              P1b                 ║       ║   │  |
    │            bus bar               ║       ║   │  |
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
              (cabinet fan tray)           (cabinet rear)
```

> [!note] DC-DC board component layout
> The full-bridge DC-DC topology uses 4x MSC025SMA120B4 SiC MOSFETs + SiC Schottky diodes and a single transformer. The MOSFETs mount on the bottom (heatsink-facing) side for direct thermal contact. The transformer and output filter components are on the top side. With fewer components than the former 3-phase interleaved DAB design (4 MOSFETs + 1 transformer vs 24 MOSFETs + 3 transformers + 3 inductors), the board layout is significantly simpler. With 120 mm module height, there is adequate top clearance for the transformer and wiring.

### 3.3 Board Placement Rules

| Rule | Specification |
|------|---------------|
| AC-Entry board position | Vertical, at rear face of module frame, spanning ~247 mm width with edge-card guides top and bottom |
| PFC board position | Heatsink-mounted, rear half of heatsink (nearest to AC-Entry), spanning ~250 mm; PFC PIM (custom PIM-equiv, 51×38.5 mm, ~47 mm above board) in card-edge socket |
| DC-DC board position | Heatsink-mounted, front half of heatsink (adjacent to PFC), spanning 250 mm; DC-DC PIM (dsPIC33CK256MP506, 51x38.5 mm, ~47 mm above board) in card-edge socket |
| DIN-Rail PSU position | Cabinet level (backplane or cabinet DIN rail); not on module |
| Board-to-board clearance | >= 10 mm vertical, >= 5 mm horizontal (airflow channels) |
| Signal harness routing | Along module side rails, physically separated >= 15 mm from bus bars |
| Creepage (AC to frame) | >= 8 mm (per IEC 62109-1 for 530 VAC working voltage) |
| Creepage (DC bus to frame) | >= 10 mm (920 VDC bus) |
| P1b bus bar clearance | >= 8 mm creepage from bus bar conductors to module frame and signal harnesses |

### 3.4 Airflow Path

The airflow uses a **rear-to-front** architecture driven by the cabinet fan tray, with the vertical AC-Entry board serving as a natural air baffle between the intake zone and the power conversion zone:

1. **Cabinet slot air intake** — ambient air enters from the cabinet rear through the module's rear face mesh/perforations, surrounding the AC-Entry board area.

2. **Intake zone** — air distributes across the full width of the module in the zone between the vertical AC-Entry board and the heatsink-mounted power boards.

3. **Heatsink passage** — air passes through the single heatsink fin channels (~400 mm length, 40 mm fin height, 6 mm pitch), absorbing the combined PFC + DC-DC heat load (~738 W total: 363 W PFC + 375 W DC-DC).

4. **Cabinet fan tray exhaust** — warm air exits through the module front face mesh and is drawn out by the cabinet fan tray (fans are not on the module).

**Key advantages of cabinet-managed airflow:**
- Clean unidirectional airflow path — no recirculation or cross-flow complexity
- Vertical AC-Entry board acts as natural air baffle without a dedicated part
- PIMs integrated directly on power boards — no separate controller board needed
- Industry-standard AC-rear/DC-front layout — compatible with cabinet-level airflow management and front-access DC bus bar servicing
- No module-level fans — reduces module BOM, wiring, and failure modes; fan maintenance is centralized at cabinet level
- Single thermal zone simplifies monitoring (one NTC on heatsink, reported to cabinet controller via CAN)

> [!note] DC-DC thermal simplification
> The full-bridge DC-DC topology with 4x MSC025SMA120B4 MOSFETs + SiC Schottky diodes and a single transformer produces significantly less total loss (~375 W) than the former 3-phase interleaved DAB (~691 W). All 4 MOSFETs mount on the bottom (heatsink-facing) side for direct thermal contact. The reduced component count eliminates the need for top-side heatsink bars or dual-sided MOSFET cooling. The open-frame module height provides ample clearance for the single transformer on the top side.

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
| Combined heat load | ~738 W (363 W PFC + 375 W DC-DC) |
| Rth_sa (at 3 m/s) | 0.03-0.035 deg C/W |
| Mass | ~4 kg |

> [!note] Single heatsink advantages
> The single heatsink (~500×320 mm, Rev 1.0) replaces the former 400×280 mm Polymorphic-era heatsink with a larger combined extrusion to accommodate the 3-leg DAB + PFC footprint. PFC-02 devices (18× discrete SiC per DS50002952B) screw directly to the heatsink at the rear portion; **DCDC-02's 24× MSC025SMA120B4 FETs** (TO-247-4) + 3× main transformers + 3× shim inductors screw/bolt to the front portion, with three per-leg thermal pockets (~150×300 mm each) arranged side-by-side for rear-to-front airflow.

### 4.2 Thermal Calculation

**Combined heatsink temperature at worst case (55 C ambient, ~738 W total dissipation):**

```
T_heatsink = T_ambient + (P_total x Rth_sa)
T_heatsink = 55 + (738 x 0.035) = 55 + 25.8 = 80.8 C
```

At Ths ~ 81 C and 55 C ambient, the heatsink temperature is well within limits. The reduced DC-DC losses (fewer MOSFETs, single transformer) provide substantial thermal margin. The combined Rth_sa of 0.035 C/W is achievable with a standard 400 mm extruded aluminum profile at forced-air flow rates of 25-35 CFM provided by the cabinet fan tray.

**At nominal ambient (45 C):**

```
T_heatsink = 45 + (738 x 0.035) = 45 + 25.8 = 70.8 C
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

**DC-DC stage — per MOSFET (MSC025SMA120B4 in TO-247-4):**

| Thermal Path | Symbol | Value (C/W) | Notes |
|--------------|--------|-------------|-------|
| Junction to case | Rth_jc | 0.29 | MSC025SMA120B4 datasheet maximum |
| Case to heatsink | Rth_cs | 0.12 | GP3000S, 0.25 mm, 1.3 cm2 contact |
| Heatsink to ambient | Rth_sa | 0.35 | Forced air, per device footprint |
| **Junction to ambient** | **Rth_ja** | **0.76** | **Total** |

**PFC stage — PFC module (MSCSM120VR1M16CTPAG):**

| Thermal Path | Symbol | Value (C/W) | Notes |
|--------------|--------|-------------|-------|
| Junction to case | Rth_jc | 0.35 | Module datasheet (per switch position) |
| Case to heatsink | Rth_cs | 0.08 | Module baseplate, direct bolt, thermal grease |
| Heatsink to ambient | Rth_sa | 0.25 | Forced air, larger module footprint |
| **Junction to ambient** | **Rth_ja** | **0.68** | **Total** |

> [!note] PFC module thermal advantage
> The MSCSM120VR1M16CTPAG power module has an integrated copper baseplate with factory-applied DBC substrate, providing lower Rth_jc than discrete TO-247 packages. The module bolts directly to the heatsink via 4 mounting holes with thermal grease, eliminating the need for individual MOSFET TIM pads on the PFC stage.

**Temperature check at worst case (55 C ambient, single DC-DC MOSFET dissipating 70 W):**

```
T_junction = T_ambient + (P_diss x Rth_ja)
T_junction = 55 + (70 x 0.76) = 108.2 C
```

This provides 67 C margin to the 175 C SiC junction limit, or 42 C margin to the 150 C design target.

### 4.5 Heatsink Mounting

- DC-DC MOSFET packages (MSC025SMA120B4, TO-247-4) are screwed directly through the PCB mounting hole into tapped M3 holes in the heatsink base
- PFC module (MSCSM120VR1M16CTPAG) bolts to heatsink via 4x M4 mounting holes in the module baseplate, with screws passing through the PCB
- Screw (MOSFETs): M3 x 8 mm pan-head, zinc-plated steel
- Screw (PFC module): M4 x 10 mm pan-head, zinc-plated steel
- Washer: Belleville spring washer (maintains clamp force under thermal cycling)
- Torque (MOSFETs): 0.4-0.5 N-m
- Torque (PFC module): 0.8-1.0 N-m
- Additional PCB support: 4x M3 standoffs at board corners, 8 mm height, brass (nickel-plated), tapped into heatsink
- Heatsink to module baseplate: 4-6x M4 x 10 flat-head screws from below, 1.2 N-m

> [!warning] Torque control is critical
> Under-torquing increases Rth_cs and risks thermal runaway. Over-torquing can crack the ceramic substrate in insulated packages or deform the PCB. Use a calibrated torque screwdriver during assembly.

---

## 5. Cooling Interface (Cabinet Fan Tray)

> [!warning] Fans Relocated to Cabinet (Architecture A)
> The module no longer has its own fans. The cabinet provides a centralized fan tray that drives airflow through all module slots. This section describes the module's cooling interface requirements and thermal monitoring.

### 5.1 Airflow Requirements

The module heatsink requires a minimum of 25-35 CFM of forced airflow (rear-to-front) to maintain the combined Rth_sa of 0.035 C/W at full 30 kW load. The cabinet fan tray must deliver this airflow per module slot.

| Parameter | Requirement |
|-----------|-------------|
| Minimum airflow per module | 25 CFM (at 55 C ambient, 30 kW) |
| Nominal airflow per module | 35 CFM (at 45 C ambient, 30 kW) |
| Heatsink pressure drop | ~3.5 mm H2O (at 2.5 m/s through fins) |
| Module total pressure drop | ~5.5 mm H2O (including intake/exhaust mesh) |
| Airflow direction | Rear-to-front (aligned with cabinet fan tray) |

### 5.2 Thermal Monitoring

The PFC dsPIC33AK reads heatsink temperature via NTC thermistors bonded to the heatsink base (one near PFC zone, three per-leg near each DAB leg hotspot). Per-leg temperatures reported by each DC-DC leg slave to the supervisor via CAN-FD; aggregate reported to the cabinet controller for centralized fan-tray PWM management.

**Module-level thermal thresholds:**
```
Heatsink Temp (C)      Module Action
-----------------      -------------
      <= 75                 Normal operation (full power)
       80                   Report THERMAL_WARNING via CAN
       85                   Begin power derating
      >= 90                 FAULT -> OTP shutdown
```

> [!note] Fan control delegation
> Fan speed control is delegated to the cabinet controller, which reads heatsink temperatures from all installed modules via CAN and adjusts the centralized fan tray accordingly. This eliminates per-module fan wiring, fan power circuits (K7812MT buck converter), and fan-fail detection logic from the module firmware. The PFC PIM retains the NTC sensor and OTP shutdown threshold as a module-level safety backup.

### 5.3 Dust Filter and Intake Screens

Dust filtration is provided at cabinet level (rear intake vents with replaceable polyester mesh filters). The module front and rear face meshes are coarse stainless steel screens (20 mesh) for finger protection only, not dust filtration. See [[13-Cabinet Backplane Design]] for cabinet-level filter specifications.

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
| Voltage rating | 650 VDC (working), 2500 VDC (hipot test) |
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

The P3b output bus bar carries the DC output current from the PFC board contactor (Zone D, EV200 contactor) to the front face DC output studs.

| Parameter | Specification |
|-----------|---------------|
| Rating | 100 A continuous |
| Material | Copper, C11000, tin-plated |
| Thickness | 3.0 mm |
| Width | 30 mm |
| Length | ~250-300 mm (PFC board Zone D to front face studs) |
| DC resistance | < 0.30 mR |
| Current density | < 3.3 A/mm2 (< 25 C rise) |
| Insulation | Kapton sleeve or heat-shrink, rated 1000 VDC |
| Mounting (board side) | M5 bolts to PCB bus bar pads, 1.5 N-m |
| Mounting (front face side) | M8 studs through front face connector plate, insulating bushings |

Two bars are required: DC_OUT+ and DC_OUT-. A third PE bar or braid bonds the DC output ground reference to the module frame PE stud.

> [!note] P3b Length Trade-Off (AC-Rear/DC-Front Layout)
> The reversed face layout increases P3b from ~150 mm to ~250-300 mm, as DC output now routes from the PFC board (rear half of heatsink) to the front face. This adds ~0.15 mR resistance (~1.5 W at 100 A full load) and ~$3-5 bus bar cost. The additional loss is <0.005% of rated power — fully acceptable for the system integration benefits of front-accessible DC output.

### 6.4 AC Input Interconnect

| Parameter | Specification |
|-----------|---------------|
| Type | Direct PCB-to-connector via vertical AC-Entry board mounting |
| Notes | AC-Entry board Zone P (power entry) sits directly behind the rear face connector plate. Wire length is minimized to ~30-50 mm between the blind-mate connector and the board edge. AC power routes directly to Zone A (EMI filter); MCB protection is at cabinet backplane level. |

> [!note] Simplified AC input path
> The vertical mounting of the AC-Entry board at the rear face greatly shortens the AC input wiring. The former ~200 mm cable run from the connector to the horizontal AC-Entry board is replaced by a ~30-50 mm direct connection via the blind-mate cabinet backplane interface, reducing wiring losses and simplifying assembly.

---

## 7. Connector Specifications

### 7.1 External Connectors

| ID | Connector | Type | Rating | Location | Mating Cycles |
|----|-----------|------|--------|----------|---------------|
| J1 | AC Input (L1/L2/L3/PE) | Blind-mate to cabinet backplane | 530 VAC, 60 A | Rear face | 500+ (blind-mate) |
| J2 | DC Output (+) | M8 stud, flanged, insulated bushing | 650 VDC, 100 A | Front face | 500 (blind-mate option) |
| J3 | DC Output (-) | M8 stud, flanged, insulated bushing | 650 VDC, 100 A | Front face | 500 |
| J4 | PE Output | M6 stud, direct bonded to module frame | — | Front face | — |
| J5 | CAN Bus (rear) | Molex Micro-Fit 3.0, 4-pin (43025-0400) | 1 Mbps, 5 VDC | Rear face (on PFC board) | 500 |
| J5b | CAN Bus (front) | Molex Micro-Fit 3.0, 4-pin (43025-0400) | 1 Mbps, 5 VDC | Front face (on DC-DC board) | 500 |

> [!tip] Dual CAN Ports — Stacking Benefit
> The rear CAN port (J5, on PFC board) and front CAN port (J5b, on DC-DC board) enable flexible daisy-chain wiring for 5-module cabinet stacking. Infrastructure cabling (AC mains, CAN bus) stays at the cabinet rear (installation side), physically separated from the front DC output zone where charging cables are routed. The front CAN port provides an alternative connection point for system integrators. Both use Molex Micro-Fit 3.0 4-pin connectors (CANH, CANL, GND, +5V).

### 7.2 Internal Connectors (Board-to-Board)

| ID | Connector | Mating Pair | Rating | From -> To |
|----|-----------|-------------|--------|-----------|
| P1b | Bus bar (bolted) | M4 bolted pads | 530 VAC, 60 A/phase | AC-Entry -> PFC |
| P2 | Bus bar (bolted) | M4 bolted pads | 920 VDC, 40 A | PFC -> DC-DC |
| P6 | Molex Micro-Fit 3.0, 2-pin (43025-0200) | 43020-0201 | 24 VDC, 3 A | Cabinet backplane -> PFC, DC-DC, AC-Entry (x3 drops) |
| S4' | Molex Micro-Fit 3.0, 4-pin (43025-0400) | 43020-0401 | 3.3 V signal, 50 mA | PFC board -> AC-Entry (relay drives only, ~100-150 mm) |
| CAN_INT | Twisted pair (CANH/CANL/GND), ~200-250 mm | — | CAN-FD, 5 Mbps | PFC board <-> DC-DC board (internal CAN bus) |
| F1-F3 | — | — | — | Eliminated — fans at cabinet level (fan tray) |
| F7 | — | — | — | Eliminated — fan control at cabinet level |
| T1 | JST PH 2-pin | PHR-2 | NTC signal | Heatsink NTC -> PFC PIM ADC |

> [!note] Connector changes for Dual-PIM architecture
> Key changes from the former Controller-board design:
> - **S1, S2, S5 eliminated** — PIMs plug directly into their respective power boards via card-edge sockets, removing all Controller-to-board signal harnesses
> - **S4 replaced by S4'** — now 4-pin Molex Micro-Fit 3.0 from PFC board to AC-Entry (~100-150 mm), relay drives only
> - **CAN_INT added** — twisted pair (~200-250 mm) between PFC and DC-DC boards for inter-PIM CAN communication
> - **P6 reduced** — 3 drops (PFC, DC-DC, AC-Entry) instead of 4 (no Controller board)
> - **F1-F3, F7 eliminated** — fans are at cabinet level (fan tray); no module-level fan harnesses
> - **T1 retained** — NTC routed to PFC PIM for heatsink temperature reporting via CAN
> - **J5/J5b CAN ports** — rear CAN on PFC board, front CAN on DC-DC board (both Molex Micro-Fit 3.0 4-pin)
> - **J6 Ethernet eliminated** — W5500 removed with Controller board

### 7.3 Connector Placement Rules

- High-voltage connectors (P1b, P2, J1, J2, J3): minimum 10 mm creepage to module frame and to any signal connector
- Signal harnesses (S4', CAN_INT, T1): routed in a dedicated channel along the module side rail, separated >= 15 mm from any power conductor
- 24V DC harness (P6): routed from cabinet backplane connector along module side rail to heatsink-mounted boards and AC-Entry board (3 drops total), 20 AWG, SELV voltage
- CAN_INT twisted pair (PFC <-> DC-DC): ~200-250 mm, routed along module side rail between the two heatsink-mounted boards
- All connectors must be keyed or polarized to prevent mis-mating
- Locking/latching connectors required for all harnesses subject to vibration (Micro-Fit 3.0 and Pico-Lock both have latches)

---

## 8. Board Mounting and Standoffs

### 8.1 Mounting Summary

| Board | Mount Surface | Mount Method | Standoff Type | Fastener | Count |
|-------|--------------|-------------|---------------|----------|-------|
| AC-Entry | Vertical, rear face of module frame | L-brackets top and bottom, edge-card guides | Aluminum L-bracket, 2 mm | M3 x 6 pan-head to rear face frame | 4 brackets (2 top, 2 bottom) |
| PFC | Heatsink (rear half, PFC zone) | Module screws + corner standoffs | Brass, M3/M4, nickel-plated | M4 x 10 module + M3 x 6 corner | 4 module + 4 corner |
| DC-DC | Heatsink (front half, DC-DC zone) | MOSFET screws + corner standoffs | Brass, M3, nickel-plated | M3 x 8 pan-head + Belleville | 4 MOSFET + 4 corner |
| DIN-Rail PSU | Cabinet level (backplane or DIN rail) | Not on module | — | — | — |

> [!note] AC-Entry vertical mounting
> The AC-Entry board (~247x130 mm) mounts vertically at the rear face of the module frame using aluminum L-brackets at the top and bottom edges. The brackets bolt to the module rear face structure, providing rigid support. Edge-card guides along the left and right sides prevent lateral movement. The board mass is < 200 g, so the mounting loads are modest. The MCB is located at cabinet level (see [[13-Cabinet Backplane Design]]), not on the module.

> [!note] PIM card-edge mounting
> Each PIM (51 × 38.5 mm, per DS50002853A) plugs into a Samtec MECF-30-01-L-DV-WT card-edge socket soldered to its respective power board (PFC or DC-DC). The PIM stands ~47 mm above the board surface (8 mm socket + 38.5 mm PIM vertical height). No additional mechanical fasteners are required — the card-edge connector provides both electrical connection and mechanical retention. For high-vibration applications, an optional board retainer clip can be added. Height budget check: heatsink base (~8 mm) + fins (~40 mm below baseplate) + PCB (1.6 mm) + components (~15 mm) + PIM (~47 mm) = ~112 mm total from module baseplate, within the 120 mm module height (8 mm margin). Both PIMs use the same custom PIM-equivalent board (routes all 8 PGs to edge connector, $17.50 each @100).

> [!note] DC-DC board MOSFET mounting
> The full-bridge DC-DC topology uses 4x MSC025SMA120B4 SiC MOSFETs, all mounted on the bottom (heatsink-facing) side via M3 screws with Belleville washers. The reduced device count (4 vs the former 24) greatly simplifies assembly and thermal interface management. SiC Schottky diodes are also bottom-mounted for heatsink contact. The single transformer mounts on the top side.

> [!note] PIM grounding
> Each MA330049 PIM connects to its host board's ground plane via the card-edge connector. The host board provides the single-point chassis ground connection via a dedicated grounding pad bonded to the heatsink/module frame.

### 8.2 Standoff Details

**Brass standoffs (power boards):**

| Dimension | Value |
|-----------|-------|
| Thread | M3 x 0.5, female-female |
| Length | 8 mm (power boards) |
| Material | CDA 360 brass, nickel-plated |
| Hex width | 5.5 mm across flats |
| Mounting to heatsink | M3 x 5 mm flat-head screw from below |

**Aluminum L-brackets (AC-Entry vertical mount):**

| Dimension | Value |
|-----------|-------|
| Material | Aluminum 6061-T6, 2 mm sheet |
| Size | ~20 x 30 mm L-profile |
| Mounting | M3 screws to rear face frame |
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
- MCB at cabinet backplane level (not on module)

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
| Total module pressure drop | < 8 mm H2O | 10 mm H2O (cabinet fan margin) |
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
> The controller implements a continuous derating curve (not step changes) by reducing the maximum current command proportionally as heatsink temperature rises above the 75 C threshold. This avoids abrupt power transients during charging sessions. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/09-Protection and Safety]] for OTP threshold definitions.

### 9.3 Airflow Resistance Estimate

**Rear-to-front path (intake to exhaust):**

```
Component                  Pressure Drop (mm H2O)
-----------------------    ----------------------
Module rear face mesh            0.3
Intake zone (low velocity)       0.2
Heatsink fin channels             3.5
  (~400 mm long, 40 mm fins,
   6 mm pitch, at 2.5 m/s)
PCB component obstructions        0.5
Module front face mesh            0.3
----------------------------------------------
Module total                      4.8 mm H2O
```

At 4.8 mm H2O module impedance, the cabinet fan tray must provide sufficient static pressure to drive 25-35 CFM through each module slot (including cabinet-level duct losses and dust filters). The module pressure drop is lower than the former enclosed design (4.8 vs 5.5 mm H2O) due to elimination of enclosed panel restrictions. See [[13-Cabinet Backplane Design]] for cabinet-level airflow budget.

---

## 10. EMC Considerations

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
- Cabinet slot walls provide lateral EMC shielding between adjacent modules

### 10.3 Cable Entry EMC

| Entry Point | EMC Treatment |
|-------------|---------------|
| AC input (J1) | Blind-mate to cabinet backplane; EMC shielding at cabinet connector interface |
| DC output (J2/J3) | Studs with insulated bushings; cable shield bonded to PE stud at front face |
| CAN bus (J5/J5b) | Molex Micro-Fit 3.0 with conductive housing bonded to connector plate; CAN_INT internal wire has ferrite beads at both ends |

### 10.4 Ventilation EMC

EMC shielding is primarily the cabinet's responsibility. At the module level, the connector plates and AC-Entry board provide internal EMC partitioning:

- Slot geometry: 3 mm wide x 30 mm long (waveguide below cutoff above ~5 GHz)
- Slots oriented perpendicular to longest module dimension
- For frequencies below 1 GHz: slot length must be < 75 mm (lambda/4 at 1 GHz); the 30 mm slots satisfy this
- Cabinet-level fan tray and intake vents: EMI filter panels provided at cabinet level for applications requiring > 40 dB SE at high frequencies
- Optional: honeycomb EMI filter panels on rear intake vents for high-EMC-requirement installations

### 10.5 Internal Partitioning — Vertical AC-Entry as EMC Shield

The vertical AC-Entry board provides natural EMC partitioning between the intake plenum and the power zone (PFC + DC-DC boards):

- **AC-Entry ground plane** acts as a shield plane spanning ~247x130 mm between the intake zone and power sections
- **Zone A (EMI filter)** on the AC-Entry board sits at the boundary, filtering conducted emissions before they reach the intake zone
- S4' harness (PFC board to AC-Entry, ~100-150 mm) is short and carries only relay drive signals — minimal EMC exposure
- CAN_INT twisted pair (PFC to DC-DC, ~200-250 mm) routes along the module side rail with ferrite beads at both ends; differential signaling provides inherent noise immunity
- 24V DC harness (P6) from DIN-rail PSU is SELV voltage — no EMC concern for pass-through

> [!note] EMC improvement over former layout
> The vertical AC-Entry board provides better EMC isolation than the former optional internal shield (0.5 mm aluminum sheet). The AC-Entry board's ground plane is a multi-layer copper pour with lower impedance than a plain aluminum sheet, and the board's physical location naturally spans the full partition between the intake zone and power zone. With the Dual-PIM architecture, the elimination of S1 and S2 signal harnesses removes two EMC-sensitive cable runs that previously crossed this boundary.

---

## 11. Assembly Sequence

### 11.1 Assembly Procedure

| Step | Action | Fastener/Tool | Torque |
|------|--------|--------------|--------|
| 1 | Install single heatsink into module baseplate | 4-6x M4 x 10 flat-head, from below | 1.2 N-m |
| 2 | Apply thermal grease to heatsink at PFC module location | Shin-Etsu TC-30AG, stencil-applied | — |
| 3 | Install PFC board corner standoffs into heatsink | 4x M3 brass standoffs, threaded insert | Hand-tight |
| 4 | Mount PFC board onto heatsink (rear half) | 4x M4 x 10 module mounting screws + Belleville washers; 4x M3 x 6 at corner standoffs | 0.9 N-m (module) / 0.3 N-m (corners) |
| 5 | Apply TIM pads to heatsink at DC-DC MOSFET locations | Pre-cut GP3000S pads, peel-and-place | — |
| 6 | Install DC-DC board corner standoffs | 4x M3 brass standoffs | Hand-tight |
| 7 | Mount DC-DC board onto heatsink (front half) | 4x M3 x 8 MOSFET screws + Belleville washers; 4x M3 x 6 at corner standoffs | 0.45 N-m |
| 8 | Install P2 DC bus bar (PFC -> DC-DC) | 4x M4 hex-flange bolts (2 per board) | 1.0 N-m |
| 9 | Mount AC-Entry board vertically at rear face | 4x aluminum L-brackets (2 top, 2 bottom), M3 x 6 screws; install edge-card guides | 0.3 N-m |
| 10 | Connect AC input cables from rear face blind-mate connector to AC-Entry board Zone P | Ring terminals, M6 stud nuts | 2.0 N-m |
| 11 | Install P1b bus bar (AC-Entry -> PFC) | 6x M4 hex-flange bolts (2 per phase, 3 phases) | 1.0 N-m |
| 12 | Connect S4' harness (PFC board -> AC-Entry relay drives) | Micro-Fit 3.0 4-pin, click-to-lock | — |
| 13 | Connect CAN_INT twisted pair (PFC board <-> DC-DC board) | Micro-Fit 3.0 or JST connectors at both ends | — |
| 14 | Connect 24V DC harness (P6) from cabinet backplane to PFC, DC-DC, and AC-Entry boards | Micro-Fit 3.0 2-pin x3, click-to-lock | — |
| 15 | Plug PFC PIM (MA330049) into PFC board card-edge socket | Samtec MECF-30-01-L-DV-WT, press-fit | — |
| 16 | Plug DC-DC PIM (MA330049) into DC-DC board card-edge socket | Samtec MECF-30-01-L-DV-WT, press-fit | — |
| 17 | Connect NTC harness (T1) to PFC PIM | JST PH connector | — |
| 18 | Install output bus bars (PFC Zone D contactor -> front face DC studs) | 2x M5 bolts (board side), M8 nuts (front face) | 1.5 N-m / 3.0 N-m |
| 19 | Route and secure all harnesses with tie-down points | Cable ties, every 50 mm | — |
| 20 | Final inspection: verify all fasteners torqued, harnesses seated, no loose hardware | Visual + torque check | — |

### 11.2 Disassembly for Board Replacement

**To replace the PFC board:**

1. Slide module out of cabinet slot
2. Unplug PFC PIM (MA330049) from card-edge socket
3. Disconnect S4' harness (Micro-Fit 3.0 4-pin)
4. Disconnect CAN_INT twisted pair (PFC end)
5. Disconnect T1 NTC harness
6. Disconnect 24V DC harness P6 (Micro-Fit 3.0 2-pin, release tab)
7. Remove P1b bus bar (6x M4 bolts — AC-Entry side)
8. Remove P2 bus bar (4x M4 bolts — 2 bolts on PFC side)
9. Disconnect output bus bar from Zone D contactor
10. Remove 4x module mounting screws and 4x corner standoff screws
11. Lift PFC board vertically off heatsink
12. Clean and replace thermal grease / TIM pads on heatsink
13. Install replacement board (reverse of above)

**To replace the DC-DC board:**

1. Slide module out of cabinet slot
2. Unplug DC-DC PIM (MA330049) from card-edge socket
3. Disconnect CAN_INT twisted pair (DC-DC end)
4. Disconnect 24V DC harness P6 (Micro-Fit 3.0 2-pin)
5. Remove P2 bus bar (2 bolts on DC-DC side)
6. Remove 4x MOSFET screws and 4x corner standoff screws
7. Lift DC-DC board vertically off heatsink
8. Clean and replace TIM pads
9. Install replacement board (reverse of above)

**To replace a PIM (MA330049):**

1. Slide module out of cabinet slot
2. Unplug PIM from card-edge socket (pull straight up) — no tools required
3. Insert replacement PIM into card-edge socket (press down until seated)
4. Slide module back into cabinet slot

Estimated PIM replacement time: < 3 minutes.

**To replace the AC-Entry board:**

1. Slide module out of cabinet slot
2. Disconnect S4' harness (Micro-Fit 3.0 4-pin, PFC board end)
3. Disconnect 24V DC harness P6 (Micro-Fit 3.0 2-pin)
4. Remove P1b bus bar (6x M4 bolts)
5. Disconnect AC input cables from Zone P (M6 stud nuts)
6. Remove 4x L-bracket screws and edge-card guides
7. Slide AC-Entry board out from rear face
8. Install replacement board (reverse of above)

Estimated field replacement time: < 15 minutes per board; PIM replacement < 3 minutes.

---

## 12. Cross-References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Design/PCB/00-Board Partitioning|00-Board Partitioning]] — Board dimensions, layer counts, connector pinout definitions, harness specifications (updated for 5-board architecture)
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] — Loss allocation per board, thermal derating curves, CFD simulation parameters
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Design/PCB/__init|07-PCB Layout]] — PCB-level thermal and mechanical constraints, keepout zones
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Design/PCB/AC-Entry/04-Thermal Layout|AC-Entry Thermal Layout]] — AC-Entry-02 vertical board layout, Zone P/A thermal budget
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Design/PCB/PFC/04-Thermal Layout|PFC Thermal Layout]] — PFC module pad placement, heatsink mounting hole pattern, TIM application area
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Design/PCB/DAB/04-Thermal Layout|DC-DC Thermal Layout]] — DC-DC MOSFET thermal interface, heatsink mounting
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/09-Protection and Safety]] — Fan failure detection logic, OTP thresholds, fault response matrix
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/08-Power-On Sequence and Inrush Management]] — Startup sequence, pre-charge contactor mechanical placement
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/04-SiC Device Thermal Parameters]] — Package thermal resistance data (Rth_jc, Rth_jb) for MSC080SMA120B and MSCSM120VR1M16CTPAG
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/Common/10-Mechanical Integration - Layout Options]] — Layout options analysis; Architecture A (open-frame cabinet module)
- [[13-Cabinet Backplane Design]] — Cabinet-level design: backplane, MCB, DIN-rail PSU, fan tray, slot interfaces
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/components/__init|Component Cost Summary]] — Per-module cost breakdown including single heatsink and module frame
- [[Components/05-Thermal and Mechanical]] — Heatsink and module frame component selection

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (ST/LLC topology) |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to Microchip SiC + DAB topology: updated PFC to module-based MSCSM120VR1M16CTPAG mounting, DAB 24-MOSFET heatsink layout, S2 connector expanded to 16-pin, controller updated to dsPIC33CH512MP506, dual-sided DC-DC board notes, updated thermal resistance budget with new part numbers, revised cross-references |
| 0.3 | 2026-02-23 | Manas Pradhan | Merged Power Entry + AC-DC -> AC-Entry: updated from 5 to 4 boards, revised layout diagram, board placement, airflow path, connector table, mounting summary, assembly/disassembly sequence, cross-references |
| 0.4 | 2026-02-24 | Manas Pradhan | Cooling redesign: dual separate heatsinks with air baffle, 6-fan push-pull cross-flow (4x80mm sidewall + 2 fin-channel), per-zone thermal management, updated panel layout, layout diagram, airflow path, heatsink spec, fan system, connector table (F1-F7), pressure drop budget, assembly sequence |
| 0.5 | 2026-02-24 | Manas Pradhan | Added cross-reference to Layout Options for enclosure dimensional conflict resolution |
| 0.6 | 2026-02-24 | Manas Pradhan | Major rewrite for 3U rack / single heatsink / 5-board architecture (Option A): AC-Entry-02 vertical behind front panel as air baffle, Controller piggyback on AC-Entry back face, single ~500×320 mm heatsink, PFC board split from AC-Entry, front-to-rear airflow with 2-3 rear exhaust fans, P1b bus bar returns, solid sidewalls (no cross-flow), single thermal zone fan control, 482x320x133.5 mm 3U enclosure, complete assembly/disassembly rewrite |
| 0.7 | 2026-02-24 | Manas Pradhan | Aux PSU elimination: removed AUX-PSU-02 board from heatsink, added Meanwell WDR-120-24 DIN-rail PSU. Updated layout diagrams, connector table (removed P4/P5, added P6 24V bus), assembly sequence, board mounting, fan power routing, EMC partitioning, and cross-references. |
| 0.8 | 2026-02-24 | Manas Pradhan | Panel layout reversal to industry-standard AC-rear/DC-front: AC input (J1), CAN (J5), Ethernet (J6) moved to rear panel; DC output (J2/J3/J4) and exhaust fans moved to front panel. Airflow reversed to rear-to-front. AC-Entry board and Controller now behind rear panel; DIN-Rail PSU near rear panel. DC-DC board on front half of heatsink, PFC on rear half. P3b output bus bar lengthened to ~250-300 mm (+~1.5 W loss, acceptable). S2 harness max 250 mm. Fan cables ~300 mm (SELV, acceptable). S1/S5 harnesses shorter (~100-150 mm, improvement). Added industry alignment rationale, stacking benefit callout, and P3b trade-off note. |
| 0.9 | 2026-02-26 | Manas Pradhan | Dual-PIM architecture: Controller board (CTRL-01) eliminated, replaced by 2x MA330049 PIMs on PFC and DC-DC boards via Samtec MECF card-edge sockets. Board designations updated (AC-ENTRY-03, PFC-02, DCDC-02). Harnesses S1, S2, S5 eliminated; S4 replaced by S4' (4-pin Micro-Fit 3.0, PFC->AC-Entry). Added CAN_INT twisted pair between boards. K7812MT fan buck relocated to PFC board (shorter fan cables). P6 reduced to 3 drops. J6 Ethernet eliminated. CAN connectors on both panels (J5 rear/PFC, J5b front/DAB). Updated all mounting, connector, assembly, disassembly, EMC, and serviceability sections. Added PIM replacement procedure (<3 min). |
| 1.0 | 2026-02-26 | Manas Pradhan | Architecture A (cabinet backplane) migration: 3U rack enclosure eliminated, replaced by open-frame sub-assembly for managed cabinet slot. AC-ENTRY-03 -> AC-ENTRY-04 (~247x130 mm). MCB moved to cabinet backplane. DIN-rail PSU moved to cabinet level. Module-level fans eliminated (cabinet fan tray). Front/rear panels -> front/rear face connector plates. Updated all sections: form factor, design philosophy, panel layout, top-down diagram, side profile, airflow path, fan system (now cooling interface), assembly/disassembly, EMC, connectors, cross-references. Added references to [[13-Cabinet Backplane Design]]. |
| 1.1 | 2026-03-12 | Manas Pradhan | Polymorphic terminology cleanup. |
| **2.0** | **2026-04-22** | **Manas Pradhan** | **Rev 1.0 DAB migration: module envelope grows ~440×320×120 → ~480×340×120 mm (+2 kg, ~12–14 kg). Heatsink ~400×280 → ~500×320 mm. DC-DC board renamed DCDC-01 → DCDC-02, footprint grows to ~460×300 mm (3 leg pockets, ~150×300 mm each). PIM sockets retired — dsPIC33AK + 4× dsPIC33CK placed directly on-PCB. Controller board hosts DC-DC supervisor dsPIC33CK. Heatsink has 3 per-leg thermal pockets arranged parallel-flow. Temperature sensing expanded to 4 NTCs (PFC + 3 per-leg). Rev 0.9 PFC dsPIC33AK migration note merged here.** |
| **2.1** | **2026-04-22** | **Manas Pradhan** | Rev 1.1 primary-aux retirement: no primary-side MCU per leg. §1 overview and §1.3 philosophy (item 4) updated — each leg's primary-side island now carries only SiC gate drivers + UCC28600D 12 V bias. Heatsink layout, pockets, and thermal sensing unchanged. |
