---
tags: [pdu, dsPIC33CH, controller, Microchip, firmware, dual-core]
created: 2026-02-23
aliases: [dsPIC33CH Architecture, dsPIC33CH512MP506, dsPIC33CH Controller Architecture]
---

# dsPIC33CH Controller Architecture

> [!warning] Archived (Rev 0.9 / Rev 1.0) — historical record
> The dsPIC33CH512MP506 is **no longer used** anywhere in the project. Rev 0.9 (2026-04-21) migrated the PFC controller to **dsPIC33AK** per Microchip MSCSICPFC/REF5 (DS50002952B). Rev 1.0 (2026-04-22) migrated the DC-DC controller to **4× dsPIC33CK256MP506** (1× supervisor + 3× per-leg slaves) per the 3-leg interleaved DAB architecture (DS70005603A). This note is retained as a historical record of the dsPIC33CH evaluation; see [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/research/PFC/10-Microchip Vienna PFC Reference Design]] for the current PFC controller and [[16-dsPIC33CK Controller Architecture]] for the current DC-DC controller.

> [!note] Migration Context (historical)
> This note originally evaluated the **dsPIC33CH512MP506** as a replacement for the STM32G474RE in the [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture|PDU firmware architecture]]. The dual-core DSP architecture offered a natural partitioning of PFC and DAB control loops onto independent cores.

> [!important] Architecture Update (Rev 0.8)
> As of Rev 0.8, the dsPIC33CH512MP506 was used **only for the PFC stage** (DC-DC moved to dsPIC33CK256MP506 single-core). Both have since been superseded — see top banner.

## dsPIC33CH512MP506 Overview

The dsPIC33CH512MP506 is a **dual-core digital signal controller** from Microchip, purpose-built for high-performance digital power conversion.

| Parameter | Value |
|-----------|-------|
| **Architecture** | Dual-core 16-bit DSP (modified Harvard) |
| **Master core** | dsPIC33CH main core, 100 MIPS, 90 MHz |
| **Slave core** | Dedicated DSP core, 100 MIPS, independent operation |
| **Flash (master)** | 512 KB |
| **Flash (slave)** | 24 KB |
| **RAM (master)** | 48 KB |
| **RAM (slave)** | 4 KB |
| **Package** | 64-pin TQFP and QFN options |
| **Operating voltage** | 3.0–3.6 V |
| **Temperature range** | -40°C to +125°C (extended automotive grade) |

The two cores execute **independent firmware images** from separate flash regions. The slave core boots from its own 24 KB flash and operates autonomously once started by the master. This eliminates ISR priority conflicts between the PFC and DAB control loops — the primary scheduling challenge in the single-core STM32G474RE design.

Each core has its own interrupt controller, timers, and dedicated ADC, making the dsPIC33CH effectively two microcontrollers on a single die with a high-speed inter-core communication channel.

## High-Speed PWM (HS-PWM) Module

The HS-PWM module is the most critical peripheral for the PDU application.

### Key Specifications

- **8 PWM generators** (PG1–PG8)
- **250 ps resolution** derived from a 4 GHz auxiliary clock base
- Each generator produces **complementary outputs** (PGxH, PGxL) with programmable dead time
- **Independent period, duty cycle, and phase** registers per generator
- **Hardware fault inputs** per generator (FLTx) — sub-nanosecond response
- **Trigger outputs** for ADC synchronization (each PG can trigger ADC sampling at configurable points within the PWM cycle)

### Supported PWM Modes

| Mode | Description | PDU Use |
|------|-------------|---------|
| **Complementary** | PGxH and PGxL are inverted with dead time | Vienna PFC half-bridges |
| **Push-pull** | Alternating outputs per cycle | Not used |
| **Independent** | PGxH and PGxL driven independently | DAB full-bridge legs |
| **Center-aligned** | Symmetric PWM around center point | PFC for reduced harmonic content |

### PDU-Critical Capabilities

- Dead time is programmable in 250 ps increments — essential for SiC MOSFET gate drive timing where 50–150 ns dead times are typical
- Each PG's phase register allows precise phase shifting relative to a master timebase — this directly implements **phase-shift modulation** for the DAB converter
- At 100–200 kHz switching frequency with 250 ps resolution, the phase register provides **>20,000 discrete phase steps**, yielding excellent output voltage/power resolution
- Hardware fault blanking prevents false trips during switching transitions

## Resource Mapping for PDU

### PWM Generator Allocation

Mapping the 8 available PWM generators to the PDU's two power stages requires careful planning.

#### Slave Core — Vienna PFC (PG1, PG2, PG3)

