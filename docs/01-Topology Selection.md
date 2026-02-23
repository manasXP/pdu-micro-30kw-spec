---
tags: [PDU, topology, design-decision, SiC, EV-charging, DAB, Microchip, dsPIC33CH]
created: 2026-02-21
status: approved
---

# Topology Selection — 30 kW PDU for DC Fast Charging

> [!summary] Decision
> **Vienna Rectifier (PFC) + 3-Phase Interleaved Dual Active Bridge (DC-DC)**
> Unidirectional (hardware bidirectional, firmware forward-only), all-Microchip SiC, single dsPIC33CH512MP506 dual-core controller. Reference baselines: Microchip MSCSICPFC/REF5 (PFC) + 11 kW DAB Demo DS70005603 (DC-DC).

## 1. Design Requirements

From [[__init]]:

| Parameter | Specification |
|-----------|--------------|
| Input voltage | 260–530 VAC, 3-phase + PE |
| Input current | ≤60 A per module |
| Input frequency | 45–65 Hz |
| Power factor | ≥0.99 |
| THDi | ≤5% at full load |
| Output voltage | 150–1000 VDC |
| Output current | 0–100 A |
| Rated power | 30 kW (constant power 300–1000 VDC) |
| Peak efficiency | >96% (target >97% with SiC) |
| Voltage accuracy | ±0.5% |
| Current accuracy | ±1% |
| Output ripple | <0.5% RMS |
| Soft start | ≤6 s |
| Stacking | 5 modules via CAN bus, ≤5% current imbalance |
| Dimensions | ~455 × 300 × 94 mm (~17 kg) |
| Cooling | Forced air, ≤65 dB |
| Temperature | −30°C to +55°C full load |
| Standards | IEC 61851-23, UL 2202, CE |
| Power flow | **Unidirectional** (grid-to-vehicle only; HW bidirectional for future V2G) |
| Controller | dsPIC33CH512MP506 (dual-core, 100 MIPS, 8 HS-PWM) |

## 2. Architecture Overview

See also: [[00-Topology Diagrams]] for ASCII schematics.

![[PDU Topology Overview]]

```
3φ AC ──► EMI Filter ──► Vienna Rectifier (PFC) ──► DC Bus (700-920V) ──► 3×10kW Interleaved DAB ──► DC Output
  260-530V              PF≥0.99, THD≤5%              ±1% regulated         Phase-shift modulation      150-1000V
                        η > 98.5%                     MSCSM120VR1M16CTPAG   ZVS all switches            0-100A
                                                                             η > 98%                     30 kW
                        ┌────────────────────────────────────────────────────────────────┐
                        │         dsPIC33CH512MP506 (dual-core controller)               │
                        │  Slave core: PFC (PG1-PG3)  │  Master core: DAB (PG4-PG8)     │
                        │  + slave ADC                 │  + master ADC + CAN-FD           │
                        └────────────────────────────────────────────────────────────────┘
                                            │
                                         CAN-FD bus ──► Module stacking / OCPP interface
```

## 3. PFC Stage — Vienna Rectifier

### 3.1 Why Vienna

See [[01-3-Phase PFC Topology Selection]] for the full trade study. Summary:

| Topology | Efficiency | Switches | Bidirectional | EMI | Risk |
|----------|-----------|----------|---------------|-----|------|
| **Vienna Rectifier** | **98.0–98.6%** | 6 MOSFETs + 12 diodes | No | Low (3-level) | **Lowest** |
| B6 Active Bridge | 98.0–98.5% | 6 MOSFETs | Yes | Higher (2-level) | Low |
| Swiss Rectifier | 96.5–97.5% | 8+ switches + 12+ diodes | No | Lowest | High |
| Two-Level VSI | 98.0–98.5% | 6 MOSFETs | Yes | Higher (2-level) | Low |

**Decision: Vienna Rectifier.** Bidirectional capability is not required at the PFC stage, so the Vienna's 3-level switching advantage (lower EMI filter size, lower dV/dt stress, simpler control) makes it the clear choice. It is the most widely adopted topology for unidirectional 30 kW EV charger modules — every major SiC vendor offers a reference design around it.

### 3.2 Operating Principle

The Vienna rectifier is a 3-phase, 3-level boost-type PFC. Each phase uses a bidirectional switch cell (two back-to-back MOSFETs or a MOSFET + diode bridge) that connects the phase to the DC bus midpoint. The output is a split DC bus (two series capacitors). Three-level switching means each device only blocks half the bus voltage (~400 V instead of ~800 V), enabling use of lower-voltage, lower-Rdson SiC devices or reducing switching losses with 1200 V parts.

