---
tags: [PDU, mechanical, enclosure, thermal, heatsink]
created: 2026-02-22
updated: 2026-02-23
status: draft
aliases: [Mechanical Integration, Enclosure Design]
---

# 10 — Mechanical Integration

## 1. Overview

This document defines the mechanical integration of the 30 kW PDU module, covering how four PCBs (AC-Entry, DC-DC, Controller, Aux PSU), the shared heatsink assembly, fan system, bus bars, signal harnesses, and external connectors are packaged into a single hot-swappable enclosure. The design accommodates the Microchip SiC module-based PFC (MSCSM120VR1M16CTPAG) and DAB DC-DC topology using discrete MSC080SMA120B MOSFETs. The AC-Entry board (AC-ENTRY-01) merges the former Power Entry and AC-DC boards into a single 300×180 mm PCB.

### 1.1 Scope

The mechanical design addresses:

- **Enclosure** — sheet metal housing with EMC shielding, rack-mount interface, and serviceability features
- **Heatsink** — forced-air cooled extrusion shared between the AC-DC and DC-DC power boards
- **Fan system** — axial fans with PWM speed control and dust filtration
- **Bus bars** — laminated DC bus interconnect and high-current output bars
- **Board mounting** — standoffs, heatsink attachment, vibration resistance
- **Connectors** — all external and internal electrical interfaces
- **Airflow path** — dual-zone cross-flow forced convection through heatsink fins

### 1.2 Form Factor

| Parameter | Value |
|-----------|-------|
| Dimensions (W x D x H) | 455 x 300 x 94 mm |
| Rack format | 3U x half-rack width (or 2U full-width variant) |
| Weight target | < 17 kg |
| Module stacking | 5 modules per 150 kW rack via CAN bus |
| Insertion method | Slide-rail hot-swap, blind-mate DC output |

### 1.3 Design Philosophy

1. **Serviceability** — each board is independently replaceable without removing the heatsink or other boards. Signal harnesses use latching connectors for tool-free disconnect.
2. **Thermal performance** — direct MOSFET-to-heatsink mounting with low-resistance TIM; heatsink sized for full 30 kW at 45 C ambient without derating. The module-based PFC (MSCSM120VR1M16CTPAG) simplifies AC-DC heatsink mounting with its integrated baseplate.
3. **EMC shielding** — continuous conductive contact at all panel joints; filtered cable entries; internal partitioning between power and control sections.
4. **Manufacturability** — sheet metal enclosure uses standard bend radii and hardware; heatsink is a single extrusion cut to length.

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
> Provides good strength-to-weight ratio (yield 276 MPa), machinability, and corrosion resistance. 1.2 mm sheet keeps weight under budget while providing adequate stiffness for rack-mount loads.

### 2.2 IP Rating

- **IP20 (baseline):** Top and bottom panels include ventilation slots for direct airflow. Suitable for indoor cabinet installations where the outer enclosure provides weather protection.
- **IP54 (option):** All ventilation sealed; cooling via air-to-air heat exchanger or sealed recirculating loop. Adds ~2 kg and ~15% thermal derating.

### 2.3 Panel Layout

**Front panel (455 x 94 mm):**
- AC input connector (3-phase + N + PE), left side
- CAN bus port (DB-9 or M12), center
- Ethernet port (RJ45, shielded), center
- Status LEDs (Power, Fault, CAN Activity), right of center
- Extraction handle with latch mechanism, right side

**Left sidewall panel (300 x 94 mm):**
- 2 x 80 mm fan cutouts (push intake), upper and lower positions, with removable dust filter frames
- Wire pass-through grommet for fan power/tach cables

**Right sidewall panel (300 x 94 mm):**
- 2 x 80 mm fan cutouts (pull exhaust), upper and lower positions, with finger guards
- Wire pass-through grommet for fan power/tach cables

**Rear panel (455 x 94 mm):**
- DC output studs (M8, + / - / PE), center
- 1 x fin-channel fan mounting bracket (40-60 mm), one per heatsink extrusion end
- PE bonding stud (M6), bottom corner

**Front panel — fin-channel fan access:**
- 1 x fin-channel fan mounting bracket (40-60 mm), one per heatsink extrusion intake end, with mesh screen

**Top panel (455 x 300 mm):**
- Ventilation slots (IP20): 3 mm wide x 30 mm long, staggered pattern, >=40% open area over heatsink region
- Removable cover secured by 4x M3 captive screws (for board access)

**Bottom panel (455 x 300 mm):**
- Intake ventilation slots (IP20), same pattern as top
- Rack slide rail mounting points, 4x M4 tapped holes per side

### 2.4 Rack Slide Rails

- Type: Telescoping ball-bearing slides, 300 mm travel
- Load rating: >=25 kg per pair (provides margin for 17 kg module)
- Hot-swap: module slides out for service; blind-mate DC connector at rear engages automatically on insertion
- Latch: front panel latch locks module in operating position; lever releases for extraction
- Guide pins: 2x tapered guide pins on rear panel align module to backplane before electrical contact

---

## 3. Internal Layout and Board Arrangement

### 3.1 Top-Down Layout Diagram

