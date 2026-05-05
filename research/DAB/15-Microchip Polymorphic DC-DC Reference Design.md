---
tags: [pdu-micro, research, dc-dc, polymorphic, reference-design, microchip, archived]
created: 2026-03-12
updated: 2026-04-22
status: ARCHIVED (Rev 1.0 — Polymorphic DC-DC replaced by 3-leg interleaved DAB)
---

# Microchip Polymorphic 30 kW DC-DC Reference Design (ARCHIVED)

> [!warning] ARCHIVED — Rev 1.0 Supersedes
> This note describes the Microchip **Polymorphic** DC-DC reference design (DS00005741A) that was the basis of the Rev 0.8/0.9 PDU-Micro DC-DC stage (DCDC-01 board). **Rev 1.0 (2026-04-22)** replaces the Polymorphic topology with a **3-leg interleaved Dual Active Bridge** per Microchip **DS70005603A** (11 kW DAB Demo, 2025). The Polymorphic reference is no longer used for PDU-Micro.
>
> Reasons for Rev 1.0 migration:
> - **800 V-class EV coverage** requires output to 900 V; Polymorphic topped out at 650 V.
> - **V2G-ready hardware** requires active secondary (Polymorphic uses passive SiC Schottky diodes).
> - **Degraded-mode operation (N-1 leg)** requires per-leg modularity; Polymorphic is single-leg.
> - Microchip's **DS70005603A (2025)** released a turnkey DAB per-leg that removes the custom-DAB risk that originally made Polymorphic attractive.
>
> Authoritative DC-DC reference for Rev 1.0 → [[17-Microchip 11kW DAB Reference Design]].
> Verdict reversal analysis → [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]] Rev 1.0.

> [!info] Source (historical)
> Microchip Application Note DS00005741A — 30 kW Polymorphic DC-DC Converter (superseded for PDU-Micro in Rev 1.0)

## Overview

The Microchip Polymorphic 30 kW DC-DC converter is a configurable isolated DC-DC reference design supporting multiple topologies from a single hardware platform. For the PDU-Micro application, the **Asymmetric Dual Full-Bridge** configuration is selected.

## Key Specifications

| Parameter | Value |
|-----------|-------|
| Rated Power | 30 kW continuous |
| Input Voltage | 650–750 VDC (from PFC bus) |
| Output Voltage | 150–650 VDC |
| Output Current | 0–60 A |
| Switching Frequency | 140 kHz |
| Peak Efficiency | ~97.5% |
| Topology | Asymmetric dual full-bridge (primary active, secondary diode) |
| Controller | dsPIC33CK256MP506 (single-core) |
| Isolation | 4 kV functional |
| Dimensions | ~250 × 200 mm (estimated board area) |

## Topology — Asymmetric Dual Full-Bridge

The asymmetric dual full-bridge uses:
- **Primary side:** 4× MSC025SMA120B4 SiC MOSFETs (1200 V, 25 mΩ, TO-247-4) in a full H-bridge configuration
- **Secondary side:** SiC Schottky barrier diodes (passive rectification) — eliminates need for secondary-side gate drivers and control
- **Single transformer** with integrated leakage inductance — no external series inductor required
- **PWM duty-cycle modulation** — simpler control than phase-shift, no circulating current penalty at off-design points

### Advantages over 3-Phase Interleaved DAB

| Aspect | 3-Phase Interleaved DAB | Polymorphic Asymmetric FB |
|--------|------------------------|--------------------------|
| Primary MOSFETs | 12× MSC080SMA120B | 4× MSC025SMA120B4 |
| Secondary devices | 12× MSC080SMA120B (active) | SiC Schottky diodes (passive) |
| Gate drivers | 12× MCP14700 | 4× (primary only) |
| Transformers | 3× E65/32/27 | 1× (leakage-integrated) |
| External inductors | 3× Kool Mµ 37 µH | None |
| DC blocking caps | 3× 2.2 µF film | None |
| Controller | dsPIC33CH512MP506 (dual-core) | dsPIC33CK256MP506 (single-core) |
| Modulation | Phase-shift (SPS/DPS/TPS) | PWM duty-cycle |
| Output voltage range | 150–1000 V | 150–650 V |
| Bidirectional (V2G) | Yes (active secondary) | No (diode secondary) |
| Estimated BOM cost | ~$663 | ~$350–400 |
| Part count | ~180 power components | ~60 power components |

### Trade-offs Accepted

1. **Output capped at 650 V** — excludes 800 V-class vehicles (Porsche Taycan, Hyundai Ioniq 5 800V). Acceptable: 400 V-class covers >85% of current CCS fleet
2. **No V2G** — diode secondary is unidirectional. Acceptable: V2G market is nascent; can revisit in Rev B with active secondary
3. **No interleaving ripple cancellation** — single phase means larger output filter. Acceptable: 140 kHz switching frequency compensates

## Power Stage Design

### Primary H-Bridge

