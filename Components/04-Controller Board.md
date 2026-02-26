---
tags: [pdu-micro, components, PIM, dspic, can]
created: 2026-02-23
updated: 2026-02-26
---

# Custom PIM + Carrier Components (Replaces CTRL-01)

> [!note] Architecture Update (2026-02-26)
> The custom Controller board (CTRL-01) has been replaced by **two custom PIM-equivalent modules** plus carrier components distributed across the PFC and DAB boards. A single custom PIM design serves both PFC and DAB roles — it is a drop-in replacement for the Microchip MA330049 dev board, using the same Samtec MECF-30-01-L-DV-WT card-edge interface but routing all 8 slave PWM generators (including PG5, which the COTS MA330049 omits) to the gold fingers.

**Former board:** CTRL-01 — 120 × 100 mm, 4-layer, 1 oz (eliminated)
**Replacement:** 2× custom PIM-equivalent (51 × 38.5 mm) + carrier components on PFC-02 and DAB-02

---

## 1. Custom PIM-Equivalent — On-Board Components (×2)

Each custom PIM module contains the following components:

| # | Component | Part Number / Spec | Qty/PIM | Unit @100 | Notes |
|---|-----------|-------------------|---------|-----------|-------|
| 1 | dsPIC33CH512MP506 | TQFP-64 | 1 | $8.00 | Same MCU as COTS MA330049 |
| 2 | 3.3V LDO | MCP1802T-3302I/OT (or equiv) | 1 | $0.45 | 3.3V from 5V input, SOT-23-5 |
| 3 | Crystal oscillator | 8 MHz, ±30 ppm, 3.2×2.5 mm | 1 | $0.50 | Same as MA330049 spec |
| 4 | Load capacitors | 22 pF C0G, 0402 | 2 | $0.03 | Crystal load caps |
| 5 | Decoupling caps | 1 µF / 10V X7R, 0402 | 4 | $0.05 | VDD pins (4 total) |
| 6 | Bulk capacitor | 10 µF / 10V X5R, 0603 | 1 | $0.08 | 5V input bulk |
| 7 | ICSP header | 1×6, 2.54 mm, male | 1 | $0.30 | Master core programming |
| 8 | User LED | 0402 red + 1kΩ resistor | 1 | $0.07 | Power/status indicator |
| 9 | MCLR pull-up + cap | 10kΩ + 100 nF, 0402 | 1 | $0.05 | Reset circuit |
| 10 | Series resistors (PWM) | 75Ω, 0402 (×16 for PG1-PG8) | 16 | $0.02 | Signal integrity, matches MA330049 |
| 11 | Series resistors (GPIO) | 270Ω, 0402 (×14 digital I/O) | 14 | $0.02 | Signal integrity, matches MA330049 |
| 12 | Series resistors (analog) | Per-channel RC filter, 0402 | 17 | $0.02 | Matches MA330049 analog filtering |
| 13 | Filter capacitors (analog) | Various pF, C0G/X7R, 0402 | 17 | $0.03 | Anti-alias per analog channel |
| 14 | PCB fabrication | 4L, ENIG, gold fingers, 51×38.5 mm | 1 | $5.00 | Panelized; gold-finger edge connector |
| | **Custom PIM unit cost** | | | **$17.50** | |

**2× Custom PIM cost @100: $35.00** (vs $120.00 for 2× COTS MA330049 — **saves $85.00/module**)

> [!tip] Single Design, Dual Role
> The same custom PIM board is used for both the PFC PIM and DAB PIM. All 8 slave PWM generators (PG1–PG8) are routed to the gold-finger edge, so PG5 (missing on the COTS MA330049) is available for the DAB. The PFC PIM simply leaves PG4–PG8 unused. Firmware determines the role — no hardware variants needed.

---