```
+-------------------------------------------------------------+
| FRONT PANEL  [AC IN]  [CAN] [ETH] [LEDs]  [HANDLE/LATCH]    |
| [fin fan PFC]                               [fin fan DAB]   |
+-------------------------------------------------------------+
|                                                             |
|  +-------------------------------+  +----------------------+|
|  |                               |  |                      ||
| ►|   AC-Entry Board              |  |     DC-DC Board      ||◄
| ►|   AC-ENTRY-01                 |P2|     250 x 180 mm     ||◄
|  |   300 x 180 mm                |<>|                      ||
|  |                               |bb| [Pri] [Xfmr] [Sec]   ||
L  | [NTC][EMI][PFC][Caps][EV200]  |  |                      ||  R
E  |                               |  +----------+-----------+|  I
F  +---------- PFC ZONE ----------+             |             |  G
T  ┄┄┄┄┄┄┄┄┄ AIR BAFFLE (1mm Al) ┄┄┄┄┄┄┄┄┄┄┄┄┄┄               |  H
   +---------- DAB ZONE ----------+             |             |  T
W  |                               |            |
A  |       +-----+------+  +------------+    output bus bar   |  W
L  |       |  Aux PSU   |  | Controller |    to rear panel    |  A
L  |       |  100 x 80  |  | 120 x 100  |       v             |  L
   |       +------------+  +------------+  [DC OUT STUDS]     |  L
| ►|                                                          |◄
| ►|  ◄── CROSS-FLOW (sidewall push/pull, 300 mm path) ──►    |◄
|  |                                                          |
+-------------------------------------------------------------+
| REAR PANEL      [DC+] [DC-] [PE]                            |
+-------------------------------------------------------------+

► = 80mm sidewall fan (push on left, pull on right)
  Upper pair: PFC zone    Lower pair: DAB zone
```

> [!note] AC-Entry Board Size
> The AC-Entry board (300×180 mm) is larger than the former AC-DC board (250×180 mm) due to the merged Zone P (Power Entry) and Zone D (DC Output/Contactor). It fits within the 455 mm enclosure width: 300 mm (AC-Entry) + 250 mm (DC-DC) ≤ 455 mm with P2 bus bar overlap at the board junction.

### 3.2 Side Profile (Cross-Section)

```
          <--- 300 mm (depth) --->
    +-----------------------------+ --
    |  TOP COVER (removable)      |  |
    +-----------------------------+  |
    |  PCB components (top side)  |  |
    |  - - - - PCB - - - - - - - |  | 94 mm
    |  MOSFET tabs (bottom side)  |  |
    |  === TIM (0.25 mm) ======= |  |
    |  ### HEATSINK BASE (8mm) ## |  |
    |  ||| FINS (35 mm) |||||||| |  |
    +-----------------------------+  |
    |  BASEPLATE                  |  |
    +-----------------------------+ --
```

> [!note] DC-DC board dual-sided population
> The DAB topology requires active switches on both primary and secondary sides. The DC-DC board has components on both sides: primary H-bridge MOSFETs on the bottom (heatsink-facing) side and secondary H-bridge MOSFETs plus output filter components on the top side. The side profile must accommodate component height clearance on the top side (~15 mm) between the PCB top surface and the enclosure top cover.

### 3.3 Board Placement Rules

| Rule | Specification |
|------|---------------|
| AC-Entry board position | Left side, spanning from AC input connector to bus bar junction (300 mm) |
| DC-DC board position | Right side, adjacent to DC output studs (250 mm) |
| Controller board position | Bottom-center, below power boards, shielded from power stage EMI |
| Aux PSU position | Bottom-left, between AC-DC and controller, close to gate drive outputs |
| Board-to-board clearance | >= 10 mm vertical, >= 5 mm horizontal (airflow channels) |
| Signal harness routing | Along enclosure side walls, physically separated >= 15 mm from bus bars |
| Creepage (AC-DC to enclosure) | >= 8 mm (per IEC 62109-1 for 530 VAC working voltage) |
| Creepage (DC bus to enclosure) | >= 10 mm (920 VDC bus) |

### 3.4 Airflow Path

The airflow uses a **dual-zone cross-flow** architecture with an air baffle separating PFC and DAB zones. Each zone is independently cooled by fresh ambient air:

**PFC Zone (upper, AC-Entry board area):**
1. **Cross-flow intake** — fresh ambient air enters through left sidewall (2 x 80 mm push fans, with dust filter)
2. **PFC heatsink** — air flows across heatsink fins (300 mm path), absorbing PFC module heat (363 W)
3. **Cross-flow exhaust** — warm air exits through right sidewall (2 x 80 mm pull fans)
4. **Fin-channel supplemental** — 1 small fan at heatsink intake end forces air longitudinally through fin channels (455 mm path)

**DAB Zone (lower, DC-DC board area):**
1. **Cross-flow intake** — fresh ambient air enters through left sidewall (2 x 80 mm push fans, with dust filter)
2. **DAB heatsink** — air flows across heatsink fins (300 mm path), absorbing DAB MOSFET and magnetics heat (691 W)
3. **Cross-flow exhaust** — warm air exits through right sidewall (2 x 80 mm pull fans)
4. **Fin-channel supplemental** — 1 small fan at heatsink intake end forces air longitudinally through fin channels (455 mm path)

**Air baffle:** 1 mm aluminum sheet (~280 x 94 mm), mounted between PFC and DAB heatsink zones, preventing warm air from one zone from entering the other.

> [!warning] DAB secondary-side thermal consideration
> Unlike the LLC topology where the secondary uses passive diodes, the DAB secondary has active SiC MOSFETs generating switching and conduction losses. Total DC-DC losses remain similar (per [[04-Thermal Budget]]), but heat is distributed differently: more loss on the secondary side and less on the primary side compared to LLC. Top-side cooling of secondary MOSFETs requires adequate clearance and possibly a secondary heatsink bar or thermal pad to the enclosure top cover.

> [!tip] Cross-flow advantage
> Each zone receives fresh ambient air at 55 deg C worst case — there is no series pre-heating between stages. This eliminates the +5.3 deg C pre-heating penalty of the former front-to-rear series-flow design, reducing the DAB worst-case Tj from 113 deg C to 107 deg C.

---

## 4. Heatsink Design

### 4.1 Heatsink Geometry

Two separate heatsink extrusions are used — one per thermal zone:

**PFC Heatsink:**

