# MCB Retention Analysis — AC-Entry Board

> [!warning] Superseded
> This analysis concluded "KEEP the internal MCB" based on the single-main-breaker architecture. That decision has been **reversed** by the adoption of Architecture A (managed cabinet backplane with per-slot MCBs). The MCB is no longer on the AC-Entry board — it has moved to the cabinet backplane. See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/13-Architecture A Trade Study]] for the full decision rationale and [[13-Cabinet Backplane Design]] for the cabinet specification.
>
> The original analysis below is retained as a historical record. Its safety conditions (§When Removal Would Be Safe) are now satisfied by Architecture A.

> [!tip] ~~Decision: **KEEP** the internal D-curve 63A 3-pole MCB on AC-Entry.~~ **SUPERSEDED** — MCB moved to cabinet backplane.

## Context

Question: Is the internal D-curve 63A 3-pole MCB on the AC-Entry board redundant, given that the DC Fast Charger cabinet already provides MCB protection upstream?

The charger uses a **single main breaker** for the entire AC bus feeding all 5 PDU modules (not per-module breakers).

## Why the MCB Is Not Redundant

### 1. Protection Coordination Gap

The upstream main breaker is sized for the full stack (~300 A for 5 × 60 A modules). A fault in one module drawing 150 A would **not trip** the 300 A main breaker — it's well within its rated capacity. Without the internal 63 A MCB, the faulted module's 60 A-rated wiring, connectors, and PCB traces would carry 2.5× their rated current indefinitely.

### 2. Selective Tripping (Fault Isolation)

With the internal MCB, only the faulted module trips — the other 4 modules continue operating. Without it, the only overcurrent protection is the 300 A main breaker, which trips the entire charger if it eventually trips at all.

### 3. Firmware Failure Backstop

The Vienna PFC firmware provides OCP (microsecond response), but the MCB is the **hardware backstop** for scenarios where the firmware has crashed, locked up, or the dsPIC has reset. In a single-main-breaker architecture, there is no other hardware-level per-module overcurrent protection.

### 4. Short-Circuit Wiring Protection

A bolted short between the AC-Entry P1b output and the PFC board input (bus bar fault, connector failure) would see fault current limited only by source impedance. The 63 A MCB's magnetic trip (630–1260 A) responds in <10 ms. The 300 A main breaker's magnetic trip is 3000–6000 A — it may not trip at all for moderate short-circuit currents that would still destroy 60 A-rated wiring.

### 5. Standards Consideration

IEC 61851-23 and UL 2202 expect overcurrent protection coordinated to the equipment's rated current. A 300 A breaker cannot be claimed as protection for a 63 A circuit — the protection must match the conductor/equipment rating.

## Cost of Keeping

| Item | Cost @100 |
|------|-----------|
| MCB (Schneider iC60N D63A) | $18.00 |
| DIN rail segment | $1.50 |
| P1b output connector | $10.00 |
| Board space (~33 mm) | — |
| **Total** | **$29.50/module** |

This is ~1.5% of the $1,995 module cost — minimal for a critical safety function.

## When Removal Would Be Safe

The MCB would only be safely removable if:
- The charger cabinet provides **per-module breakers** (one 63 A D-curve per PDU slot)
- OR the PDU is always sold as part of an integrated system where per-module protection is guaranteed at the cabinet level

Since the current architecture uses a single main breaker, neither condition is met.

## Industry Research: How Do Major Vendors Handle This?

### Architecture A: Hot-Swap Modular (Huawei, Infypower, Winline, Mida)
- 20–40 kW power modules plug into a **managed backplane** inside a charger cabinet
- Modules typically do **NOT** include internal MCBs — they rely on **cabinet-level protection**
- The cabinet provides a main disconnect + per-slot fusing on the backplane
- Semiconductor protection uses **aR-class high-speed fuses** (<5 ms clearing) inside modules — these protect MOSFETs/IGBTs, not wiring

### Architecture B: Self-Contained / Split Systems (ABB Terra HP, Tritium RTM75)
- **Tritium RTM75** (75 kW all-in-one): Requires an **external breaker** sized by the installer (76 A nominal AC input, ~84 A max). No internal MCB — the installer provides the branch circuit breaker per NEC/IEC
- **ABB Terra HP** (175 kW power cabinet): Contains an internal **main switch/disconnect** and per-module fuse blocks inside the cabinet. External upstream breaker also required

### Our PDU Architecture: Neither A nor B

Our 30 kW PDU module is **self-contained** (own AC-Entry, EMI filter, PFC, DC-DC) but **stacked 5-deep behind a single main breaker**. This is fundamentally different from:
- Architecture A (where the cabinet backplane provides per-slot protection)
- Architecture B (where the installer provides a dedicated breaker per unit)

In our case, there is **no cabinet backplane** and **no per-module external breaker** — the internal MCB is the only per-module overcurrent protection device.

### Industry Conclusion

No major vendor ships a power module into a shared-bus architecture **without** some form of per-module overcurrent protection — it's either:
1. Internal to the module (fuses on backplane, MCB on board)
2. External but dedicated per module (installer-provided branch breaker)
3. Provided by a managed cabinet backplane (per-slot fusing)

Our single-main-breaker architecture provides **none of these** unless we keep the internal MCB.

## Decision

~~**No changes to the AC-Entry board design.** The MCB stays as-is.~~

**SUPERSEDED (2026-02-26):** Architecture A adopted. The cabinet backplane now provides per-slot D-curve 63A MCBs, satisfying both conditions identified above (per-module breakers at cabinet level; PDU sold as part of an integrated system with guaranteed per-module protection). The internal MCB has been removed from the AC-Entry board (redesignated AC-ENTRY-04). See [[__Workspaces/Energy/PDU/PDU-Micro-30KW/research/Common/13-Architecture A Trade Study]].

## References

- [Tech Briefs: EV Fast Chargers Circuit Protection Challenges](https://www.techbriefs.com/component/content/article/34153-electric-vehicle-fast-chargers-present-some-overlooked-circuit-protection-challenges)
- [Viox: DC Fast Charger Protection Guide](https://viox.com/dc-fast-charger-protection-surge-fuse-guide/)
- [ABB Terra HP Gen 3 Installation Manual (ManualsLib)](https://www.manualslib.com/manual/2515466/Abb-Terra-Hp-Generation-3.html)
- [Tritium RTM75 Datasheet](https://tritiumcharging.com/wp-content/uploads/2022/11/RTM-Data-Sheet.pdf)
- [InCharge: ABB Terra HP Spec Sheet](https://inchargeus.com/wp-content/uploads/2025/02/InCharge_Specsheet_Terra-High-Power_v1.4.pdf)