- 4× MSC025SMA120B4 (1200 V, 25 mΩ, TO-247-4 with Kelvin source)
- Kelvin source pin enables clean gate drive with minimal power-loop inductance coupling
- RDS(on) = 25 mΩ → conduction loss at 30 kW: ~25 W per MOSFET pair (50 W total)
- Switching loss at 140 kHz: ~15 W per device (60 W total primary switching)
- Total primary loss: ~110 W

### Secondary Rectifier

- SiC Schottky barrier diodes (e.g., MSC050SDA120B or similar)
- Zero reverse recovery loss — key advantage of SiC Schottky
- Forward voltage Vf ≈ 1.5 V at rated current
- Conduction loss: ~90 W at 60 A output
- No gate driver, no control — passive rectification

### Transformer

- Single transformer with ~3:1 to 1:1 variable effective turns ratio (asymmetric duty)
- Integrated leakage inductance eliminates external inductor
- Core: likely ferrite (PQ or ETD series) or nanocrystalline at 140 kHz
- Core + copper loss: ~40–60 W estimated

### Estimated Efficiency Breakdown

| Loss Source | Power (W) | % of 30 kW |
|------------|-----------|-------------|
| Primary conduction | 50 | 0.17% |
| Primary switching | 60 | 0.20% |
| Secondary diode conduction | 90 | 0.30% |
| Transformer core + copper | 50 | 0.17% |
| Gate drive + control | 10 | 0.03% |
| Snubber / clamp | 15 | 0.05% |
| **Total** | **275** | **0.92%** |
| **Efficiency** | | **~97.5%** (at rated power, nominal voltage) |

## Controller — dsPIC33CK256MP506

- Single-core DSC (vs dual-core dsPIC33CH for PFC)
- 100 MIPS, 256 KB flash, 32 KB RAM
- 4× HS-PWM generators (PG1–PG4) — sufficient for single H-bridge
- 12-bit ADC with 3.5 Msps, DMA-capable
- CAN-FD peripheral for intra-module communication
- MPLAB X + MCC toolchain (same as PFC firmware)

### PWM Allocation

| Generator | Function |
|-----------|----------|
| PG1 | High-side leg A |
| PG2 | Low-side leg A |
| PG3 | High-side leg B |
| PG4 | Low-side leg B |

### Control Strategy

- **PWM duty-cycle modulation** — varies duty cycle to regulate output voltage/current
- **CC/CV outer loop** — PI compensator, bandwidth ~100 Hz
- **Inner current loop** — 2P2Z compensator, bandwidth ~5–10 kHz
- **Soft-start** — duty-cycle ramp from 0% to target over 50–100 ms
- **Light-load** — duty-cycle reduction or burst mode below ~10% load

## Firmware Architecture

- Single MPLAB X project: `pdu-dcdc-firmware`
- 6-state FSM: INIT → FAULT_CHECK → STANDBY → SOFT_START → ONLINE → FAULT
- Main loop: CAN-FD message processing, diagnostics, thermal management
- ISR: PWM interrupt at 140 kHz for inner current loop
- Background: CC/CV outer loop at 10 kHz (timer-triggered)

## Board Layout Considerations

- Reference design PCB is ~250 × 200 mm (estimated)
- 4 power MOSFETs in compact H-bridge layout — much shorter power loops than 12-MOSFET DAB
- SiC Schottky diodes on secondary — simpler thermal management (no gate drive heat)
- Single transformer placement vs 3× transformers — significant board area reduction
- dsPIC33CK in TQFP-64 package near gate drivers

## Cost Estimate (DC-DC Board)

| Category | Cost @100 | Cost @500 |
|----------|-----------|-----------|
| SiC MOSFETs (4× MSC025SMA120B4) | $100 | $80 |
| SiC Schottky diodes (4×) | $40 | $32 |
| Gate drivers (4× MCP14700) | $10 | $8 |
| Transformer (1×) | $60 | $50 |
| dsPIC33CK256MP506 | $8 | $6 |
| Output filter caps | $30 | $25 |
| Signal conditioning | $15 | $12 |
| Connectors / misc | $20 | $16 |
| PCB fabrication (6L) | $80 | $60 |
| **Total** | **~$363** | **~$289** |

**Savings vs custom 3-phase DAB:** ~$300 per module @100 (~45% reduction)

## Relevance to PDU-Micro

The Polymorphic reference design is adopted as the DC-DC stage for PDU-Micro Rev 0.8, replacing the custom 3-phase interleaved DAB. Key motivations:
1. **Lower cost** — ~$300 savings per module
2. **Faster time-to-market** — reference design reduces schematic/layout effort by ~60%
3. **Lower risk** — proven, tested design from silicon vendor
4. **Simpler firmware** — single-core, duty-cycle control, fewer PWM channels
5. **Fewer components** — 60 vs 180 power parts, dramatically simpler assembly

The 650 V output limitation is accepted as a design trade-off for this product generation.

## References

- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/14-Polymorphic vs 3-Phase DAB Comparison]]
- [[16-dsPIC33CK Controller Architecture]]
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/03-Microchip SiC Device Selection]]
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]]
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/docs/DAB/03-DAB Power Transfer Analysis|DC-DC Power Transfer Analysis]]