| Parameter | Value |
|-----------|-------|
| Type | Extruded aluminum |
| Material | 6063-T5 (k = 201 W/m-K) |
| Length | ~150 mm |
| Width | 280 mm |
| Base thickness | 8 mm |
| Fin height | 40 mm |
| Fin thickness | 1.5 mm |
| Fin pitch | 6.0 mm (center-to-center) |
| Number of fins | ~20 |
| Heat load | 363 W |
| Rth_sa (at 3 m/s) | 0.12 deg C/W |
| Mass | ~1.2 kg |

**DAB Heatsink:**

| Parameter | Value |
|-----------|-------|
| Type | Extruded aluminum |
| Material | 6063-T5 (k = 201 W/m-K) |
| Length | ~280 mm |
| Width | 280 mm |
| Base thickness | 8 mm |
| Fin height | 40 mm |
| Fin thickness | 1.5 mm |
| Fin pitch | 6.0 mm (center-to-center) |
| Number of fins | ~50 |
| Heat load | 691 W |
| Rth_sa (at 3 m/s) | 0.05 deg C/W |
| Mass | ~2.2 kg |

**Air Baffle:**

| Parameter | Value |
|-----------|-------|
| Material | Aluminum 6061-T6, 1 mm sheet |
| Dimensions | ~280 x 94 mm |
| Purpose | Thermal isolation between PFC and DAB zones |
| Mounting | Press-fit or screwed to enclosure sidewalls between heatsinks |
| Seal | Compressible silicone gasket strip along heatsink contact edges |

> [!note] DAB heatsink mounting area
> The DAB topology uses 24 discrete MOSFETs (12 primary + 12 secondary) compared to the LLC's 15 devices (6 primary + 9 secondary diodes). The DC-DC heatsink zone requires more mounting area for the 12 primary-side MOSFETs. The 12 secondary-side MOSFETs are on the PCB top side and do not mount directly to the main heatsink — they are cooled via thermal vias and/or a top-side heatsink bar. The PFC side is simplified: the MSCSM120VR1M16CTPAG module has an integrated baseplate (~40 x 60 mm) that bolts directly to the heatsink with 4 mounting holes, replacing 18 discrete PFC MOSFETs.

### 4.2 Heatsink Configuration — Dual Separate Heatsinks (selected)

The dual-heatsink design is selected as the baseline to support the independent cross-flow cooling architecture:

- Two extrusions (PFC: 150 mm, DAB: 280 mm) separated by an air baffle
- Each board has its own thermally independent heatsink and dedicated fan group
- **Advantages:**
  - Eliminates series-flow pre-heating (+5.3 deg C penalty removed)
  - Independent thermal management per zone
  - Easier single-board replacement
  - Lower worst-case DAB Tj (107 deg C vs 113 deg C with series flow)
- **Disadvantage:** No thermal cross-coupling benefit between zones; ~$5 added cost for air baffle

> [!note] Why dual heatsinks over single
> The former single-heatsink design (Option A) provided ~5 deg C thermal spreading benefit but imposed a +5.3 deg C pre-heating penalty on the downstream DAB stage. The dual-heatsink cross-flow design provides a net 6 deg C improvement at the DAB MOSFET junction, which is the system's thermal bottleneck.

### 4.3 Thermal Interface Material (TIM)

| Property | Specification |
|----------|---------------|
| Material | Bergquist Gap Pad GP3000S30 (or equivalent) |
| Thermal conductivity | 3.0 W/m-K |
| Thickness | 0.25 mm (compressed) |
| Compressive force | 50-100 psi at rated thickness |
| Operating temperature | -40 C to +200 C |
| Dielectric breakdown | 10 kV/mm (2.5 kV at 0.25 mm) |

Alternative: Shin-Etsu MicroSi TC-30AG thermal grease (4.3 W/m-K) for lower Rth_cs but requires careful dispensing control during assembly.

### 4.4 Thermal Resistance Budget

**DC-DC stage — per DAB MOSFET (MSC080SMA120B in TO-247-4):**

| Thermal Path | Symbol | Value (C/W) | Notes |
|--------------|--------|-------------|-------|
| Junction to case | Rth_jc | 0.53 | MSC080SMA120B datasheet maximum |
| Case to heatsink | Rth_cs | 0.12 | GP3000S, 0.25 mm, 1.3 cm2 contact |
| Heatsink to ambient | Rth_sa | 0.35 | Forced air 2.5 m/s, per device footprint |
| **Junction to ambient** | **Rth_ja** | **1.00** | **Total** |

**AC-DC stage — PFC module (MSCSM120VR1M16CTPAG):**

| Thermal Path | Symbol | Value (C/W) | Notes |
|--------------|--------|-------------|-------|
| Junction to case | Rth_jc | 0.35 | Module datasheet (per switch position) |
| Case to heatsink | Rth_cs | 0.08 | Module baseplate, direct bolt, thermal grease |
| Heatsink to ambient | Rth_sa | 0.25 | Forced air 2.5 m/s, larger module footprint |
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

> [!warning] Torque control is critical
> Under-torquing increases Rth_cs and risks thermal runaway. Over-torquing can crack the ceramic substrate in insulated packages or deform the PCB. Use a calibrated torque screwdriver during assembly.

---

## 5. Fan System

### 5.1 Fan Configuration

The design uses 6 fans in two groups, providing independent per-zone cooling:

| Group | Qty | Size | Location | Role | Zone |
|-------|-----|------|----------|------|------|
| Sidewall fans | 4 | 80 x 80 x 25 mm, 12 V PWM | Left wall (2 push), Right wall (2 pull) | Cross-flow through enclosure (300 mm path) | 2 PFC + 2 DAB |
| Fin-channel fans | 2 | 40 x 40 x 20 mm or 60 x 60 x 25 mm, 12 V PWM | Intake end of each heatsink extrusion | Force air through fin channels (455 mm path) | 1 PFC + 1 DAB |
| **Total** | **6** | | | | |