### 3.3 Key Specifications

| Parameter | Value |
|-----------|-------|
| Topology | 3-phase Vienna rectifier (boost-type, 3-level) |
| DC bus voltage | 700–920 VDC (regulated, split ±350–460 V) |
| SiC module | MSCSM120VR1M16CTPAG (1200 V, 171 A, triple Vienna module) |
| Gate driver | Microchip-compatible isolated drivers (6 channels for module) |
| Switching frequency | 140 kHz (from MSCSICPFC/REF5) |
| Effective ripple frequency | 280 kHz (3-level doubling) |
| Peak efficiency | 98.6% (measured on MSCSICPFC/REF5) |
| Controller | dsPIC33CH512MP506 slave core |
| Firmware | Microchip reference firmware (MSCSICPFC/REF5) |

### 3.4 Design Considerations

- **Module-based design:** The MSCSM120VR1M16CTPAG integrates a complete triple Vienna switch cell in a single 62 mm package. This dramatically simplifies PCB layout versus 18 discrete devices (6 MOSFETs + 12 diodes), reduces parasitic inductance in the commutation loops, and improves thermal coupling to the heatsink.
- **Input EMI filter:** 140 kHz switching frequency places first harmonics at 280 kHz (3-level doubling), compared to 96–130 kHz in the previous 48–65 kHz discrete design. The higher frequency moves harmonics further above the critical EN 55032 measurement band starting at 150 kHz, but filter design must account for the new frequency point. See [[05-EMI Filter Design]].
- **DC bus capacitors:** Split bus requires midpoint balancing. Electrolytic + film hybrid recommended for ripple current handling and life. Pre-charge relay or NTC required for inrush limiting.
- **Bus voltage setpoint:** Nominally 800 VDC for maximum headroom. Actively adjusted (700–920 V) by the controller to optimize DAB phase-shift angle at different output voltages — keeping the V1/V2 ratio near the transformer turns ratio minimizes circulating current and maintains ZVS.
- Link to [[10-Microchip Vienna PFC Reference Design]] for detailed reference design analysis.

## 4. DC-DC Stage — 3-Phase Interleaved Dual Active Bridge

### 4.1 Why DAB

See [[02-DC-DC Topology Trade Study]] §7 for the full updated trade study. Summary:

| Topology | Peak Eff. | Wide Vout | Soft Switching | Bidirectional | Complexity |
|----------|-----------|-----------|----------------|---------------|------------|
| **3-Ph Interleaved DAB** | **~98%** | **Best** | **ZVS all switches** | **Yes (HW)** | **Medium-High** |
| 3-Ph Interleaved LLC | >98.5% | Adequate | ZVS + ZCS | No | Medium |
| CLLC Resonant | >98% | Adequate | ZVS both sides | Yes | High |
| Phase-Shifted Full Bridge | 96–97% | Good | ZVS primary only | No | Low |

**Decision: 3-Phase Interleaved DAB.** Selected because:

- **Microchip ecosystem alignment** — 11 kW DAB reference design (DS70005603) provides validated firmware, control algorithms, and hardware design; no equivalent Microchip LLC reference exists at this power level.
- **Superior wide voltage range handling** — Phase-shift control naturally accommodates the full 150–1000 V output range without resonant tank frequency sweeping or gain curve constraints.
- **Fixed-frequency operation** — Switching at constant 100 kHz simplifies EMI filter design and eliminates the gain-curve/ZVS boundary analysis required by LLC.
- **No resonant capacitor bank** — Eliminates the ~216× MLCC resonant capacitors (Cr) required by the LLC topology, reducing BOM cost, board area, and a significant reliability concern (MLCC cracking under thermal cycling).
- **Hardware bidirectional** — Active switches on both primary and secondary enable future V2G firmware without hardware changes.
- **Natural CC/CV operation** — Phase-shift command directly maps to power delivery; CC and CV modes are simply different outer-loop references commanding the same inner phase-shift variable.

### 4.2 Operating Principle

The Dual Active Bridge (DAB) consists of two full H-bridges coupled through a high-frequency transformer and a series inductance (external inductor + transformer leakage). Each phase operates as follows:

1. The primary bridge applies a ±V1 square wave to the transformer primary.
2. The secondary bridge applies a ±V2 square wave to the transformer secondary.
3. A controlled phase angle φ between the two square waves determines the power transfer direction and magnitude.

The power transfer equation for single-phase-shift (SPS) modulation is:

```
P = (n · V1 · V2 · φ · (π − |φ|)) / (2π² · fs · L)
```

Where n is the transformer turns ratio, fs is the switching frequency, and L is the total series inductance.