| Generator | Function | Outputs |
|-----------|----------|---------|
| PG1 | Phase A half-bridge | PG1H, PG1L → SiC gate drivers |
| PG2 | Phase B half-bridge | PG2H, PG2L → SiC gate drivers |
| PG3 | Phase C half-bridge | PG3H, PG3L → SiC gate drivers |

- **Switching frequency:** 140 kHz
- **Modulation:** Space vector modulation (SVM) or carrier-based sinusoidal PWM
- Slave ADC triggers synchronized to PG1/PG2/PG3 center points for mid-cycle current sampling
- The slave core runs the PFC current and voltage control loops in a single high-priority ISR triggered by the PWM period interrupt

#### Master Core — 3-Phase DAB DC-DC (PG4–PG8+)

Each DAB phase requires **two full H-bridges** (primary + secondary), and each H-bridge needs **2 complementary PWM pairs** (4 switches). However, with phase-shift modulation the two legs of each H-bridge can share a single PG in complementary mode if the duty cycle is fixed at 50%.

| Generator | Function |
|-----------|----------|
| PG4 | DAB Phase A — primary H-bridge |
| PG5 | DAB Phase A — secondary H-bridge |
| PG6 | DAB Phase B — primary H-bridge |
| PG7 | DAB Phase B — secondary H-bridge |
| PG8 | DAB Phase C — primary (or shared) |

**Total requirement:** 3 PG (PFC) + 6 PG (DAB) = **9 PG needed**, but only **8 available**.

#### Resolution Strategy

Several approaches can resolve the PG shortfall:

1. **Reduce PFC PG count:** The Vienna rectifier can operate with 2 PGs using PWM override modes, where the third phase is reconstructed. This frees PG3 for DAB use, giving 2 (PFC) + 6 (DAB) = 8 PG total.
2. **Master + slave PG coordination:** Assign some DAB PGs to the slave core alongside PFC, using inter-core synchronization. This adds complexity but keeps all 3 PFC PGs.
3. **Shared secondary PG:** For the 3-phase DAB, use a single PG for the secondary side common leg, reducing DAB to 4–5 PGs. This depends on the specific DAB topology (Y-connected vs. delta).

> [!tip] Recommended Approach
> Option 1 (reduce PFC to 2 PG) is the simplest. At 140 kHz with SVM, two PGs can drive all three Vienna legs if the third phase is synthesized by software override during the appropriate 60° sector. This is a well-documented technique in Microchip's [[Microchip Vienna PFC Reference Design|AN1517 reference design]].

#### Phase-Shift Resolution Analysis

For the DAB converter operating at 100–200 kHz:

| Switching Freq | Period | Phase Steps (250 ps) | Resolution |
|---------------|--------|---------------------|------------|
| 100 kHz | 10 µs | 40,000 | 0.0025% |
| 150 kHz | 6.67 µs | 26,667 | 0.00375% |
| 200 kHz | 5 µs | 20,000 | 0.005% |

This resolution is more than adequate for precise power delivery control in the DAB stage. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/08-Microchip DAB Reference Design]] for reference implementation details.

## ADC Subsystem

Each core has a **dedicated ADC module**, enabling simultaneous sampling of PFC and DAB measurements without contention.

### Master ADC (DAB Measurements)

- Up to 4 sample-and-hold circuits
- 12-bit resolution, 3.5 Msps aggregate throughput
- PWM-triggered sampling synchronized to DAB switching

| Channel | Measurement | Sample Rate |
|---------|-------------|-------------|
| AN0–AN2 | DAB primary currents (3 phases) | Per-cycle (100–200 kHz) |
| AN3–AN5 | DAB secondary currents (3 phases) | Per-cycle |
| AN6 | Output voltage (to vehicle) | Per-cycle |
| AN7 | Output current (to vehicle) | Per-cycle |

### Slave ADC (PFC Measurements)

- Dedicated ADC for the slave core
- 12-bit resolution
- PWM-triggered at PFC switching center

| Channel | Measurement | Sample Rate |
|---------|-------------|-------------|
| AN0–AN2 | Phase currents (A, B, C) | Per-cycle (140 kHz) |
| AN3–AN5 | Phase voltages (A, B, C) | Per-cycle or subsampled |
| AN6 | DC bus voltage | Per-cycle |
| AN7 | NTC temperature | 1 kHz (subsampled) |

> [!warning] ADC Pin Mapping
> The slave core's ADC inputs are a subset of the total device pins. Verify that the 64-pin package exposes enough analog inputs for all required slave-side measurements. Some pins may be shared between cores and must be assigned at configuration time.