| Parameter | Sidewall Fans | Fin-Channel Fans |
|-----------|--------------|-----------------|
| Voltage | 12 VDC | 12 VDC |
| Speed control | PWM, 25 kHz, duty range 20-100% | PWM, 25 kHz, duty range 20-100% |
| Tachometer output | Open-drain pulse, 2 pulses/revolution | Open-drain pulse, 2 pulses/revolution |
| Bearing type | Dual ball bearing (>=70,000 hours at 60 C) | Ball bearing (>=50,000 hours at 60 C) |
| Current per fan | ~0.6 A | ~0.3 A |

### 5.2 Fan Candidates

**80 mm sidewall fans:**

| Model | Size | Max CFM | Max Pressure | Noise (max) | Current | MTBF |
|-------|------|---------|-------------|-------------|---------|------|
| Sanyo Denki 9GA0812P4G01 | 80x25 mm | 67.9 CFM | 11.2 mm H2O | 52 dBA | 0.58 A | 70k hr |
| Delta FFB0812EH | 80x25 mm | 57.2 CFM | 9.1 mm H2O | 50 dBA | 0.51 A | 70k hr |
| Sunon MF80252V1-1000U-A99 | 80x25 mm | 62.0 CFM | 8.5 mm H2O | 45 dBA | 0.42 A | 70k hr |
| NMB 3115RL-04W-B86 | 80x25 mm | 55.0 CFM | 7.8 mm H2O | 43 dBA | 0.65 A | 100k hr |

**40-60 mm fin-channel fans:**

| Model | Size | Max CFM | Max Pressure | Noise (max) | Current | MTBF |
|-------|------|---------|-------------|-------------|---------|------|
| Delta AFB0412HHB | 40x15 mm | 10.3 CFM | 6.1 mm H2O | 30 dBA | 0.15 A | 50k hr |
| Sunon MF40201V1-1000U-A99 | 40x20 mm | 12.5 CFM | 7.5 mm H2O | 33 dBA | 0.20 A | 50k hr |
| Delta AFB0612EH | 60x25 mm | 23.5 CFM | 10.5 mm H2O | 42 dBA | 0.30 A | 70k hr |
| Sunon MF60251V1-1000U-A99 | 60x25 mm | 21.7 CFM | 8.2 mm H2O | 38 dBA | 0.25 A | 50k hr |

> [!tip] Fan selection
> **Sidewall:** Sanyo Denki 9GA0812P4G01 is the baseline — high static pressure (11.2 mm H2O) provides margin. **Fin-channel:** 60 mm preferred if space permits (23 CFM vs 12 CFM); fall back to 40 mm if heatsink extrusion cross-section is too small. Final selection depends on heatsink fin channel geometry.

### 5.3 Noise Budget

| Condition | Fan Duty | Fans Active | Noise |
|-----------|----------|-------------|-------|
| Standby | Off | 0 | 0 dBA |
| Light load (< 15 kW, T_amb <= 35 C) | 30% | 6 | < 35 dBA |
| Half load (15 kW, T_amb <= 45 C) | 50% | 6 | < 45 dBA |
| Full load (30 kW, T_amb <= 45 C) | 70% | 6 | < 52 dBA |
| Full load, high ambient (30 kW, T_amb = 55 C) | 100% | 6 | ~59 dBA |
| Emergency derating | 100% | 6 | ~59 dBA |

Combined noise at 100%: 4 x 52 dBA + 2 x 42 dBA = ~59 dBA (within 65 dBA spec, 6 dBA margin).

### 5.4 Fan Speed Control Algorithm

The controller board (dsPIC33CH512MP506) reads heatsink temperature via NTC thermistors (one per zone, bonded to heatsink base) and applies per-zone piecewise-linear fan curves:

**PFC Zone (2 sidewall + 1 fin-channel fan):**
```
PFC Heatsink Temp (C)   PFC Fan PWM Duty (%)
---------------------   --------------------
      <= 40                    20  (minimum)
       50                      40
       60                      60
       70                      80
      >= 75                   100
      >= 90              FAULT -> OTP shutdown
```

**DAB Zone (2 sidewall + 1 fin-channel fan):**
```
DAB Heatsink Temp (C)   DAB Fan PWM Duty (%)
---------------------   --------------------
      <= 40                    20  (minimum)
       50                      40
       60                      60
       70                      80
      >= 75                   100
      >= 90              FAULT -> OTP shutdown
```

Fan tachometer feedback is monitored continuously on all 6 fans. Fan-fail detection:
- **Single sidewall fan loss in a zone:** increase remaining fans to 100%, derate to 80% power
- **Single fin-channel fan loss:** derate to 90% power (cross-flow fans provide adequate cooling alone)
- **2+ fans lost in same zone:** derate to 50% power
- **All fans in a zone lost:** immediate OTP shutdown

### 5.5 Fan Mounting

**Sidewall fans (4 x 80 mm):**
- Mounted in cutouts on left and right enclosure sidewall panels
- 4x M4 screws per fan with silicone rubber grommets at each mounting point
- Grommets decouple fan vibration from the enclosure, reducing structure-borne noise by ~5 dBA
- Left-wall fans face inward (push), right-wall fans face inward (pull)

**Fin-channel fans (2 x 40-60 mm):**
- Mounted in L-brackets at the intake end of each heatsink extrusion
- L-bracket: 1.2 mm aluminum, screwed to heatsink end face with 2x M3 screws
- Fan outlet aligned with heatsink fin channels for direct longitudinal airflow

Wire routing: fan power cables routed along the enclosure side wall to the Aux PSU board. PWM and tachometer signal cables routed to Controller board via F7 harness.

### 5.6 Dust Filter and Intake Screens

**Left sidewall intake (primary):**
- Location: behind left-wall push fans
- Media: polyester mesh, 45 PPI (pores per inch), ~80% open area
- Frame: snap-in plastic frame over fan cutout, tool-free removal for cleaning
- Replacement interval: every 6 months (or as indicated by pressure differential)
- Pressure drop (clean): < 0.5 mm H2O
- Pressure drop (dirty, replacement threshold): 2.0 mm H2O