- At φ = 0 → no power transfer
- At φ = π/2 → maximum power transfer
- Positive φ → forward power (grid to vehicle)
- Negative φ → reverse power (V2G, future firmware)

The series inductance L (external inductor + leakage) is the sole energy transfer element — no resonant capacitor is needed. This is the fundamental simplification versus LLC/CLLC topologies.

**3-phase interleaving:** Three DAB cells operate in parallel with 120° phase offset, providing:
- Ripple current cancellation on both input and output (factor of ~3×)
- Even thermal distribution across the power stage
- Each phase handles only 10 kW → smaller magnetics per phase
- Fault tolerance — system can derate to 20 kW on two phases if one fails

### 4.3 Key Specifications

| Parameter | Value |
|-----------|-------|
| Topology | 3-phase interleaved DAB full-bridge |
| Phases | 3 (120° offset, 10 kW each) |
| Input | 650–920 VDC (from Vienna PFC bus) |
| Output | 150–1000 VDC |
| Output current | 0–100 A |
| Primary MOSFETs | 12× MSC080SMA120B (1200 V, 80 mΩ, Microchip) — 4 per phase |
| Secondary MOSFETs | 12× MSC080SMA120B (1200 V, 80 mΩ) — 4 per phase |
| Gate drivers | ~12 isolated channels (dual-channel ICs) |
| Switching frequency | 100 kHz (fixed) |
| Transformer turns ratio | n ≈ 1.0 (optimized for 800 V in/out) |
| Series inductance | ~50 µH per phase (external + leakage) |
| Peak efficiency | ~98% |
| Modulation | SPS (single-phase-shift) initial; DPS/TPS in firmware maturation |

Links: [[08-Microchip DAB Reference Design]], [[03-Microchip SiC Device Selection]]

### 4.4 Wide Output Voltage Strategy

The 150–1000 VDC output range (6.7:1 ratio) is the primary design challenge. The DAB topology handles this more gracefully than LLC because power is controlled via phase shift rather than frequency — there is no gain curve boundary to avoid.

**300–1000 VDC (constant power region, 30 kW):**
- DAB operates with phase shift φ from ~5° to ~45°
- Active bus voltage adjustment by PFC (700–920 V) keeps V1/V2 ratio near the transformer turns ratio n ≈ 1.0
- At 1000 V output: Vbus = 920 V, φ moderate, ZVS maintained on all switches
- At 300 V output: Vbus = 700 V, φ wider but still within efficient operating range
- Efficiency remains >97% across this range

**150–300 VDC (reduced power region, current-limited at 100 A → 15–30 kW):**
- Larger phase shift needed due to V1/V2 mismatch, leading to higher circulating current
- Efficiency degrades somewhat, but power is derated (not 30 kW)
- <5% of real-world charging sessions operate here (legacy 200–400 V EVs at low SoC)
- Thermal stress is lower due to reduced power

**No secondary reconfiguration needed:** Unlike LLC designs that may require series/parallel relay switching for extreme voltage ratios, the DAB handles the full range natively through phase-shift control. This eliminates relays, reduces BOM cost, and avoids the brief power interruption during switchover.

**Future optimization:** DPS (dual-phase-shift) and TPS (triple-phase-shift) modulation strategies can be implemented in firmware to optimize efficiency at extreme V1/V2 ratios by shaping the voltage waveforms to reduce circulating current. This is a firmware-only upgrade with no hardware changes.

### 4.5 Design Considerations

- **Series inductance sizing:** L determines the power transfer capability and ZVS range. Too small → insufficient stored energy for ZVS at light load. Too large → excessive circulating current at full load, reducing efficiency. Target ~50 µH per phase for 10 kW at 100 kHz.
- **Transformer design:** Square-wave excitation (not sinusoidal as in LLC) produces predictable core flux at fixed frequency. Core flux is set by V1/(4·n·fs) — with fixed fs, the flux is proportional to bus voltage only. This simplifies core material selection and Bmax budgeting.
- **DC blocking capacitor:** A small series capacitor per phase prevents transformer saturation from volt-second imbalance. This is not a resonant element — its impedance at fs should be negligible. Typical value: 1–10 µF film.
- **Soft-start:** Ramp phase shift φ from 0 to target value. This is inherently smoother than LLC soft-start (which starts at fmax and sweeps down) because the DAB output voltage rises monotonically with φ.
- **Current sharing:** Individual phase-shift trim per phase achieves ≤3% current imbalance (tighter than the 5% inter-module CAN bus spec). Each phase has independent current sensing for closed-loop balancing.

## 5. Controller Architecture

