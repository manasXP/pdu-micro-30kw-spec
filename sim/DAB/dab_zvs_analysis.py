#!/usr/bin/env python3
"""
DEPRECATED (Rev 0.8) — Replaced by polymorphic_efficiency_map.py
ZVS boundary analysis is not applicable to the Polymorphic asymmetric
full-bridge with diode secondary (no active secondary switching).
Retained for historical reference only.

DAB (Dual Active Bridge) — ZVS Boundary Analysis
PDU 30 kW DC-DC Stage (3 x 10 kW interleaved phases)

Analyzes Zero-Voltage Switching conditions for both primary and secondary
bridges under SPS (Single-Phase-Shift) modulation.

ZVS requires sufficient inductor current at each switching instant to
charge/discharge the MOSFET output capacitances (Coss) within the dead time.

Design parameters from:
  - 02-Magnetics Design.md: Ls = 47 uH, n = 1.0, fs = 100 kHz
  - 03-DAB Power Transfer Analysis.md: ZVS boundary conditions
  - Microchip SiC Device Selection.md: MSC080SMA120B — Coss ~100 pF at 800V,
    Rdson = 80 mOhm
  - Microchip DAB Reference Design.md: dead time = 150 ns typical

Outputs:
  1. ZVS boundary: minimum power for ZVS vs output voltage
  2. ZVS region map: shaded ZVS/non-ZVS regions in (V2, P) plane
  3. Saved plot: dab_zvs_analysis.png
  4. Console: light-load ZVS threshold identification
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ── Design Parameters ──────────────────────────────────────────────
n       = 1.0          # transformer turns ratio
fs      = 100e3        # switching frequency (Hz)
Ls      = 47e-6        # total series inductance referred to primary (H)
P_rated = 10e3         # rated power per phase (W)

# SiC MOSFET parameters (MSC080SMA120B)
Coss    = 100e-12      # output capacitance at 800V (F) — energy-equivalent
t_dead  = 150e-9       # dead time (s)
Rdson   = 80e-3        # on-resistance at 150 deg C (Ohm)

# ── DAB Current Waveform Analysis (SPS) ───────────────────────────
#
# Under SPS modulation the inductor current is piecewise-linear with
# known values at the four switching instants per period.
#
# At the primary bridge switching instant (t = 0):
#   i_L(0) = (V1 - n*V2) * phi / (2*pi*fs*Ls) + (V1 + n*V2) * (pi - 2*phi) / (4*pi*fs*Ls)
#            ... simplified form from Krismer & Kolar (2010)
#
# For SPS, the inductor current at the primary switching instant is:
#   i_pri = (n*V2*(pi - 2*phi) + V1*phi) / (2*pi*fs*Ls)  ... when V1 > n*V2
#
# ZVS on primary requires: i_pri > I_zvs_min = 2*Coss*V1/t_dead
# ZVS on secondary requires: i_sec > I_zvs_min_sec = 2*Coss*V2/t_dead
#
# Using the exact inductor current expressions at switching instants:

def dab_power_sps(phi, V1, V2, n=1.0, fs=100e3, Ls=47e-6):
    """SPS power transfer."""
    return n * V1 * V2 * phi * (np.pi - np.abs(phi)) / (2 * np.pi**2 * fs * Ls)


def inductor_current_at_primary_switch(phi, V1, V2, n=1.0, fs=100e3, Ls=47e-6):
    """
    Inductor current at the primary bridge switching instant (t=0).

    Derived from half-cycle symmetry (i(T/2) = -i(0)):
        i_L(0) = [n*V2*(pi - 2*phi) - V1*pi] / (4*pi*fs*Ls)

    For ZVS on primary, we need i_L(0) < 0 (current flowing through body
    diode), so |i_L(0)| must exceed the ZVS threshold.
    Primary ZVS requires |i_L(0)| > 2*Coss*V1/t_dead
    """
    denom = 4 * np.pi * fs * Ls
    i0 = (n * V2 * (np.pi - 2 * phi) - V1 * np.pi) / denom
    return i0


def inductor_current_at_secondary_switch(phi, V1, V2, n=1.0, fs=100e3, Ls=47e-6):
    """
    Inductor current at the secondary bridge switching instant (t = phi/omega).

    i_L(phi_t) = i_L(0) + (V1 + n*V2) * phi / (2*pi*fs*Ls)

    Secondary ZVS requires this current > 2*Coss*V2/t_dead (referred to secondary).
    """
    denom = 4 * np.pi * fs * Ls
    i0 = (n * V2 * (np.pi - 2 * phi) - V1 * np.pi) / denom
    i_phi = i0 + (V1 + n * V2) * phi / (2 * np.pi * fs * Ls)
    return i_phi


def zvs_current_threshold(V_bus, Coss, t_dead):
    """
    Minimum current needed to fully charge/discharge Coss within dead time.
    Simplified: I_min = 2 * V_bus * Coss / t_dead
    (factor of 2 because one Coss charges while the complementary discharges)
    """
    return 2 * V_bus * Coss / t_dead


def v1_from_v2(V2):
    """Approximate PFC bus voltage as function of output voltage."""
    return np.clip(650 + (V2 - 200) * (920 - 650) / (1000 - 200), 650, 920)


# ── Print Header ──────────────────────────────────────────────────
print("=" * 72)
print("DAB ZVS Boundary Analysis — SPS Modulation")
print("=" * 72)
print(f"n     = {n:.1f}")
print(f"fs    = {fs/1e3:.0f} kHz")
print(f"Ls    = {Ls*1e6:.0f} uH")
print(f"Coss  = {Coss*1e12:.0f} pF  (MSC080SMA120B at 800V)")
print(f"t_dead = {t_dead*1e9:.0f} ns")
print(f"Rdson = {Rdson*1e3:.0f} mOhm")
print()

# ── ZVS Threshold Currents ────────────────────────────────────────
print("── ZVS Minimum Current Thresholds ──────────────────────────")
for V_bus in [200, 400, 600, 800, 920, 1000]:
    I_min = zvs_current_threshold(V_bus, Coss, t_dead)
    print(f"  V_bus = {V_bus:>5} V  →  I_zvs_min = {I_min:.2f} A")
print()

# ── ZVS Analysis at Each Operating Point ──────────────────────────
print("── ZVS Status at Design Operating Points ───────────────────")
print(f"{'V2':>5} {'V1':>5} {'d':>5} {'phi_deg':>8} {'i_pri':>8} {'I_zvs_pri':>10}"
      f" {'pri_ZVS':>8} {'i_sec':>8} {'I_zvs_sec':>10} {'sec_ZVS':>8}")
print("-" * 90)

operating_points = [
    (200, 650, 6667),
    (300, 700, 10000),
    (400, 700, 10000),
    (600, 750, 10000),
    (800, 800, 10000),
    (1000, 920, 10000),
]

for V2, V1, P in operating_points:
    d = V1 / (n * V2)
    # Find phi for this power
    phi_sweep = np.linspace(0.001, np.pi / 2, 10000)
    P_sweep = dab_power_sps(phi_sweep, V1, V2, n, fs, Ls)
    idx = np.argmin(np.abs(P_sweep - P))
    phi = phi_sweep[idx]

    i_pri = inductor_current_at_primary_switch(phi, V1, V2, n, fs, Ls)
    i_sec = inductor_current_at_secondary_switch(phi, V1, V2, n, fs, Ls)
    I_zvs_pri = zvs_current_threshold(V1, Coss, t_dead)
    I_zvs_sec = zvs_current_threshold(V2, Coss, t_dead)

    # Primary ZVS: need |i_pri| > I_zvs_pri (i_pri is negative for ZVS)
    pri_ok = "ZVS" if np.abs(i_pri) > I_zvs_pri else "HARD-SW"
    sec_ok = "ZVS" if i_sec > I_zvs_sec else "HARD-SW"

    print(f"{V2:>5} {V1:>5} {d:>5.2f} {np.degrees(phi):>8.1f}"
          f" {i_pri:>8.2f} {I_zvs_pri:>10.2f} {pri_ok:>8}"
          f" {i_sec:>8.2f} {I_zvs_sec:>10.2f} {sec_ok:>8}")

print()

# ── Find Light-Load ZVS Threshold ────────────────────────────────
print("── Light-Load ZVS Threshold (minimum power for ZVS) ────────")
V2_test_points = [200, 300, 400, 600, 800, 1000]

for V2_val in V2_test_points:
    V1_val = v1_from_v2(V2_val)
    I_zvs_pri = zvs_current_threshold(V1_val, Coss, t_dead)
    I_zvs_sec = zvs_current_threshold(V2_val, Coss, t_dead)

    # Sweep phi to find minimum phi where both ZVS conditions are met
    phi_fine = np.linspace(0.001, np.pi / 2, 50000)
    i_pri_arr = inductor_current_at_primary_switch(phi_fine, V1_val, V2_val, n, fs, Ls)
    i_sec_arr = inductor_current_at_secondary_switch(phi_fine, V1_val, V2_val, n, fs, Ls)

    # Primary ZVS: |i_pri| > threshold
    pri_zvs_mask = np.abs(i_pri_arr) > I_zvs_pri
    # Secondary ZVS: i_sec > threshold
    sec_zvs_mask = i_sec_arr > I_zvs_sec

    # Find minimum phi where BOTH conditions are met
    both_zvs = pri_zvs_mask & sec_zvs_mask
    if np.any(both_zvs):
        phi_min_zvs = phi_fine[np.argmax(both_zvs)]
        P_min_zvs = dab_power_sps(phi_min_zvs, V1_val, V2_val, n, fs, Ls)
        pct = P_min_zvs / P_rated * 100
        print(f"  V2 = {V2_val:>5} V (V1={V1_val:.0f}V): P_min_zvs = {P_min_zvs:.0f} W "
              f"({pct:.1f}% of rated)  phi_min = {np.degrees(phi_min_zvs):.1f} deg")
    else:
        # Check each individually
        if np.any(pri_zvs_mask):
            phi_pri = phi_fine[np.argmax(pri_zvs_mask)]
            P_pri = dab_power_sps(phi_pri, V1_val, V2_val, n, fs, Ls)
            print(f"  V2 = {V2_val:>5} V (V1={V1_val:.0f}V): Primary ZVS never achieved "
                  f"across full phi range — HARD SWITCHING on primary")
        else:
            print(f"  V2 = {V2_val:>5} V (V1={V1_val:.0f}V): NO ZVS achievable "
                  f"with SPS modulation at any load")
print()


# ── Generate 2-Panel Plot ─────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle(
    "DAB ZVS Boundary Analysis — SPS Modulation\n"
    f"n={n:.1f}  fs={fs/1e3:.0f} kHz  Ls={Ls*1e6:.0f} uH  "
    f"Coss={Coss*1e12:.0f} pF  t_dead={t_dead*1e9:.0f} ns",
    fontsize=12, fontweight='bold'
)

V2_sweep = np.linspace(150, 1000, 200)

# ── Panel 1: Minimum power for ZVS vs output voltage ─────────────
ax = axes[0]

P_min_zvs_pri = []
P_min_zvs_sec = []
P_min_zvs_both = []

phi_fine = np.linspace(0.001, np.pi / 2, 20000)

for V2_val in V2_sweep:
    V1_val = v1_from_v2(V2_val)
    I_zvs_pri = zvs_current_threshold(V1_val, Coss, t_dead)
    I_zvs_sec = zvs_current_threshold(V2_val, Coss, t_dead)

    i_pri_arr = inductor_current_at_primary_switch(phi_fine, V1_val, V2_val, n, fs, Ls)
    i_sec_arr = inductor_current_at_secondary_switch(phi_fine, V1_val, V2_val, n, fs, Ls)
    P_arr = dab_power_sps(phi_fine, V1_val, V2_val, n, fs, Ls)

    # Primary ZVS boundary
    pri_mask = np.abs(i_pri_arr) > I_zvs_pri
    if np.any(pri_mask):
        P_min_zvs_pri.append(P_arr[np.argmax(pri_mask)])
    else:
        P_min_zvs_pri.append(np.nan)

    # Secondary ZVS boundary
    sec_mask = i_sec_arr > I_zvs_sec
    if np.any(sec_mask):
        P_min_zvs_sec.append(P_arr[np.argmax(sec_mask)])
    else:
        P_min_zvs_sec.append(np.nan)

    # Both bridges ZVS
    both_mask = pri_mask & sec_mask
    if np.any(both_mask):
        P_min_zvs_both.append(P_arr[np.argmax(both_mask)])
    else:
        P_min_zvs_both.append(np.nan)

P_min_zvs_pri = np.array(P_min_zvs_pri)
P_min_zvs_sec = np.array(P_min_zvs_sec)
P_min_zvs_both = np.array(P_min_zvs_both)

ax.plot(V2_sweep, P_min_zvs_pri / 1e3, 'b-', linewidth=2,
        label='Primary bridge ZVS boundary')
ax.plot(V2_sweep, P_min_zvs_sec / 1e3, 'r--', linewidth=2,
        label='Secondary bridge ZVS boundary')
ax.plot(V2_sweep, P_min_zvs_both / 1e3, 'k-', linewidth=2.5,
        label='Full ZVS boundary (both bridges)')

ax.axhline(y=P_rated / 1e3, color='green', linestyle=':', alpha=0.7,
           label=f'P_rated = {P_rated/1e3:.0f} kW')
ax.fill_between(V2_sweep, 0,
                np.where(np.isnan(P_min_zvs_both), P_rated / 1e3 * 1.5,
                         P_min_zvs_both / 1e3),
                alpha=0.1, color='red', label='Hard-switching region')

ax.set_xlabel("Output Voltage V2 (V)")
ax.set_ylabel("Minimum Power for ZVS (kW per phase)")
ax.set_title("ZVS Boundary: Minimum Load for ZVS")
ax.set_xlim(150, 1000)
ax.set_ylim(0, 12)
ax.legend(fontsize=8, loc='upper left')
ax.grid(True, alpha=0.3)

# ── Panel 2: ZVS Region Map in (V2, P) plane ─────────────────────
ax = axes[1]

P_sweep_2d = np.linspace(0, 12e3, 300)
V2_sweep_2d = np.linspace(150, 1000, 300)
V2G, PG = np.meshgrid(V2_sweep_2d, P_sweep_2d)

# For each (V2, P), determine ZVS status
V1G = np.clip(650 + (V2G - 200) * (920 - 650) / (1000 - 200), 650, 920)

# Find phi for each (V2, P) point
# P = n*V1*V2*phi*(pi-phi) / (2*pi^2*fs*Ls)
# This is quadratic in phi: phi^2 - pi*phi + P*2*pi^2*fs*Ls/(n*V1*V2) = 0
coeff_c = PG * 2 * np.pi**2 * fs * Ls / (n * V1G * V2G)
discriminant = np.pi**2 / 4 - coeff_c
discriminant = np.maximum(discriminant, 0)  # clip negative (infeasible)
phi_sol = np.pi / 2 - np.sqrt(discriminant)  # smaller root (normal operating region)
phi_sol = np.clip(phi_sol, 0.001, np.pi / 2)

# Calculate currents at each point
i_pri_grid = inductor_current_at_primary_switch(phi_sol, V1G, V2G, n, fs, Ls)
i_sec_grid = inductor_current_at_secondary_switch(phi_sol, V1G, V2G, n, fs, Ls)

I_zvs_pri_grid = zvs_current_threshold(V1G, Coss, t_dead)
I_zvs_sec_grid = zvs_current_threshold(V2G, Coss, t_dead)

# ZVS status: 0 = no ZVS, 1 = secondary only, 2 = primary only, 3 = both
zvs_status = np.zeros_like(PG, dtype=float)
zvs_status += (np.abs(i_pri_grid) > I_zvs_pri_grid) * 2
zvs_status += (i_sec_grid > I_zvs_sec_grid) * 1

# Plot as a colored region map
cmap = plt.cm.RdYlGn
from matplotlib.colors import ListedColormap
zvs_colors = ListedColormap(['#d32f2f', '#ff9800', '#ff9800', '#4caf50'])

im = ax.pcolormesh(V2_sweep_2d, P_sweep_2d / 1e3, zvs_status,
                   cmap=zvs_colors, vmin=0, vmax=3, shading='auto', alpha=0.6)

# Add contour line for full ZVS boundary
ax.contour(V2_sweep_2d, P_sweep_2d / 1e3, zvs_status,
           levels=[2.5], colors='black', linewidths=2)

# Mark operating points
for V2_op, V1_op, P_op in operating_points:
    color = 'green' if P_op > 5000 else 'orange'
    ax.plot(V2_op, P_op / 1e3, 'o', color='black', markersize=10,
            markerfacecolor=color, markeredgewidth=2, zorder=5)
    ax.annotate(f"{V2_op}V", (V2_op, P_op / 1e3),
                textcoords="offset points", xytext=(8, 5), fontsize=8)

ax.axhline(y=P_rated / 1e3, color='green', linestyle=':', alpha=0.7,
           label='P_rated')
ax.set_xlabel("Output Voltage V2 (V)")
ax.set_ylabel("Power per Phase (kW)")
ax.set_title("ZVS Region Map (green=full ZVS, red=hard switching)")
ax.set_xlim(150, 1000)
ax.set_ylim(0, 12)
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)

# Add color bar legend
from matplotlib.patches import Patch
legend_elements = [
    Patch(facecolor='#4caf50', alpha=0.6, label='Full ZVS (both bridges)'),
    Patch(facecolor='#ff9800', alpha=0.6, label='Partial ZVS (one bridge)'),
    Patch(facecolor='#d32f2f', alpha=0.6, label='No ZVS (hard switching)'),
]
ax.legend(handles=legend_elements, fontsize=7, loc='upper left')

plt.tight_layout()
out_path = "/Users/manaspradhan/Library/Mobile Documents/iCloud~md~obsidian/Documents/ClaudeNotes/__Workspaces/PDU-Micro/sim/dab_zvs_analysis.png"
plt.savefig(out_path, dpi=150)
print(f"Plot saved: {out_path}")
print()
print("=" * 72)
print("ZVS ANALYSIS COMPLETE")
print("=" * 72)