## Inter-Core Communication

The master and slave cores communicate through a **dedicated hardware interface** — there is no shared memory.

### Mailbox System

- **16 × 16-bit mailbox registers** (MSI mailboxes)
- Bidirectional: master-to-slave and slave-to-master
- Each write triggers an interrupt on the receiving core
- **Latency:** ~1–2 µs for a mailbox transfer

### Communication Protocol for PDU

| Direction | Data | Frequency |
|-----------|------|-----------|
| Master → Slave | DC bus voltage setpoint, enable/disable, mode | 1–10 kHz |
| Slave → Master | Measured bus voltage, PFC status, fault flags | 1–10 kHz |
| Slave → Master | Phase current RMS (diagnostics) | 100 Hz |
| Master → Slave | Thermal derating command | 10 Hz |

### Design Considerations

- All inter-core data is passed through **explicit message passing** — no shared variables
- Use a structured protocol: message ID + payload + CRC for robustness
- The slave PFC loop must not block waiting for mailbox data; use double-buffered local copies
- Master monitors slave heartbeat; if missed, master forces system shutdown

## CAN-FD Peripheral

| Parameter | Value |
|-----------|-------|
| **Standard** | CAN 2.0B + CAN-FD |
| **Data rate** | Up to 8 Mbps (FD data phase) |
| **Message buffers** | Up to 32 |
| **Hardware filtering** | Acceptance mask/filter per buffer |
| **DMA support** | Yes — zero-copy TX/RX |

### PDU CAN Bus Usage

- **Inter-module stacking:** 5 PDU modules on a shared CAN bus → 150 kW
- **Master arbitration:** One module elected as bus master; others follow current-sharing commands
- **Current sharing protocol:** Retain existing protocol structure from the STM32 design
- **Telemetry:** Module status, temperatures, fault codes reported periodically

> [!note] Single CAN-FD Port
> The dsPIC33CH has only **1 CAN-FD peripheral** compared to the STM32G474RE's 3× FDCAN. If the system requires separate CAN buses (e.g., inter-module + vehicle diagnostics), an external CAN transceiver with protocol bridge or a second CAN controller (MCP2518FD) may be needed.

## Comparison: dsPIC33CH vs STM32G474RE

| Feature | STM32G474RE | dsPIC33CH512MP506 |
|---------|-------------|-------------------|
| **Architecture** | ARM Cortex-M4F, single core | Dual-core DSP (master + slave) |
| **Clock** | 170 MHz | 90 + 90 MHz (200 MIPS total) |
| **PWM** | HRTIM: 6 timing units, 184 ps | HS-PWM: 8 generators, 250 ps |
| **PWM resolution** | 184 ps (5.4 GHz) | 250 ps (4 GHz) |
| **ADC** | 5× 12-bit, 4 Msps | Dedicated ADC per core |
| **DAC** | 3× 12-bit | 3× 12-bit |
| **CAN** | FDCAN ×3 | CAN-FD ×1 |
| **Comparators** | 7× analog + blanking | 4× comparators + blanking |
| **Flash** | 512 KB | 512 + 24 KB |
| **RAM** | 128 KB | 48 + 4 KB |
| **FPU** | Single-precision hardware | No FPU (fixed-point DSP instructions) |
| **Debug** | SWD (ST-Link) | ICSP (PICkit / ICD) |
| **Ecosystem** | STM32CubeIDE, HAL | MPLAB X, MCC (Melody) |
| **PWM fault inputs** | HRTIM FLT1–6, hardware | PCI/FLT per PG, hardware |

## What's Gained

Migrating to the dsPIC33CH provides the following advantages:

1. **True dual-core independence:** PFC and DAB control loops execute on separate cores with zero ISR timing conflicts. No priority inversion, no jitter from competing interrupts. This is the single biggest architectural improvement.
2. **More PWM generators:** 8 PGs vs. 6 HRTIM timing units gives more flexibility for complex multi-phase topologies. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]] for how this influences converter architecture.
3. **Proven Microchip power reference designs:** Microchip provides complete reference firmware for both [[Microchip Vienna PFC Reference Design|Vienna PFC]] and [[Microchip DAB Reference Design|DAB converters]] on dsPIC33CH, reducing development risk significantly.
4. **Unified Microchip ecosystem:** SiC MOSFETs (Microchip acquired Microsemi/Silicone Power), gate drivers, controller, and development tools all from a single vendor. Simplified supply chain and technical support.
5. **Hardware DSP instructions:** Single-cycle MAC, barrel shifter, and divide — optimized for control loop math even without an FPU.

## What's Lost