### 5.1 Dual-Core Approach (dsPIC33CH512MP506)

| Parameter | Value |
|-----------|-------|
| MCU | dsPIC33CH512MP506 |
| Architecture | Dual-core (master + slave), 16-bit DSP |
| Clock | 100 MIPS per core (200 MIPS total) |
| PWM | 8 high-speed PWM generators (PG1–PG8) |
| ADC | Dual ADC modules (master ADC + slave ADC), 12-bit, 3.5 Msps |
| Comms | CAN-FD, SPI, UART |
| Package | 64-pin TQFP |

**Why dual-core:** The PFC and DAB stages have fundamentally different control bandwidths and interrupt timing requirements. Running both on a single core (as in the STM32G474RE approach) creates ISR timing conflicts and complicates firmware development. The dsPIC33CH dual-core architecture provides clean separation:

- **Slave core:** PFC control — PG1–PG3 drive Vienna switch cells, slave ADC samples phase currents and bus voltage. Runs dq-frame current loops at 140 kHz ISR rate.
- **Master core:** DAB control — PG4–PG8 drive three DAB full-bridges (6 half-bridges = 6 PWM pairs), master ADC samples phase currents and output voltage. Runs phase-shift modulation at 100 kHz ISR rate. Also handles CAN-FD communication, supervisory state machine, and diagnostics.
- **Inter-core communication:** Mailbox registers (16× 16-bit) pass Vbus setpoint, power commands, fault status, and telemetry between cores with deterministic latency.

Link to [[06-dsPIC33CH Controller Architecture]] for detailed register allocation and ISR timing analysis.

### 5.2 Control Loops

```
                    ┌──────────────────────────────────────────────┐
                    │      Supervisory (master core)               │
                    │  State machine, CAN-FD protocol,             │
                    │  CC/CV outer loop, thermal management        │
                    └──────────┬──────────────────┬────────────────┘
                               │                  │
                  ┌────────────▼──────┐  ┌────────▼─────────────┐
                  │  Slave Core       │  │  Master Core          │
                  │  PFC dq loops     │  │  DAB phase-shift      │
                  │  DC bus regulation│  │  command per phase     │
                  │  Grid PLL         │  │  Current sharing       │
                  │  Vbus setpoint rx │  │  ZVS monitoring        │
                  └───────────────────┘  └───────────────────────┘
```

- **PFC (slave core):** dq-frame current control with grid voltage feedforward. Outer voltage loop regulates DC bus to commanded setpoint (700–920 V). PLL tracks grid frequency (45–65 Hz). Bus voltage setpoint received from master core via mailbox.
- **DC bus setpoint (master core):** Adjusted dynamically based on DAB output demand to optimize phase-shift angle — keeping V1/V2 near n minimizes circulating current and ensures ZVS across the output voltage range.
- **DAB (master core):** Outer CC/CV loop outputs a phase-shift command φ (not a frequency command as in LLC). Inner current loops per phase maintain balanced power sharing. ZVS is monitored via drain-source voltage sensing; dead-time is adjusted if ZVS loss is detected.

## 6. Semiconductor Bill of Materials

| Function | Part Number | Spec | Qty | Vendor |
|----------|-------------|------|-----|--------|
| PFC Module | MSCSM120VR1M16CTPAG | 1200 V, 171 A triple Vienna | 1 | Microchip |
| DAB Primary MOSFETs | MSC080SMA120B | 1200 V, 80 mΩ, TO-263-7 | 12 | Microchip |
| DAB Secondary MOSFETs | MSC080SMA120B | 1200 V, 80 mΩ, TO-263-7 | 12 | Microchip |
| PFC Gate Drivers | TBD (isolated, 6 ch) | SiC-compatible, UVLO/DESAT | 3 (dual-ch) | TBD |
| DAB Gate Drivers | TBD (isolated, 24 ch) | SiC-compatible, UVLO/DESAT | 12 (dual-ch) | TBD |
| Controller | dsPIC33CH512MP506 | Dual-core, 100 MIPS, 8 HS-PWM | 1 | Microchip |
| CAN-FD Transceiver | ATA6563 or MCP2562FD | CAN-FD 8 Mbps | 1 | Microchip |

> [!note] BOM Simplification vs. LLC
> The DAB topology eliminates the LLC resonant capacitor bank (~216× MLCCs) and replaces 6 secondary rectifier diodes with 12 active MOSFETs (MSC080SMA120B). While the MOSFET count increases, the total passive component count drops significantly, and the active secondary enables future V2G capability.

## 7. Expected Performance