**Fin-channel fan intakes:**
- Mesh screens (stainless steel, 20 mesh) over fin-channel fan brackets
- Protects against debris entering heatsink fin channels
- Pressure drop: < 0.3 mm H2O

---

## 6. Bus Bar Design

### 6.1 P2 DC Bus Bar (AC-DC -> DC-DC)

The P2 bus bar carries the full DC bus current (~35 A at 30 kW, 920 VDC) between the AC-Entry board output capacitors (Zone C) and the DC-DC board primary input.

| Parameter | Specification |
|-----------|---------------|
| Type | Laminated bus bar pair (DC_BUS+ / DC_BUS-) |
| Material | Electrolytic copper, C11000, tin-plated (3-5 um) |
| Conductor thickness | 2.0 mm per layer |
| Conductor width | 25 mm |
| Insulation | Kapton HN polyimide film, 0.2 mm (rated 7 kV/mm) |
| Total stack height | 2.0 + 0.2 + 2.0 = 4.2 mm |
| Length | 65 mm (center-to-center, board gap) |
| DC resistance | < 0.15 mR |
| Inductance | <= 3 nH (laminated pair, < 5 nH target) |
| Current rating | 40 A continuous (< 20 C rise in still air) |
| Voltage rating | 1000 VDC (working), 2500 VDC (hipot test) |
| Mounting | M4 hex-flange bolts, 2 per end |
| Torque | 1.0-1.2 N-m |

```
CROSS-SECTION (P2 BUS BAR):

    +------------------------+
    |  DC_BUS+ (Cu, 2 mm)   |  <- bolts to AC-Entry board pad
    +========================+
    |  Kapton (0.2 mm)       |  <- dielectric insulation
    +========================+
    |  DC_BUS- (Cu, 2 mm)   |  <- bolts to AC-Entry board pad
    +------------------------+
    <-------- 25 mm -------->
```

> [!warning] Laminated bus bar parasitic inductance
> The low inductance of the laminated bus bar is critical to limiting voltage overshoot during MOSFET switching on the DC-DC primary side. If the bus bar inductance exceeds 5 nH, the voltage spike at turn-off (with 35 A, 50 ns di/dt) reaches V_spike = L x di/dt = 5 nH x 700 A/us = 3.5 V — manageable, but larger inductance values compound with PCB trace inductance and can cause ringing above the 1200 V device rating.

### 6.2 Output Bus Bar (DC-DC -> Rear Panel)

| Parameter | Specification |
|-----------|---------------|
| Rating | 100 A continuous |
| Material | Copper, C11000, tin-plated |
| Thickness | 3.0 mm |
| Width | 30 mm |
| Length | ~100 mm (DC-DC board edge to rear panel studs) |
| DC resistance | < 0.10 mR |
| Current density | < 3.3 A/mm2 (< 25 C rise) |
| Insulation | Kapton sleeve or heat-shrink, rated 1000 VDC |
| Mounting (board side) | M5 bolts to PCB bus bar pads, 1.5 N-m |
| Mounting (panel side) | M8 studs through rear panel, insulating bushings |

Two bars are required: DC_OUT+ and DC_OUT-. A third PE bar or braid bonds the DC output ground reference to the enclosure PE stud.

### 6.3 AC Input Interconnect

| Parameter | Specification |
|-----------|---------------|
| Type | Individual wires or flat bus bars, 3 phases + neutral + PE |
| Wire gauge (if wired) | 10 AWG (5.26 mm2) minimum per phase, silicone insulated, rated 600 V |
| Bus bar option | 1.5 mm copper, 15 mm wide per phase, insulated |
| Length | ~200 mm (front panel connector to AC-Entry board edge) |
| Termination (panel side) | Ring terminals or direct bolted to input connector studs |
| Termination (board side) | Soldered or bolted to PCB input pads |

---

## 7. Connector Specifications

### 7.1 External Connectors

| ID | Connector | Type | Rating | Location | Mating Cycles |
|----|-----------|------|--------|----------|---------------|
| J1 | AC Input (L1/L2/L3/N/PE) | Phoenix COMBICON GMSTBA 2.5/5-ST or M6 studs | 530 VAC, 60 A | Front panel | 100+ (studs) |
| J2 | DC Output (+) | M8 stud, flanged, insulated bushing | 1000 VDC, 100 A | Rear panel | 500 (blind-mate option) |
| J3 | DC Output (-) | M8 stud, flanged, insulated bushing | 1000 VDC, 100 A | Rear panel | 500 |
| J4 | PE Output | M6 stud, direct bonded to enclosure | — | Rear panel | — |
| J5 | CAN Bus | DB-9 male (CANopen pinout) or M12-A 5-pin | 1 Mbps, 5 VDC | Front panel | 500 |
| J6 | Ethernet (OCPP) | RJ45, shielded, Cat5e | 100 Mbps | Front panel | 750 |

### 7.2 Internal Connectors (Board-to-Board)

