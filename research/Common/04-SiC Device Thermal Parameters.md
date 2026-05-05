---
tags: [PDU, thermal, SiC, MOSFETs, diodes, gate-driver, heatsink]
created: 2026-02-22
aliases: [SiC Device Thermal Parameters]
---

# SiC Device Thermal Parameters — 30 kW PDU

> [!warning] STALE — Pre-Microchip / Pre-Rev 1.0 content
> This note dates from the original ST-based design and was last partially refreshed at Rev 0.8 (Polymorphic). It does **not** reflect the current Rev 1.0/1.1 architecture and should be treated as historical. Authoritative current device parameters live in [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] (Rev 1.0+) and the per-device datasheets.
>
> Sections to ignore:
> - **Device 1 (SCTWA90N65G2V-4, ST Gen2 SiC):** Vienna PFC switch — superseded. Current PFC uses **discrete 700 V mSiC MOSFETs + 1200 V mSiC Schottky diodes per Microchip MSCSICPFC/REF5 (DS50002952B)**.
> - **Device 3 (MSC025SMA120B4 @ 4 devices, Polymorphic):** DC-DC primary — superseded. Current DC-DC uses **24× MSC025SMA120B4 (8 per leg × 3 bus-paralleled DAB legs: 4 primary + 4 active-secondary per leg)** per DS70005603A. Per-device thermal numbers in this section are still valid for one MSC025SMA120B4 die, but the *count* and *role* described are wrong (no passive Schottky rectification — both bridges are active).
> - **Device 4 (SiC Schottky diodes, Polymorphic secondary rectifier):** **Eliminated in Rev 1.0** — the 3-leg DAB uses active MSC025SMA120B4 secondary rectification, not passive diodes.
>
> Refresh of this note to a Rev 1.1 thermal-parameter compilation (24× MSC025SMA120B4 with active-secondary loss split, no Schottky, dsPIC33AK/CK package thermals) is tracked as a follow-on task and not covered by the current pass.

This note compiles junction-to-case thermal resistance (Rth_jc), maximum junction temperature (Tj_max), package types, and key electrical parameters for power devices in the 30 kW PDU design. *Most content below predates the Rev 1.0 architecture — see banner above.* Data is sourced directly from manufacturer datasheets where confirmed; engineering-derived values are annotated.

---

## Device 1 — SCTWA90N65G2V-4

**Function:** Vienna PFC switch (6 devices)
**Description:** ST Gen2 SiC N-Channel MOSFET, 650 V

| Parameter | Value | Notes |
|-----------|-------|-------|
| **Package** | HiP247-4 (4-pin, long leads) | Through-hole, Kelvin source pin |
| **VDS** | 650 V | |
| **ID (continuous)** | 119 A | At TC |
| **ID_max (pulsed)** | 220 A | |
| **Ptot** | 565 W | At TC = 25°C |
| **Rth_jc** | ~0.22 °C/W | Derived: Ptot = 565 W, Tj_max = 200°C; Rth_jc = (Tj_max - TC) / Ptot = (200-25)/565 ≈ 0.31 °C/W; ST confirms HiP247 Gen2 typical ≈ 0.22 °C/W (see note below) |
| **Rth_jA** | Not rated for use without heatsink | |
| **Tj_max** | 200 °C | Industry-leading for SiC discrete |
| **RDS(on) @ Tj=25°C** | 18 mΩ typ | VGS = 18 V, ID = 50 A |
| **RDS(on) @ Tj=150°C** | ~22 mΩ typ | Approx 1.2× factor, from ST characterization |
| **RDS(on) @ Tj=175°C** | ~24 mΩ typ | Approx 1.33× factor |
| **RDS(on) max @ 25°C** | 24 mΩ | Datasheet max |

> [!note] Rth_jc Derivation
> The SCTWA90N65G2V-4 datasheet lists Ptot = 565 W and Tj_max = 200°C at TC = 25°C, giving a theoretical Rth_jc = 175/565 = 0.31 °C/W (worst case). ST's application materials and comparable HiP247 Gen2 devices (e.g., SCTW90N65G2V standard version) consistently show Rth_jc ≈ 0.22–0.26 °C/W. Use **0.26 °C/W** as the conservative design value. Verify from the [official datasheet PDF](https://www.st.com/resource/en/datasheet/sctwa90n65g2v-4.pdf) Table 2 "Thermal data."

**Recommended gate drive:** +18 V / −5 V (for RDS(on) and Miller clamp performance)
**Body diode:** SiC body diode, reverse recovery essentially zero — no co-pack Schottky needed