| Metric | Spec | Expected |
|--------|------|----------|
| PFC efficiency | — | >98.5% (MSCSICPFC/REF5: 98.6%) |
| DAB efficiency (300–1000 V) | — | >98% peak, >97% across range |
| System efficiency | >96% | ~96.5–97% |
| Power factor | ≥0.99 | >0.995 |
| THDi | ≤5% | <3% |
| Output ripple | <0.5% RMS | <0.3% (3-phase interleaving) |
| Standby power | <8 W | <5 W (phase-shift to zero + PFC sleep) |
| Soft start time | ≤6 s | ~3–4 s |
| Power density | ~7 kW/L | 6–6.5 kW/L |

## 8. Risk Assessment

| Risk | Severity | Likelihood | Mitigation |
|------|----------|------------|------------|
| DAB efficiency below 300 V output | Low | Medium | Active bus adjustment; power derated anyway |
| DAB control complexity (SPS→DPS/TPS) | Medium | Medium | Start with SPS; staged firmware maturation |
| MSCSM120VR1M16CTPAG single-source risk | Medium | Low | Module is 62 mm standard; discrete fallback possible |
| EMI compliance (EN 55032) with 140 kHz PFC | Medium | Low | Higher switching freq moves harmonics above critical band |
| dsPIC33CH learning curve (from STM32) | Medium | Medium | Microchip reference firmware; MCC code generation |
| ZVS loss at light load (DAB) | Low | Medium | Dead-time optimization; future DPS modulation |
| 24 SiC MOSFETs thermal management | Medium | Medium | TO-263-7 thermal pads; forced-air duct design |
| Transformer DC bias in DAB | Low | Low | Series DC blocking capacitor per phase |

## 9. Reference Documents

| Resource | Source |
|----------|--------|
| [[01-3-Phase PFC Topology Selection]] | PFC trade study |
| [[02-DC-DC Topology Trade Study]] | DC-DC trade study (updated §7 for DAB selection) |
| [[05-Commercial Reference Designs Survey]] | Vendor reference design survey |
| [[10-Microchip Vienna PFC Reference Design]] | MSCSICPFC/REF5 analysis |
| [[08-Microchip DAB Reference Design]] | DS70005603 11 kW DAB demo analysis |
| [[03-Microchip SiC Device Selection]] | SiC MOSFET and module selection rationale |
| [[06-dsPIC33CH Controller Architecture]] | Dual-core controller design |
| [MSCSICPFC/REF5 — Microchip Vienna PFC](https://www.microchip.com/en-us/development-tool/MSCSICPFC-REF5) | Microchip Vienna PFC reference design |
| [DS70005603 — 11 kW DAB Demo](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ApplicationNotes/ApplicationNotes/DS70005603.pdf) | Microchip DAB reference design application note |
| [MSCSM120VR1M16CTPAG Datasheet](https://www.microchip.com/en-us/product/MSCSM120VR1M16CTPAG) | Triple Vienna SiC module |
| [MSC080SMA120B Datasheet](https://www.microchip.com/en-us/product/MSC080SMA120B) | 1200 V, 80 mΩ SiC MOSFET |
| [dsPIC33CH512MP506 Datasheet](https://www.microchip.com/en-us/product/dsPIC33CH512MP506) | Dual-core motor/power controller |

## 10. Next Steps

- [ ] DAB magnetics design — transformer (n ≈ 1.0, square-wave excitation), series inductance (~50 µH), DC blocking caps → [[02-Magnetics Design]]
- [ ] Thermal budget — loss breakdown for 24× TO-263-7 MOSFETs + module, cooling strategy → [[04-Thermal Budget]]
- [ ] Control firmware — dsPIC33CH dual-core partition, PFC slave, DAB master, CAN-FD → [[06-Firmware Architecture]]
- [ ] EMI filter design — input filter for EN 55032 Class B at 140 kHz switching → [[05-EMI Filter Design]]
- [ ] Detailed BOM and cost analysis (DAB vs. LLC cost comparison) → [[07-BOM and Cost Analysis]]
- [ ] PCB layout — DAB full-bridge power loops, gate drive routing for 24 MOSFETs → [[08-PCB Layout]]
- [ ] Power-on sequence — DAB soft-start (φ ramp), pre-charge, contactor timing → [[09-Power-On Sequence]]
- [ ] DAB phase-shift modulation study — SPS baseline, DPS/TPS roadmap → [[10-DAB Modulation Strategy]]

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft (Vienna + LLC, ST components) |
| 1.0 | 2026-02-23 | Manas Pradhan | Major rewrite: migrated to Microchip SiC + 3-phase interleaved DAB topology with dsPIC33CH512MP506 controller |