| ID | Connector | Mating Pair | Rating | From -> To |
|----|-----------|-------------|--------|-----------|
| P2 | Bus bar (bolted) | M4 bolted pads | 920 VDC, 40 A | AC-Entry -> DC-DC |
| P4 | Molex Micro-Fit 3.0, 8-pin (43025-0800) | 43020-0801 | 18 VDC, 0.5 A/pin | Aux PSU -> AC-Entry & DC-DC gate drives |
| P5 | Molex Micro-Fit 3.0, 4-pin (43025-0400) | 43020-0401 | 5 VDC, 1 A/pin | Aux PSU -> Controller board |
| S1 | Molex Pico-Lock 12-pin (504050-1200) | 504051-1201 | 3.3 V signal, 50 mA | Controller -> AC-Entry (PFC PWM, ADC, fault) |
| S2 | Molex Pico-Lock 16-pin (504050-1600) | 504051-1601 | 3.3 V signal, 50 mA | Controller -> DC-DC (DAB PWM, ADC, fault) |
| F1 | JST PH 2-pin (B2B-PH-K-S) | PHR-2 | 12 VDC, 0.6 A | Aux PSU -> Sidewall fan 1 power (PFC push) |
| F2 | JST PH 2-pin (B2B-PH-K-S) | PHR-2 | 12 VDC, 0.6 A | Aux PSU -> Sidewall fan 2 power (PFC pull) |
| F3 | JST PH 2-pin (B2B-PH-K-S) | PHR-2 | 12 VDC, 0.6 A | Aux PSU -> Sidewall fan 3 power (DAB push) |
| F4 | JST PH 2-pin (B2B-PH-K-S) | PHR-2 | 12 VDC, 0.6 A | Aux PSU -> Sidewall fan 4 power (DAB pull) |
| F5 | JST PH 2-pin (B2B-PH-K-S) | PHR-2 | 12 VDC, 0.3 A | Aux PSU -> Fin-channel fan 1 power (PFC) |
| F6 | JST PH 2-pin (B2B-PH-K-S) | PHR-2 | 12 VDC, 0.3 A | Aux PSU -> Fin-channel fan 2 power (DAB) |
| F7 | JST PH 10-pin (B10B-PH-K-S) | PHR-10 | 5 V signal | Controller -> 6-fan tach (6 inputs) + PWM (2 zone outputs) |
| T1 | JST PH 2-pin | PHR-2 | NTC signal | PFC heatsink NTC -> Controller ADC |
| T2 | JST PH 2-pin | PHR-2 | NTC signal | DAB heatsink NTC -> Controller ADC |

> [!note] S2 connector expanded for DAB
> The S2 harness was upgraded from 10-pin to 16-pin to accommodate the additional PWM signals required by the DAB topology. The DAB primary and secondary H-bridges each require 4 gate drive signals (8 total for the DC-DC stage), compared to 4 for the LLC half-bridge + resonant stage. The extra pins also carry the secondary-side current sense and desaturation fault signals from the active secondary MOSFETs. The dsPIC33CH512MP506 provides sufficient high-resolution PWM outputs from its secondary core to drive all 8 DAB gate signals.

### 7.3 Connector Placement Rules

- High-voltage connectors (P2, J1, J2, J3): minimum 10 mm creepage to enclosure and to any signal connector
- Signal harnesses (S1, S2, F3, T1, T2): routed in a dedicated channel along the enclosure side wall, separated >= 15 mm from any power conductor
- Power harnesses (P4, P5): routed between Aux PSU and power boards, twisted pair where possible to reduce EMI
- All connectors must be keyed or polarized to prevent mis-mating
- Locking/latching connectors required for all harnesses subject to vibration (Micro-Fit 3.0 and Pico-Lock both have latches)

---

## 8. Board Mounting and Standoffs

### 8.1 Mounting Summary

| Board | Mount Surface | Standoff Height | Standoff Type | Fastener | Count |
|-------|--------------|-----------------|---------------|----------|-------|
| AC-Entry | Heatsink | 0 mm (direct via module screws) + 8 mm corner standoffs | Brass, M3/M4, nickel-plated | M4 x 10 module screws + M3 x 6 corner | 4 module mounting + 6 corner (300 mm board) |
| DC-DC | Heatsink | 0 mm (direct via MOSFET screws) + 8 mm corner standoffs | Brass, M3, nickel-plated | M3 x 8 pan-head + Belleville | 12 primary MOSFET + 4 corner |
| Controller | Enclosure floor | 8 mm | Nylon, M3 (isolated from chassis ground) | M3 x 6 nylon screw | 4 corner |
| Aux PSU | Enclosure floor | 6 mm | Brass, M3, nickel-plated | M3 x 6 pan-head | 4 corner |

> [!note] AC-Entry module mounting
> The MSCSM120VR1M16CTPAG PFC module has an integrated baseplate with 4 factory-provided M4 mounting holes. This simplifies the AC-Entry board mounting in Zone B: instead of 18 individual MOSFET screws, the module bolts down with 4 screws through the PCB into the heatsink. The module's baseplate provides uniform thermal contact without individual TIM pad placement for each device. The AC-Entry board (300×180 mm) requires 6 corner standoffs instead of 4 due to its larger footprint.

> [!note] DC-DC board high MOSFET count
> The DAB topology uses 24 discrete MOSFETs (12 primary + 12 secondary). Only the 12 primary-side MOSFETs (bottom side) mount directly to the heatsink via M3 screws. The 12 secondary-side MOSFETs are on the top side of the PCB and are cooled via thermal vias and an optional top-side heatsink bar. For designs where individual MOSFET screw mounting of 12 devices is impractical, consider daughter card sub-assemblies for each H-bridge leg (3 MOSFETs per daughter card, 4 daughter cards total on the primary side).

> [!note] Controller board isolation
> The Controller board uses nylon standoffs to prevent ground loops between the digital ground plane and the chassis/power ground. A single-point chassis connection is made via a dedicated grounding pad on the Controller PCB, bonded to the enclosure with a short braid.

### 8.2 Standoff Details

**Brass standoffs (power boards and Aux PSU):**

| Dimension | Value |
|-----------|-------|
| Thread | M3 x 0.5, female-female |
| Length | 6 mm (Aux PSU) or 8 mm (power boards) |
| Material | CDA 360 brass, nickel-plated |
| Hex width | 5.5 mm across flats |
| Mounting to heatsink/chassis | M3 x 5 mm flat-head screw from below |

**Nylon standoffs (Controller board):**

| Dimension | Value |
|-----------|-------|
| Thread | M3 x 0.5, female-female |
| Length | 8 mm |
| Material | Nylon 6/6, UL94 V-2 rated |
| Hex width | 5.5 mm across flats |
| Temperature rating | -40 C to +85 C |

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

---

