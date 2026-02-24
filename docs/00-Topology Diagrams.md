---
tags: [PDU, topology, Vienna, DAB, diagram, SiC, Microchip]
created: 2026-02-24
status: approved
---

# Topology Diagrams — Vienna PFC + 3-Phase Interleaved DAB

> [!summary]
> Visual topology diagrams for the two power stages of the 30 kW PDU: Vienna Rectifier PFC (AC-DC) and 3-Phase Interleaved Dual Active Bridge (DC-DC). See [[01-Topology Selection]] for design rationale and [[03-DAB Power Transfer Analysis]] for operating point verification.

> [!info] Excalidraw Diagrams
> Interactive visual versions: [[PDU Topology Overview]] (system overview) and [[DAB Single Phase Detail]] (H-bridge detail).

---

## 1. AC-DC Stage: Vienna Rectifier PFC

```
          3-Phase AC Input (260–530 VAC)
          ─────────────────────────────
              A         B         C
              │         │         │
         ┌────┴────┬────┴────┬────┴────┐
         │   EMI Filter (2-stage LC)   │
         └────┬────┴────┬────┴────┬────┘
              │         │         │
              │         │         │
    ──────────┼─────────┼─────────┼──────────────────── DC Bus + (Vbus/2)
    │         │         │         │                   │
    │    ┌────┴────┐┌───┴────┐┌───┴────┐              │
    │    │  D1a    ││  D2a   ││  D3a   │           ───┴───
    │    │  ↓  ↑   ││  ↓  ↑  ││  ↓  ↑  │           ───┬─── C_bus+
    │    │ D1b     ││ D2b    ││ D3b    │              │
    │    │    │    ││    │   ││    │   │              │
    │    │  ┌─┴─┐  ││  ┌─┴─┐ ││  ┌─┴─┐ │        ──────── DC Bus Mid (0V)
    │    │  │S1a│  ││  │S2a│ ││  │S3a│ │              │
    │    │  │ ↕ │  ││  │ ↕ │ ││  │ ↕ │ │           ───┴───
    │    │  │S1b│  ││  │S2b│ ││  │S3b│ │           ───┬─── C_bus-
    │    │  └─┬─┘  ││  └─┬─┘ ││  └─┬─┘ │              │
    │    │    │    ││    │   ││    │   │              │
    │    │  D1c    ││  D2c   ││  D3c   │              │
    │    │  ↓  ↑   ││  ↓  ↑  ││  ↓  ↑  │              │
    │    │  D1d    ││  D2d   ││  D3d   │              │
    │    └────┬────┘└───┬────┘└───┬────┘              │
    │         │         │         │                   │
    ──────────┼─────────┼─────────┼──────────────────── DC Bus - (−Vbus/2)


    MSCSM120VR1M16CTPAG — Single 62mm module contains all 3 phases:
    ┌───────────────────────────────────────────────────┐
    │  Phase A          Phase B          Phase C        │
    │  S1a─┐─S1b       S2a─┐─S2b       S3a─┐─S3b        │
    │      ├─→Mid          ├─→Mid          ├─→Mid       │
    │  D1a─┤─D1b       D2a─┤─D2b       D3a─┤─D3b        │
    │  D1c─┘─D1d       D2c─┘─D2d       D3c─┘─D3d        │
    │              (6 SiC MOSFETs + 12 SiC diodes)      │
    └───────────────────────────────────────────────────┘

    Output: DC Bus 700–920 VDC (split ±350–460V), regulated
    Control: dsPIC33CH slave core, PG1–PG3, dq-frame current loops @ 140 kHz
```


![[Pasted image 20260224004750.png]]
**Operating principle:** Each phase connects to the DC bus midpoint through a bidirectional switch pair (back-to-back MOSFETs). The diode bridges route current to the positive or negative bus rail based on the AC polarity. Three-level switching means each device blocks only Vbus/2 (~400V), reducing dV/dt and EMI.

### 1.1 Key Specifications

| Parameter | Value |
|-----------|-------|
| Topology | 3-phase Vienna rectifier (boost-type, 3-level) |
| DC bus voltage | 700–920 VDC (regulated, split ±350–460 V) |
| SiC module | MSCSM120VR1M16CTPAG (1200 V, 171 A, triple Vienna module) |
| Switching frequency | 140 kHz |
| Effective ripple frequency | 280 kHz (3-level doubling) |
| Peak efficiency | 98.6% (measured on MSCSICPFC/REF5) |
| Controller | dsPIC33CH512MP506 slave core |

---

## 2. DC-DC Stage: 3-Phase Interleaved Dual Active Bridge (DAB)

