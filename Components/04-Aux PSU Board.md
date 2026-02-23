---
tags: [pdu-micro, components, aux-psu, power-supply]
created: 2026-02-23
---

# Aux PSU Board Components (AUX-PSU-01)

**Board:** 100 × 80 mm, 4-layer, 1 oz (2 oz power traces), FR4, ENIG
**Function:** Multi-output isolated flyback converter providing all low-voltage rails

---

## 1. Output Rails

| Rail | Voltage | Current | Domain | Load |
|------|---------|---------|--------|------|
| VDRV_AC | +18 V | 0.5 A | Isolated | AC-Entry gate drivers |
| VNEG_AC | −5 V | 0.2 A | Isolated | AC-Entry negative gate bias |
| VDRV_DC | +18 V | 0.5 A | Isolated | DC-DC gate drivers |
| VNEG_DC | −5 V | 0.2 A | Isolated | DC-DC negative gate bias |
| Logic | +5 V | 1.0 A | Logic | Controller board, sensors |
| MCU | +3.3 V | 0.5 A | Logic | dsPIC, CAN, PLC |
| Fan | +12 V | 2.0 A | — | 3× PWM fans |
| Standby | +3.3 V | 50 mA | Standby | Wake-on-CAN, watchdog |

**Total auxiliary power: ~35 W**

---

## 2. Components

| # | Component | Part Number / Spec | Qty | Unit @100 | Ext @100 | Notes |
|---|-----------|-------------------|-----|-----------|----------|-------|
| 1 | Aux SMPS module | 12 V / 24 V input, 35 W enclosed | 1 | $18.00 | $18.00 | Upsized from 30 W for 15 gate drivers |
| 2 | Misc passives | Output caps, inductors, feedback dividers | 1 lot | $3.00 | $3.00 | ~30 placements |

---

## 3. Component Count Summary

| Category | Unique Parts | Total Qty | Cost @100 |
|----------|-------------|-----------|-----------|
| SMPS module | 1 | 1 | $18.00 |
| Passives / misc | 1 | ~30 | $3.00 |
| **Aux PSU Total** | **2** | **~31** | **$21.00** |

| Volume | Board Cost |
|--------|-----------|
| @100 | $21.00 |
| @500 | $17.00 |

---

## 4. PCB Cost

| Item | @100 | @500 |
|------|------|------|
| Aux PSU PCB fab (4L, 1 oz, 100×80 mm) | Included in assembly lot | — |

---

## 5. Related Notes

- [[03-Controller Board]] — Logic rails consumer
- [[01-AC-Entry Board]] — VDRV_AC / VNEG_AC consumer
- [[02-DC-DC Board]] — VDRV_DC / VNEG_DC consumer