The migration comes with trade-offs:

1. **No floating-point unit:** The dsPIC33CH uses **fixed-point Q15/Q16 arithmetic**. All control algorithms (PI controllers, Park/Clarke transforms, SVPWM) must be implemented in fixed-point. This increases development effort and requires careful scaling analysis to avoid overflow/underflow.
2. **ARM ecosystem familiarity:** The STM32/ARM Cortex-M ecosystem has a larger community, more third-party libraries, and wider developer familiarity. Hiring and onboarding may be more difficult.
3. **Fewer CAN peripherals:** STM32 offered 3× FDCAN; dsPIC33CH has only 1. Multi-bus architectures need external CAN controllers.
4. **Reduced RAM:** 52 KB total (48+4) vs. 128 KB. Lookup tables, waveform buffers, and logging must be carefully sized. The slave core's 4 KB RAM is particularly constrained.
5. **Slightly lower PWM resolution:** 250 ps vs. 184 ps — a 36% difference. In practice this is **marginal**: at 100 kHz, the STM32 gives 54,348 steps vs. 40,000 for dsPIC33CH. Both are more than sufficient for SiC gate timing.
6. **Fewer analog comparators:** 4 vs. 7 — may require external comparators for cycle-by-cycle overcurrent protection on all phases if internal comparators are insufficient.

## MPLAB X + MCC Toolchain Notes

### Development Environment

| Tool | Details |
|------|---------|
| **IDE** | MPLAB X (free, cross-platform: Windows/macOS/Linux) |
| **Compiler** | XC16 (free tier with -O1; paid license for -O3 optimization) |
| **Code configurator** | MCC Melody (generates peripheral init code via GUI) |
| **Debugger/programmer** | PICkit 4 or ICD 4 (ICSP interface, not SWD) |
| **Simulator** | MPLAB X integrated simulator for algorithm development |

### MCC Melody for dsPIC33CH

MCC Melody is the current-generation code configurator for dsPIC33CH devices. Key features:

- **Power Board Visualizer:** Graphical PWM configuration tool — draw the power stage topology and MCC generates the PWM register configuration
- **Dual-core project management:** Generates separate project configurations for master and slave cores
- **Peripheral driver generation:** Clock, ADC, PWM, CAN-FD, GPIO, UART — all configurable through GUI
- **Pin manager:** Visual pin assignment with conflict detection between master and slave core peripherals

### Workflow Differences from STM32CubeIDE

| Aspect | STM32CubeIDE | MPLAB X + MCC |
|--------|-------------|---------------|
| **Code generation** | CubeMX (integrated) | MCC Melody (plugin) |
| **HAL style** | Thick HAL with callbacks | Thin PLIB (peripheral library) drivers |
| **RTOS** | FreeRTOS (common) | Bare-metal typical for power; FreeRTOS available |
| **Debug probe** | ST-Link (SWD, ~$10) | PICkit 4 (ICSP, ~$60) |
| **Optimization** | GCC -O2 free | XC16 -O3 requires paid license |

### Fixed-Point Math Library

Microchip provides `libq` and `libdsp` for dsPIC:

- **Q15 format:** 1.15 fixed-point (range: -1.0 to +0.999969)
- **Q16 format:** 16.16 fixed-point (range: -32768.0 to +32767.999985)
- Single-cycle MAC operations for PI controllers and filters
- Pre-built functions: `sin`, `cos`, `atan2`, `sqrt`, FIR/IIR filters, PID
- Clarke/Park transforms available in Microchip's motor control library (applicable to Vienna PFC)

> [!tip] Fixed-Point Migration Strategy
> Port the STM32's floating-point control algorithms to Q15/Q16 incrementally. Start with the PI controllers (simplest), then Park/Clarke transforms, then SVPWM. Use MPLAB X simulator to verify numerical equivalence before hardware testing.

## References

- Microchip dsPIC33CH512MP506 Datasheet (DS70005371)
- Microchip AN1517: 3-Phase Vienna PFC Reference Design
- Microchip AN-DS50002952: 30 kW Vienna PFC Reference Design
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/PFC/10-Microchip Vienna PFC Reference Design]]
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/DAB/08-Microchip DAB Reference Design]]
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/06-Firmware Architecture]]
- [[__Workspaces/Energy/PDU/PDU-Micro-30KW/PDU-Micro-30KW-Spec/docs/Common/01-Topology Selection]]

---

## Revision History

| Date | Author | Changes |
|------|--------|---------|
| 2026-02-23 | M. Pradhan | Initial creation — dsPIC33CH architecture evaluation for PDU migration |