## 2. Carrier Components (on PFC-02 and DAB-02 boards)

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Location | Notes |
|---|-----------|-------------------|-----|-----------|----------|----------|-------|
| 1 | Card-edge socket | **Samtec MECF-30-01-L-DV-WT** | 2 | $8.00 | $16.00 | PFC + DAB | 60-pin, 1.27 mm pitch |
| 2 | CAN-FD transceiver | **MCP2562FD** | 2 | $1.80 | $3.60 | PFC + DAB | SOIC-8, 8 Mbps |
| 3 | 24V→5V DC-DC | **R-78E5.0-0.5** (RECOM) | 2 | $3.50 | $7.00 | PFC + DAB | SIP-3, 0.5A, powers PIM + CAN xcvr |
| 4 | Fan buck converter | **K7812MT-500R3** | 1 | $4.50 | $4.50 | PFC board | 24V→12V, 0.5A, fans only |
| 5 | Voltage sense resistors | 10k/100k/27k/22k/68k/150k ±1%, 0402 | 8 | $0.17 | $1.36 | PFC board | Aux rail dividers AN9–AN12 |
| 6 | Anti-alias filter caps | 10nF / 16V X7R, 0402 | 4 | $0.05 | $0.20 | PFC board | fc ≈ 16 kHz, AN9–AN12 |
| 7 | DIP switch (3-bit) | 3-position SMD | 1 | $0.50 | $0.50 | PFC board | Module ID |
| 8 | CAN termination | 120Ω, 0402 + solder jumper | 2 | $0.10 | $0.20 | PFC + DAB | Selectable termination |
| 9 | CAN connector (external) | Molex Micro-Fit 3.0, 4-pin | 2 | $1.00 | $2.00 | PFC (rear) + DAB (front) | CANH/CANL/GND/Shield |
| 10 | Decoupling / misc passives | MLCCs, pull-ups, ESD | 1 lot | $3.00 | $3.00 | Both boards | ~20 placements |

| | **Carrier subtotal** | | | | **$38.36** | | |

---

## 3. Combined PIM + Carrier Cost

| Item | Qty | @100 (USD) | @500 (USD) |
|------|-----|-----------|-----------|
| Custom PIM-equivalent modules | 2 | $35.00 | $25.00 |
| Carrier components (on power boards) | — | $38.36 | $28.00 |
| **PIM + Carrier Total** | | **$73.36** | **$53.00** |

---

## 4. Eliminated Components (from former CTRL-01)

| Component | Reason | Savings @100 |
|-----------|--------|-------------|
| QCA7000 PLC modem | OCPP/ISO 15118 handled by external SECC | −$5.00 |
| W5500 Ethernet (if any) | Same — external SECC | −$3.00 |
| B2405S-2WR3 (24V→5V isolated) | PIM has on-board 3.3V regulator; R-78E5.0-0.5 replaces | −$4.50 |
| TPS7A2033 (5V→3.3V LDO) | PIM has on-board LDO | −$1.50 |
| OPA2376 (2×) | ADC front-ends now on power boards | −$3.00 |
| Controller PCB fab (4L, 120×100mm) | Board eliminated | −$12.00 |

---

## 5. Cost Comparison

| Item | Former CTRL-01 @100 | Custom Dual-PIM @100 | Delta |
|------|---------------------|---------------------|-------|
| Components | $48.40 | $73.36 | +$24.96 |
| PCB fabrication (CTRL-01) | $12.00 | $0 (carrier on existing boards) | −$12.00 |
| Eliminated harnesses (S1, S2, S5) | $8.00 | $0 | −$8.00 |
| New CAN internal wire + S4' harness | $0 | $5.00 | +$5.00 |
| W5500 + QCA7000 eliminated | included above | $0 | −$12.00 |
| **Net delta per module** | | | **−$2.04** |

> [!tip] Cost Parity Achieved
> With custom PIM-equivalent modules ($17.50 each vs $60 COTS), the dual-PIM architecture reaches **cost parity** with the former CTRL-01 while eliminating PWM signal harnesses, resolving the PG shortage, enabling independent firmware development, and providing field-replaceable controller modules.

---

## 6. Related Notes

- [[MA330049-PIM-Evaluation]] — PIM evaluation, pinout verification, PG5 finding
- [[07-Total Component Cost]] — BOM rollup
- [[00-Board Partitioning]] — Board architecture with dual PIMs
- [[02-PFC Board]] — PFC board components (hosts PFC PIM carrier components)
- [[03-DAB Board]] — DAB board components (hosts DAB PIM carrier components)

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-23 | Manas Pradhan | Initial draft — CTRL-01 components |
| 0.2 | 2026-02-24 | Manas Pradhan | Added aux voltage sense components |
| 0.3 | 2026-02-24 | Manas Pradhan | Aux PSU eliminated, power from 24V bus |
| 0.4 | 2026-02-26 | Manas Pradhan | CTRL-01 eliminated: replaced with dual MA330049 PIMs + carrier components |
| 0.5 | 2026-02-26 | Manas Pradhan | **Custom PIM-equiv replaces COTS MA330049** for both PFC and DAB. Full BOM for custom PIM ($17.50 each vs $60 COTS). PG5 routed to edge connector. Cost parity with former CTRL-01 achieved (−$2.04 net delta). |
