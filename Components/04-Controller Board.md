---
tags: [pdu-micro, components, controller, dspic, can]
created: 2026-02-23
---

# Controller Board Components (CTRL-01)

**Board:** 120 × 100 mm, 4-layer, 1 oz all layers, FR4, ENIG
**Function:** System control, CAN-FD communication, ISO 15118 PLC, analog signal conditioning

---

## 1. Components

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 1 | Main controller | **dsPIC33CH512MP506** dual-core DSC | 1 | $8.00 | $8.00 | 200 MHz, 512 KB flash, TQFP-64, HS-PWM PG1–PG8 |
| 2 | CAN-FD transceiver | **MCP2562FD** | 1 | $1.80 | $1.80 | SOIC-8, 8 Mbps, 5V tolerant |
| 3 | PLC modem | **QCA7000** (Qualcomm) | 1 | $5.00 | $5.00 | ISO 15118 / HomePlug GreenPHY |
| 4 | Current sensors (AC) | LEM LTSR 25-NP or Allegro ACS770 | 3 | $8.00 | $24.00 | Hall-effect, one per AC phase |
| 5 | Op-amp (signal cond.) | **OPA2376** dual op-amp | 2 | $1.50 | $3.00 | ADC front-end, low offset |
| 6 | Crystal oscillator | 8 MHz, 20 ppm | 1 | $0.50 | $0.50 | dsPIC clock source |
| 7 | Decoupling / misc passives | MLCCs, pull-ups, LEDs, ESD protection | 1 lot | $5.00 | $5.00 | ~50 placements |
| 8 | Voltage sense resistors | 10k/100k/27k/22k/1kΩ ±1%, 0402 | 6 | $0.17 | $1.00 | Aux rail dividers (AN10/AN11) + AA series |
| 9 | Anti-alias filter caps | 10nF / 16V X7R, 0402 | 2 | $0.05 | $0.10 | fc ≈ 16 kHz, AN10/AN11 inputs |

---

## 2. Component Count Summary

| Category | Unique Parts | Total Qty | Cost @100 |
|----------|-------------|-----------|-----------|
| MCU + ICs | 4 | 5 | $17.80 |
| Current sensors | 1 | 3 | $24.00 |
| Passives / misc | 4 | ~60 | $6.60 |
| **Controller Total** | **9** | **~68** | **$48.40** |

| Volume | Board Cost |
|--------|-----------|
| @100 | $48.40 |
| @500 | $39.00 |

---

## 3. PCB Cost

| Item | @100 | @500 |
|------|------|------|
| Controller PCB fab (4L, 1 oz, 120×100 mm) | $12.00 | $9.00 |

---

## 4. dsPIC33CH512MP506 — Core Allocation

| Core | Function | Key Peripherals |
|------|----------|-----------------|
| **Master** | DAB control, system FSM, CAN-FD, diagnostics | HS-PWM PG1–PG4, ADC, CAN1, UART |
| **Slave** | PFC dq-frame control | HS-PWM PG5–PG8, ADC (dedicated) |

---

## 5. Alternates and Risk

| Component | Risk | Alternate | Cost Impact |
|-----------|------|-----------|-------------|
| dsPIC33CH512MP506 | Microchip supply chain | dsPIC33CK256MP506 (single-core) | −$2 |
| QCA7000 | Specialty part, Qualcomm supply | Lumissil IS2062 (HomePlug GreenPHY) | Neutral |
| MCP2562FD | Standard availability | TJA1462 (NXP) | +$0.30 |

---

## 6. Related Notes

- [[06-Architecture]] — Firmware architecture (10-state FSM)
- [[07-Total Component Cost]] — BOM rollup including distributed power modules (WDR-120-24 DIN-rail PSU)
- [[01-AC-Entry Board]] — PFC controlled by slave core
- [[02-DC-DC Board]] — DAB controlled by master core