```
    DC Bus (700–920V)                                           DC Output (150–1000V)
    from Vienna PFC                                             to EV Battery
         │                                                           │
    ═════╪═══════════════════════════════════════════════════════════╪═════
         │                                                           │
         │   PHASE A (10 kW, 0° offset)                              │
         │                                                           │
         │   Primary H-Bridge         Ls     Xfmr    Secondary H-Bridge
         │   ┌───────────────┐       ┌──┐    ┌────┐  ┌───────────────┐
         ├───┤ Q1a  ┃  Q2a   ├───┬───┤47µH├──┤n=1 ├──┤ Q5a  ┃  Q6a   ├───┤
         │   │      ┃        │   │   └──┘    │    │  │      ┃        │   │
         │   │──────╋─────── │   │           │    │  │──────╋─────── │   │
         │   │      ┃        │   │   ┌──┐    │    │  │      ┃        │   │
         └───┤ Q3a  ┃  Q4a   ├───┘   │Cd├────┤    ├──┤ Q7a  ┃  Q8a   ├───┘
             └───────────────┘       └──┘    └────┘  └───────────────┘
                                    DC blk
         │                                                           │
         │   PHASE B (10 kW, 120° offset)                            │
         │                                                           │
         │   ┌───────────────┐       ┌──┐    ┌────┐  ┌───────────────┐
         ├───┤ Q1b  ┃  Q2b   ├───┬───┤47µH├──┤n=1 ├──┤ Q5b  ┃  Q6b   ├───┤
         │   │──────╋─────── │   │   └──┘    │    │  │──────╋─────── │   │
         └───┤ Q3b  ┃  Q4b   ├───┘   │Cd├────┤    ├──┤ Q7b  ┃  Q8b   ├───┘
             └───────────────┘       └──┘    └────┘  └───────────────┘
                                                                     │
         │                                                           │
         │   PHASE C (10 kW, 240° offset)                            │
         │                                                           │
         │   ┌───────────────┐       ┌──┐    ┌────┐  ┌───────────────┐
         ├───┤ Q1c  ┃  Q2c   ├───┬───┤47µH├──┤n=1 ├──┤ Q5c  ┃  Q6c   ├───┤
         │   │──────╋─────── │   │   └──┘    │    │  │──────╋─────── │   │
         └───┤ Q3c  ┃  Q4c   ├───┘   │Cd├────┤    ├──┤ Q7c  ┃  Q8c   ├───┘
             └───────────────┘       └──┘    └────┘  └───────────────┘
                                                                     │
    ═════════════════════════════════════════════════════════════════╪═════
                                                                     │
         24× MSC080SMA120B (1200V, 80mΩ SiC MOSFETs)          DC Output
         4/bridge × 2 bridges × 3 phases                     150–1000V
         fs = 100 kHz fixed, SPS modulation                    0–100 A
```

### 2.1 Phase-Shift Power Transfer

```
    ┌──────────────────────────────────────────────────────────┐
    │                                                          │
    │   Primary:  ┌──┐    ┌──┐         φ = phase shift         │
    │             │  │    │  │         ←──→                    │
    │         ────┘  └────┘  └────     +V1 / −V1 square wave   │
    │                                                          │
    │   Secondary:   ┌──┐    ┌──┐                              │
    │                │  │    │  │                              │
    │         ───────┘  └────┘  └──    +V2 / −V2 square wave   │
    │                                                          │
    │   P = n·V1·V2·φ·(π−|φ|) / (2π²·fs·Ls)                    │
    │   φ = 0 → P = 0;  φ = 18.4° → P = 10kW (@ 800V/800V)     │
    │                                                          │
    └──────────────────────────────────────────────────────────┘
```


![[Pasted image 20260224004849.png]]
### 2.2 Key Specifications

| Parameter | Value |
|-----------|-------|
| Topology | 3-phase interleaved DAB full-bridge |
| Phases | 3 (120° offset, 10 kW each) |
| Input | 650–920 VDC (from Vienna PFC bus) |
| Output | 150–1000 VDC, 0–100 A |
| MOSFETs | 24× MSC080SMA120B (1200 V, 80 mΩ, Microchip SiC) |
| Switching frequency | 100 kHz (fixed) |
| Transformer turns ratio | n ≈ 1.0 (optimized for 800 V in/out) |
| Series inductance | Ls = 47 µH per phase (external + leakage) |
| Modulation | SPS (single-phase-shift); DPS/TPS planned |
| Peak efficiency | ~98.2% system-level |
| Controller | dsPIC33CH512MP506 master core, PG4–PG8 |

---

## 3. Full System Signal Flow

```
3φ AC ──► EMI ──► Vienna PFC ──► DC Bus ──► 3× DAB (10kW ea.) ──► DC Out
260-530V  Filter   (slave core)   700-920V    (master core)        150-1000V
                   PF≥0.99                    SPS φ-control        30kW, 100A
                   η>98.5%                    ZVS all switches     η>98%
                                              120° interleaved
```

### 3.1 Key Design Points

- **Vienna PFC** is a single module (MSCSM120VR1M16CTPAG) — all 3 phases in one 62mm package
- **DAB** uses 24 discrete SiC MOSFETs (MSC080SMA120B) — 8 per phase across two H-bridges
- **Power transfer** is controlled purely by the phase angle φ between primary and secondary square waves — no frequency sweeping needed
- **3-phase interleaving** at 120° offsets cancels ripple current by ~3× on both DC bus and output
- **Active bus voltage adjustment** (700–920 V) keeps voltage ratio d near 1.0 for optimal efficiency and ZVS

---

## 4. Related Documents

- [[01-Topology Selection]] — Full trade study and design rationale
- [[02-Magnetics Design]] — DAB transformer and series inductance design
- [[03-DAB Power Transfer Analysis]] — Operating point verification, ZVS boundaries, efficiency model
- [[04-Thermal Budget]] — Loss breakdown and cooling design
- [[05-EMI Filter Design]] — Input EMI filter for EN 55032 Class B
- [[06-Firmware Architecture]] — dsPIC33CH dual-core control partitioning

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-24 | Manas Pradhan | Initial draft — topology diagrams for Vienna PFC and 3-phase interleaved DAB |