## 9. Thermal Derating and Airflow Validation

### 9.1 CFD Simulation Targets

| Parameter | Target | Limit |
|-----------|--------|-------|
| Max heatsink surface temp (at hottest MOSFET) | < 85 C at 55 C ambient, full load | 95 C absolute max |
| Max MOSFET junction temp | < 150 C | 175 C (device rating) |
| Max transformer hotspot | < 130 C | 155 C (Class F insulation) |
| Max DC bus capacitor temp | < 85 C | 105 C (rated life) |
| Airflow velocity over fins | >= 2.0 m/s | 1.5 m/s minimum |
| Total enclosure pressure drop | < 10 mm H2O | 12 mm H2O (fan stall margin) |
| Air temperature rise (inlet to outlet) | < 25 C | 30 C |

### 9.2 Thermal Derating Table

| Ambient Temp (C) | Max Output Power (kW) | % of Rated | Fan Speed (%) | Heatsink Temp (C) | T_j Estimate (C) |
|---|---|---|---|---|---|
| <= 35 | 30.0 | 100% | 30-50 | <= 60 | <= 100 |
| 40 | 30.0 | 100% | 50-60 | <= 70 | <= 110 |
| 45 | 30.0 | 100% | 60-80 | <= 80 | <= 120 |
| 50 | 25.0 | 83% | 80-90 | <= 82 | <= 130 |
| 55 | 20.0 | 67% | 100 | <= 85 | <= 140 |
| 60 | 15.0 | 50% | 100 | <= 85 | <= 140 |
| 65 | 0 (shutdown) | 0% | 100 -> off | — | — |

> [!tip] Derating is applied gradually
> The controller implements a continuous derating curve (not step changes) by reducing the maximum current command proportionally as heatsink temperature rises above the 75 C threshold. This avoids abrupt power transients during charging sessions. See [[09-Protection and Safety]] for OTP threshold definitions.

### 9.3 Airflow Resistance Estimate

**Cross-flow path (sidewall fans, per zone):**

```
Component                  Pressure Drop (mm H2O)
-----------------------    ----------------------
Dust filter (clean)               0.5
Left sidewall grille              0.3
PCB obstructions                  0.5
Heatsink fin cross-section        2.0
Right sidewall grille             0.3
----------------------------------------------
Cross-flow total                  3.6 mm H2O
```

**Fin-channel path (per heatsink):**

```
Component                  Pressure Drop (mm H2O)
-----------------------    ----------------------
Intake mesh screen                0.3
Heatsink fins (40 mm tall,        5.0
  6 mm pitch, 455 mm long,
  at 2.5 m/s)
Exhaust grille                    0.5
----------------------------------------------
Fin-channel total                 5.8 mm H2O
```

At 3.6 mm H2O, each pair of 80 mm sidewall fans (push-pull) delivers ~50 CFM per zone. At 5.8 mm H2O, each fin-channel fan adds ~10-15 CFM. Combined airflow per zone: ~60-65 CFM, sufficient for the ~1.1 kW total dissipation budget.

---

## 10. EMC Enclosure Considerations

### 10.1 Shielding Effectiveness Targets

| Frequency Range | Target SE | Method |
|----------------|-----------|--------|
| 150 kHz - 30 MHz (conducted) | N/A (handled by EMI filter) | — |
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

### 10.3 Cable Entry EMC

| Entry Point | EMC Treatment |
|-------------|---------------|
| AC input (J1) | Shielded cable, shield terminated 360 deg at panel bulkhead via EMC cable gland |
| DC output (J2/J3) | Studs with insulated bushings; cable shield bonded to PE stud at panel exit |
| CAN bus (J5) | Shielded DB-9 with conductive backshell bonded to panel |
| Ethernet (J6) | Shielded RJ45 jack with integrated common-mode choke, shell bonded to panel |
| Fan wires (internal) | Ferrite bead on each fan wire pair, placed within 20 mm of board connector |

### 10.4 Ventilation EMC

For IP20 ventilation slots to maintain shielding effectiveness:

- Slot geometry: 3 mm wide x 30 mm long (waveguide below cutoff above ~5 GHz)
- Slots oriented perpendicular to longest enclosure dimension
- For frequencies below 1 GHz: slot length must be < 75 mm (lambda/4 at 1 GHz); the 30 mm slots satisfy this
- Optional: honeycomb EMI filter panels (cell size 3 mm, depth 10 mm) for applications requiring > 40 dB SE at high frequencies

### 10.5 Internal Partitioning

An optional internal EMC shield (0.5 mm aluminum sheet) can be installed between the power section (AC-DC and DC-DC boards) and the control section (Controller and Aux PSU boards):

- Shield is bonded to enclosure at >= 4 points
- Pass-through holes for signal harnesses (S1, S2) use ferrite-lined grommets
- Pass-through holes for power harnesses (P4, P5) use feedthrough capacitors or ferrite beads

---

## 11. Assembly Sequence

### 11.1 Assembly Procedure