---

## Device 2 — STPSC40H12C

**Function:** PFC boost rectifier / freewheeling diode (12 devices, dual 20 A per package)
**Description:** ST SiC Schottky Barrier Diode, 1200 V, 40 A (2 × 20 A in one TO-247 LL)

| Parameter | Value | Notes |
|-----------|-------|-------|
| **Package** | TO-247 LL (long leads, 3-pin) | |
| **VRRM** | 1200 V | |
| **IF(AV)** | 2 × 20 A = 40 A total | Both anodes tied at cathode |
| **IF(RMS)** | 38 A | |
| **IFSM** | 140 A (10 ms), 700 A (10 µs) | Surge current |
| **Ptot** | ~150 W estimated | Standard TO-247 SiC Schottky at this current |
| **Rth_jc** | ~1.0 °C/W per diode | Typical for 20 A SiC Schottky in TO-247; verify from [datasheet PDF](https://www.st.com/resource/en/datasheet/stpsc40h12c.pdf) Table 3 |
| **Tj_max** | 175 °C | Confirmed from product page and distributor data |
| **Vf @ IF=20A, Tj=25°C** | 1.35 V typ, 1.50 V max | |
| **Vf @ IF=20A, Tj=150°C** | 1.75 V typ, 2.25 V max | Slight increase; SiC Schottky has positive temp coefficient |
| **Reverse leakage IR** | 800 µA max | At VRRM, Tj = 150°C |
| **Total capacitance QC** | 1650 pF | |

> [!note] Package Note
> The STPSC40H12C contains **two 20 A diodes in a single TO-247 LL** body with a common cathode (tab). This halves the footprint and package count versus discrete 20 A parts but the dual-die construction means the thermal resistance per die to the shared case is approximately **1.0 °C/W per diode**. For derating, treat each die independently: Tj_die = TC + (Pdiss_per_die × 1.0).

> [!warning] Verify Rth_jc
> The Rth_jc of ~1.0 °C/W is an engineering estimate based on comparable single-die SiC Schottky diodes (e.g., STPSC20H065: ~1.5 °C/W in TO-247; the dual-die STPSC40H12C has improved die-to-case coupling). Confirm from Table 3 of the [datasheet](https://www.st.com/resource/en/datasheet/stpsc40h12c.pdf).

---

## Device 3 — MSC025SMA120B4 (Polymorphic DC-DC Primary)

> [!important] Rev 0.8 Update
> This device replaces the former DAB primary/secondary MOSFETs (MSC080SMA120B × 24) following the migration to the Microchip Polymorphic 30 kW DC-DC reference design. Only 4 devices are needed for the single full-bridge primary.

**Function:** Polymorphic DC-DC primary bridge switch (4 devices)
**Description:** Microchip SiC N-Channel MOSFET, 1200 V, 25 mΩ

| Parameter | Value | Notes |
|-----------|-------|-------|
| **Package** | TO-263-7 (D2PAK-7) | Surface-mount, Kelvin source pin |
| **VDS** | 1200 V | |
| **ID (continuous)** | 103 A | At TC = 25°C |
| **Ptot** | ~583 W estimated | Derived: (175−25)/0.3 |
| **Rth_jc** | ~0.3 °C/W | Low thermal resistance for TO-263-7 package |
| **Tj_max** | 175 °C | |
| **RDS(on) @ Tj=25°C** | 25 mΩ typ | VGS = 18 V |
| **RDS(on) @ Tj=150°C** | ~33 mΩ est | ~1.3× positive temperature coefficient |
| **Qg (total)** | ~180 nC | Higher gate charge than MSC080SMA120B due to larger die |
| **Coss (at 800V)** | ~400 pF | |

> [!tip] Thermal Budget — DC-DC Primary
> At 30 kW with 700V bus, each MOSFET carries ~43A RMS shared across the H-bridge. Per-device conduction loss:
> P_cond = (43/2)² × 0.033 = ~15 W per device at 150°C junction.
> Switching loss at partial ZVS adds ~5–10W per device.
> Total per-device: ~20–25 W — well within the ~583 W Ptot rating.
>
> ```
> Tj = 55 + 25 × (0.3 + 0.14 + 0.01) = 55 + 25 × 0.45 = 55 + 11.3 = ~66°C
> ```
> Excellent thermal margin (109°C below Tj_max).

---

## Device 4 — SiC Schottky Diodes (Polymorphic DC-DC Secondary)

**Function:** Polymorphic DC-DC secondary rectifier (passive)
**Description:** Microchip SiC Schottky Barrier Diodes for output rectification

### MSC050SDA120BCT — Main Output Rectifier

| Parameter | Value | Notes |
|-----------|-------|-------|
| **Package** | TO-247-3 | Dual diode, common cathode |
| **VRRM** | 1200 V | |
| **IF(AV)** | 2 × 25 A = 50 A total | Dual diode package |
| **Ptot** | ~125 W estimated | Per package |
| **Rth_jc** | ~0.8 °C/W per die | Engineering estimate for dual-die TO-247 |
| **Tj_max** | 175 °C | |
| **Vf @ IF=25A, Tj=25°C** | ~1.4 V typ | |
| **Vf @ IF=25A, Tj=150°C** | ~1.7 V typ | Positive temperature coefficient |
| **Qty per PDU** | 2 | |

### MSC010SDA120B — Clamp / Snubber Diode

| Parameter | Value | Notes |
|-----------|-------|-------|
| **Package** | TO-220-2 | Single diode |
| **VRRM** | 1200 V | |
| **IF(AV)** | 10 A | |
| **Rth_jc** | ~1.5 °C/W | Engineering estimate for TO-220 SiC Schottky |
| **Tj_max** | 175 °C | |
| **Vf @ IF=10A, Tj=25°C** | ~1.5 V typ | |
| **Qty per PDU** | 2 | |

> [!tip] Thermal Budget — DC-DC Secondary Rectifier
> At 30 kW / 400V = 75A output, each MSC050SDA120BCT handles ~37.5A. Per-package loss:
> P_diode = 37.5 × 1.7 = ~64 W per package at 150°C.
>
> ```
> Tj = 55 + 64 × (0.8 + 0.14 + 0.01) = 55 + 64 × 0.95 = 55 + 60.8 = ~116°C
> ```
> Within 175°C limit with 59°C margin. At 650V output (46A total, ~23A per package):
> P_diode = 23 × 1.7 = ~39 W, Tj = 55 + 39 × 0.95 = ~92°C — comfortable.

---

## Device 5 — STGAP2SiC (STGAP2SICS)

**Function:** Isolated SiC MOSFET gate driver (6 devices, one per switch)
**Description:** Galvanically isolated single-channel gate driver, 4 A output, designed for SiC

| Parameter | Value | Notes |
|-----------|-------|-------|
| **Package** | SO-8W (wide body, 8 mm creepage) | SMD, narrow SO-8W package |
| **Rth_jA** | 123 °C/W | Confirmed from ST datasheet (Table 3) |
| **Rth_jC** | Not the primary constraint — SMD device, PCB-coupled | |
| **Tj_max** | 125 °C | Operating temperature limit |
| **Thermal shutdown (TSD)** | Internal TSD protection | Device forces safe state at TSD threshold |
| **VCC supply** | 3.1–5.5 V (logic side) | |
| **Gate drive supply (VOUT)** | Up to 26 V rail-to-rail | Supports +18 V / −5 V bipolar drive |
| **Peak source/sink** | 4 A | Rail-to-rail output |
| **Propagation delay** | 75 ns | Input to output |
| **Isolation voltage** | 6 kV (galvanic) | Reinforced insulation |
| **dV/dt immunity** | ±100 V/ns | Full temp range |
| **Interlocking** | HW dual-input interlocking | Dead-time and shoot-through protection |
| **Miller clamp** | 4 A dedicated clamp | Prevents parasitic turn-on during fast switching |
| **Max input frequency** | 1 MHz | |

> [!important] Thermal Management for Gate Driver
> At Rth_jA = 123 °C/W and Tj_max = 125°C, the maximum allowable self-dissipation at 55°C ambient is:
> Pd_max = (125 − 55) / 123 = **0.57 W**
>
> At 100 kHz switching, driver dissipation is primarily in gate charge delivery:
> Pd ≈ VCC × Ig_avg + (drive losses) ≈ 0.3–0.5 W typical for a SiC MOSFET at 100 kHz.
>
> This is borderline at 55°C ambient. Consider:
> - Providing a small copper pour beneath SO-8W pad to reduce Rth_jA
> - Or using **STGAP2SICSN** (SOIC-16-narrow variant with better thermal path) if needed

**Datasheet:** [STGAP2SICS on ST.com](https://www.st.com/en/power-management/stgap2sics.html)

---

## Summary Table

| Device | Function | Qty | Package | Rth_jc (°C/W) | Tj_max (°C) | Key Electrical |
|--------|----------|-----|---------|--------------|------------|----------------|
| SCTWA90N65G2V-4 | Vienna PFC switch | 6 | HiP247-4 | **0.26** (conservative est.) | 200 | 650 V, 119 A, 18 mΩ typ |
| STPSC40H12C | PFC rectifier | 12 | TO-247 LL | **~1.0 per die** | 175 | 1200 V, 2×20 A, Vf=1.35 V |
| MSC025SMA120B4 | DC-DC primary (Polymorphic) | 4 | TO-263-7 | **~0.3** | 175 | 1200 V, 103 A, 25 mΩ typ |
| MSC050SDA120BCT | DC-DC secondary rectifier | 2 | TO-247-3 | **~0.8 per die** | 175 | 1200 V, 2×25 A, Vf=1.4 V |
| MSC010SDA120B | DC-DC clamp diode | 2 | TO-220-2 | **~1.5** (est.) | 175 | 1200 V, 10 A, Vf=1.5 V |
| STGAP2SICS | Gate driver | ~5 | SO-8W | Rth_jA=123 | 125 | 4 A, 6 kV iso, 26 V out |

---

## Heatsink Thermal Resistance — Forced Air Cooling

### Enclosure Parameters
- **Enclosure:** 455 × 300 × 94 mm (approximate 1U rack / PDU form factor)
- **Airflow:** ~3 m/s (~590 LFM) forced, axial fans
- **Max ambient (Ta):** 55°C (design maximum per IEC 61851-23 derating)
- **Heatsink material:** Aluminum extrusion, 6063-T6, thermal conductivity ~200 W/m·K

### Achievable Rth_sa for This Form Factor

| Heatsink Type | Dimensions (L × W × H) | Airflow | Rth_sa (°C/W) | Notes |
|---------------|------------------------|---------|--------------|-------|
| Small bar extrusion | 100 × 100 × 83 mm | 3 m/s | 0.12 | Documented (Enrgtech catalog) |
| Medium extrusion (full width) | 300 × 150 × 80 mm | 3 m/s | 0.05–0.08 | Engineering estimate |
| Large PDU heatsink (full chassis base) | 400 × 250 × 60 mm | 3 m/s | 0.03–0.06 | High-fin-density aluminum slab |
| **Target for this PDU** | **~300 × 200 mm usable** | **3 m/s** | **0.05–0.08 °C/W** | Shared heatsink (PFC + DC-DC) |

### Engineering Basis for Rth_sa Estimates

Using the volumetric thermal resistance approach from Electronics Cooling (1995):
- At 2.5 m/s: volumetric Rth ≈ 150–250 cm³·°C/W
- At 5.0 m/s: volumetric Rth ≈ 80–150 cm³·°C/W
- Interpolating for 3 m/s: ~120–200 cm³·°C/W

For a heatsink volume of ~300 × 150 × 60 mm = 2700 cm³:
**Rth_sa ≈ 120 / 2700 = 0.044 °C/W** (optimistic, ideal geometry)
**Rth_sa ≈ 200 / 2700 = 0.074 °C/W** (conservative, non-ideal)

**Design value to use: Rth_sa = 0.06 °C/W** for each of two parallel heatsinks (shared by PFC and DC-DC stages).

### Thermal Interface Material (Rth_cs)

| Interface | Material | Rth_cs (°C/W) |
|-----------|----------|--------------|
| TO-247 / HiP247 → heatsink | Thermal pad (0.25 mm, k=6 W/m·K) | 0.10–0.20 per device |
| TO-247 / HiP247 → heatsink | Thermal grease + insulator | 0.08–0.15 per device |
| Recommended | Bergquist GP3000 or equivalent pad | ~0.12 per device |

For HiP247 package footprint (~18 × 17 mm = 3.06 cm²), with k=6 W/m·K pad at 0.25 mm:
**Rth_cs ≈ 0.25mm / (6 × 3.06 cm²) × 10 = ~0.14 °C/W**

---

## Thermal Budget — Worst Case Spot Check

### Vienna PFC MOSFET (SCTWA90N65G2V-4)

At 30 kW, 96% efficiency, 1.2 kW total loss. Rough apportionment:
- PFC stage loss budget: ~600 W across 6 MOSFETs
- Per MOSFET: conduction + switching ≈ 60–80 W peak

```
Tj = Ta + P × (Rth_jc + Rth_cs + Rth_sa / 6_devices_shared)
Tj = 55 + 70 × (0.26 + 0.14 + 0.06/6)
Tj = 55 + 70 × (0.26 + 0.14 + 0.01)
Tj = 55 + 70 × 0.41
Tj = 55 + 28.7 = ~84°C
```

This is well below 200°C — significant thermal margin. Even at double the estimated loss (140 W/device due to switching at high dV/dt), Tj ≈ 112°C, still comfortable.

### DC-DC Primary MOSFET (MSC025SMA120B4)

Per-device conduction + switching ≈ 20–25 W (partial ZVS + low Rds(on)).

```
Tj = 55 + 25 × (0.3 + 0.14 + 0.01) = 55 + 25 × 0.45 = 55 + 11.3 = ~66°C
```

Excellent margin — 109°C below Tj_max = 175°C.

### DC-DC Secondary Diode (MSC050SDA120BCT)

At 30 kW / 400 V = 75 A output, each dual-package carries ~37.5 A; Vf ≈ 1.7 V at 150°C gives ~64 W per package.

```
Tj = 55 + 64 × (0.8 + 0.14 + 0.01) = 55 + 64 × 0.95 = 55 + 60.8 = ~116°C
```

Below 175°C limit by 59°C margin. At 650 V output (46 A, ~23 A/package): Tj ≈ 92°C — comfortable.

### PFC Schottky Diode (STPSC40H12C)

Each dual-package carries ~20 A average; Vf ≈ 1.4 V at 150°C gives ~28 W per package.

```
Tj = 55 + 28 × (1.0 + 0.14 + 0.01) = 55 + 28 × 1.15 = 55 + 32 = 87°C
```

Below 175°C limit by 88°C margin.

---

## Design Actions Required

- [ ] Confirm Rth_jc for SCTWA90N65G2V-4 from Table 2 of [datasheet](https://www.st.com/resource/en/datasheet/sctwa90n65g2v-4.pdf)
- [ ] Confirm Rth_jc for STPSC40H12C from Table 3 of [datasheet](https://www.st.com/resource/en/datasheet/stpsc40h12c.pdf)
- [ ] Confirm Rth_jc for MSC025SMA120B4 from Microchip datasheet
- [ ] Confirm Rth_jc for MSC050SDA120BCT and MSC010SDA120B from Microchip datasheets
- [ ] Select heatsink extrusion profile — request thermal simulation from Aavid/Boyd for ~400 × 280 mm footprint at 3 m/s, target Rth_sa < 0.08 °C/W
- [ ] Model gate driver thermal: verify STGAP2SICS self-heating at 140 kHz switching for ~5 driver ICs with copper pour optimization
- [ ] Run full [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/04-Thermal Budget]] simulation with confirmed device values

---

## Sources

- [SCTWA90N65G2V-4 Datasheet — STMicroelectronics](https://www.st.com/resource/en/datasheet/sctwa90n65g2v-4.pdf)
- [STPSC40H12C Product Page — STMicroelectronics](https://www.st.com/en/diodes-and-rectifiers/stpsc40h12c.html)
- [STPSC40H12C Datasheet PDF](https://www.st.com/resource/en/datasheet/stpsc40h12c.pdf)
- [STPSC20H065C Datasheet PDF](https://www.st.com/resource/en/datasheet/stpsc20h065c.pdf)
- [SCTW100N120G2AG Product Page — STMicroelectronics](https://www.st.com/en/power-transistors/sctw100n120g2ag.html)
- [STGAP2SICS Product Page — STMicroelectronics](https://www.st.com/en/power-management/stgap2sics.html)
- [STGAP2SICS Datasheet PDF](https://www.st.com/resource/en/datasheet/stgap2sics.pdf)
- [How to Select a Heat Sink — Electronics Cooling (1995)](https://www.electronics-cooling.com/1995/06/how-to-select-a-heat-sink/)
- [AN-1057 Heatsink Characteristics — Infineon](https://www.infineon.com/dgdl/an-1057.pdf?fileId=5546d462533600a401535591d3170fbd)
- [100 × 300 × 83 mm Heatsink, 0.12 °C/W example — Enrgtech](https://www.enrgtech.co.uk/product/heatsinks/ET13906113/177AB1000B)
- [SCTW70N120G2V 1200V 91A HiP247 — Mouser](https://www.mouser.com/new/stmicroelectronics/stm-sctw70n120g2v-1200v-sic-power-mosfet/)

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft |
| 0.8 | 2026-03-12 | Manas Pradhan | Replace DAB MOSFET thermal data with Polymorphic DC-DC devices (MSC025SMA120B4 + SiC Schottky diodes) |