| Step | Action | Fastener/Tool | Torque |
|------|--------|--------------|--------|
| 1 | Install heatsink into enclosure baseplate | 6x M4 x 10 flat-head, from below | 1.2 N-m |
| 2 | Apply thermal grease to heatsink at PFC module location | Shin-Etsu TC-30AG, stencil-applied | — |
| 3 | Apply TIM pads to heatsink at DAB primary MOSFET locations | Pre-cut GP3000S pads, peel-and-place | — |
| 4 | Install AC-Entry board corner standoffs into heatsink | 6x M3 brass standoffs, threaded insert | Hand-tight |
| 5 | Mount AC-Entry board onto heatsink | 4x M4 x 10 module mounting screws + Belleville washers; 6x M3 x 6 at corner standoffs | 0.9 N-m (module) / 0.3 N-m (corners) |
| 6 | Install DC-DC board corner standoffs | 4x M3 brass standoffs | Hand-tight |
| 7 | Mount DC-DC board onto heatsink | 12x M3 x 8 primary MOSFET screws + Belleville washers; 4x M3 x 6 at corner standoffs | 0.45 N-m |
| 8 | Install P2 DC bus bar | 4x M4 hex-flange bolts (2 per board) | 1.0 N-m |
| 9 | Install Aux PSU standoffs on enclosure floor | 4x M3 brass standoffs, 6 mm | Hand-tight |
| 10 | Mount Aux PSU board | 4x M3 x 6 pan-head screws | 0.3 N-m |
| 11 | Install Controller board standoffs | 4x M3 nylon standoffs, 8 mm | Hand-tight |
| 12 | Mount Controller board | 4x M3 nylon screws | 0.2 N-m |
| 13 | Connect S1 harness (Controller -> AC-DC) | Pico-Lock, click-to-lock | — |
| 14 | Connect S2 harness (Controller -> DC-DC) | Pico-Lock 16-pin, click-to-lock | — |
| 15 | Connect P4 harness (Aux PSU -> gate drives) | Micro-Fit 3.0, click-to-lock | — |
| 16 | Connect P5 harness (Aux PSU -> Controller) | Micro-Fit 3.0, click-to-lock | — |
| 17 | Install output bus bars (DC-DC -> rear panel) | 2x M5 bolts (board side), M8 nuts (panel side) | 1.5 N-m / 3.0 N-m |
| 18 | Install air baffle between PFC and DAB heatsink zones | 2x M3 screws to sidewalls + silicone gasket strip | 0.3 N-m |
| 19 | Install 4x sidewall fans (2 left push, 2 right pull) with dust filters | 16x M4 screws with rubber grommets per fan | 0.5 N-m |
| 20 | Install 2x fin-channel fan L-brackets at heatsink ends | 2x M3 screws per bracket | 0.3 N-m |
| 21 | Connect fan power harnesses (F1-F6) | JST PH 2-pin connectors | — |
| 22 | Connect fan signal harness (F7) | JST PH 10-pin connector | — |
| 23 | Connect NTC harnesses (T1, T2) | JST PH connectors | — |
| 24 | Route AC input cables from front panel to AC-Entry board (Zone P) | Ring terminals, M6 stud nuts | 2.0 N-m |
| 25 | Close top cover | 4x M3 captive screws | 0.3 N-m |
| 26 | Final inspection: verify all panel screws torqued, harnesses seated, air baffle sealed, no loose hardware | — | — |

### 11.2 Disassembly for Board Replacement

To replace the AC-Entry board:

1. Remove top cover (4x captive screws)
2. Disconnect signal harnesses S1 (Pico-Lock) and S4 (Micro-Fit 3.0)
3. Disconnect power harness P4 (Micro-Fit 3.0 release tab)
4. Remove P2 bus bar (4x M4 bolts — only the 2 bolts on the AC-Entry side)
5. Disconnect P3a bus bar/studs (DC-DC output to contactor)
6. Remove 4x module mounting screws and 6x corner standoff screws
7. Disconnect AC input cables from P1a (M6 stud nuts)
8. Lift board vertically off heatsink
9. Clean and replace thermal grease / TIM pads on heatsink
10. Install replacement board (reverse of above)

Estimated field replacement time: < 15 minutes per board.

---

## 12. Cross-References

- [[07-PCB-Layout/00-Board Partitioning|00-Board Partitioning]] — Board dimensions, layer counts, connector pinout definitions, harness specifications
- [[04-Thermal Budget]] — Loss allocation per board, thermal derating curves, CFD simulation parameters
- [[07-PCB-Layout/__init|07-PCB Layout]] — PCB-level thermal and mechanical constraints, keepout zones
- [[07-PCB-Layout/AC-Entry/04-Thermal Layout|AC-Entry Thermal Layout]] — PFC module pad placement, heatsink mounting hole pattern, TIM application area, Zone P thermal budget
- [[07-PCB-Layout/DC-DC/04-Thermal Layout|DC-DC Thermal Layout]] — DAB MOSFET thermal interface, primary/secondary heatsink mounting
- [[09-Protection and Safety]] — Fan failure detection logic, OTP thresholds, fault response matrix
- [[08-Power-On Sequence and Inrush Management]] — Startup sequence, pre-charge contactor mechanical placement
- [[04-SiC Device Thermal Parameters]] — Package thermal resistance data (Rth_jc, Rth_jb) for MSC080SMA120B and MSCSM120VR1M16CTPAG
- [[10-Mechanical Integration - Layout Options]] — Layout options analysis resolving the dimensional conflict between 4 PCBs, 2 heatsinks, and the enclosure; recommends tiered shelf-bracket arrangement (Option C, 455 × 300 × 106 mm)

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (ST/LLC topology) |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrated to Microchip SiC + DAB topology: updated PFC to module-based MSCSM120VR1M16CTPAG mounting, DAB 24-MOSFET heatsink layout, S2 connector expanded to 16-pin, controller updated to dsPIC33CH512MP506, dual-sided DC-DC board notes, updated thermal resistance budget with new part numbers, revised cross-references |
| 0.3 | 2026-02-23 | Manas Pradhan | Merged Power Entry + AC-DC → AC-Entry: updated from 5 to 4 boards, revised layout diagram, board placement, airflow path, connector table, mounting summary, assembly/disassembly sequence, cross-references |
| 0.4 | 2026-02-24 | Manas Pradhan | Cooling redesign: dual separate heatsinks with air baffle, 6-fan push-pull cross-flow (4x80mm sidewall + 2 fin-channel), per-zone thermal management, updated panel layout, layout diagram, airflow path, heatsink spec, fan system, connector table (F1-F7), pressure drop budget, assembly sequence |
| 0.5 | 2026-02-24 | Manas Pradhan | Added cross-reference to [[10-Mechanical Integration - Layout Options]] for enclosure dimensional conflict resolution |
