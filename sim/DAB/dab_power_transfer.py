#!/usr/bin/env python3
"""
DEPRECATED (Rev 0.8) — Replaced by polymorphic_efficiency_map.py
This script analyzed the 3-phase interleaved DAB topology which was replaced
by the Microchip Polymorphic asymmetric dual full-bridge DC-DC converter.
Retained for historical reference only.

DAB (Dual Active Bridge) — Power Transfer Analysis
PDU 30 kW DC-DC Stage (3 × 10 kW interleaved phases)

Implements the SPS (Single-Phase-Shift) power transfer equation and generates
operating-point maps across the full output voltage range.

Design parameters from:
  - 02-Magnetics Design.md: Ls = 47 uH, n = 1.0, fs = 100 kHz
  - 03-DAB Power Transfer Analysis.md: V1 = 650-920 V, V2 = 150-1000 V
  - Microchip DAB Reference Design.md: SPS baseline modulation

Outputs:
  1. Power vs phase-shift angle for various V2 (at V1 = 800 V)
  2. Required phase shift vs output voltage for constant power levels
  3. Power vs phase-shift for various V1 (at V2 = 800 V)
  4. Operating map: V2 vs phi at constant power contours
  5. Saved plot: dab_power_transfer.png
  6. Console operating point table
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ── Design Parameters ──────────────────────────────────────────────
n   = 1.0          # transformer turns ratio (N_pri / N_sec)
fs  = 100e3        # switching frequency (Hz)
Ls  = 47e-6        # total series inductance referred to primary (H)
P_rated = 10e3     # rated power per phase (W)

# Voltage ranges
V1_nom = 800       # nominal PFC bus voltage (V)
V2_range = (150, 1000)  # output voltage range (V)

# ── DAB Power Transfer Equation (SPS) ─────────────────────────────
def dab_power(phi, V1, V2, n=1.0, fs=100e3, Ls=47e-6):
    """
    SPS power transfer for the DAB converter.

    P = n * V1 * V2 * phi * (pi - |phi|) / (2 * pi^2 * fs * Ls)

    Parameters
    ----------
    phi : float or array
        Phase-shift angle in radians, range [-pi/2, +pi/2].
    V1, V2 : float
        Primary and secondary DC bus voltages (V).
    n : float
        Transformer turns ratio.
    fs : float
        Switching frequency (Hz).
    Ls : float
        Total series inductance referred to primary (H).

    Returns
    -------
    P : float or array
        Transferred power (W). Positive = primary → secondary.
    """
    return n * V1 * V2 * phi * (np.pi - np.abs(phi)) / (2 * np.pi**2 * fs * Ls)


def dab_max_power(V1, V2, n=1.0, fs=100e3, Ls=47e-6):
    """Maximum power at phi = pi/2."""
    return n * V1 * V2 / (8 * fs * Ls)


def required_phi(P, V1, V2, n=1.0, fs=100e3, Ls=47e-6):
    """
    Solve for the phase-shift angle that delivers power P.
    Uses numerical root-finding on the SPS power equation.
    Returns phi in radians, or NaN if not achievable.
    """
    phi_sweep = np.linspace(0.001, np.pi / 2, 10000)
    P_sweep = dab_power(phi_sweep, V1, V2, n, fs, Ls)
    idx = np.argmin(np.abs(P_sweep - P))
    if np.abs(P_sweep[idx] - P) / P > 0.02:
        return np.nan  # not achievable
    return phi_sweep[idx]


# ── Operating Points ──────────────────────────────────────────────
# From 03-DAB Power Transfer Analysis.md
# (V2, V1) — V1 is actively adjusted by PFC stage
# Note: At low V2 (200-400V), Pmax per phase may be below 10 kW with Ls = 47 uH.
# The converter must derate power at these points. The table uses achievable power
# capped at the lesser of 10 kW and 90% of Pmax (operating margin).
operating_points_raw = [
    ("200 V (derated)",  200, 650),
    ("300 V (low)",      300, 700),
    ("400 V (mid-low)",  400, 700),
    ("600 V (typical)",  600, 750),
    ("800 V (nominal)",  800, 800),
    ("1000 V (max)",    1000, 920),
]

operating_points = []
for label, V2, V1 in operating_points_raw:
    Pmax = dab_max_power(V1, V2, n, fs, Ls)
    P_target = min(P_rated, Pmax * 0.90)  # derate to 90% of Pmax
    operating_points.append((label, V2, V1, P_target))


# ── Print Header ──────────────────────────────────────────────────
print("=" * 72)
print("DAB Power Transfer Analysis — SPS Modulation")
print("=" * 72)
print(f"n   = {n:.1f}")
print(f"fs  = {fs/1e3:.0f} kHz")
print(f"Ls  = {Ls*1e6:.0f} uH")
print(f"P_rated = {P_rated/1e3:.0f} kW per phase (30 kW total)")
print()

# ── Ls Design Verification ────────────────────────────────────────
# Calculate Ls from P_rated at phi_max = pi/4 (45 deg), V1=V2=800V
phi_design = np.pi / 4
Ls_calc = n * V1_nom * V1_nom * phi_design * (np.pi - phi_design) / (2 * np.pi**2 * fs * P_rated)
print(f"Ls verification: at phi_max = pi/4 (45 deg), V1=V2=800V:")
print(f"  Ls_calc = {Ls_calc*1e6:.1f} uH  (selected: {Ls*1e6:.0f} uH)")
print(f"  Pmax at 800V/800V = {dab_max_power(800, 800, n, fs, Ls)/1e3:.1f} kW per phase")
print()

# ── Operating Point Table ─────────────────────────────────────────
print("── Operating Point Table (per phase) ────────────────────────")
print(f"{'Point':<22} {'V2':>5} {'V1':>5} {'d':>5} {'P':>7}"
      f" {'phi_deg':>8} {'phi_rad':>8} {'Pmax':>7} {'margin':>7}")
print("-" * 85)

op_results = []
for label, V2, V1, P in operating_points:
    d = V1 / (n * V2)
    phi = required_phi(P, V1, V2, n, fs, Ls)
    Pmax = dab_max_power(V1, V2, n, fs, Ls)
    margin = (Pmax - P) / P * 100

    op_results.append({
        'label': label, 'V2': V2, 'V1': V1, 'd': d,
        'P': P, 'phi': phi, 'Pmax': Pmax, 'margin': margin
    })

    phi_deg = np.degrees(phi) if not np.isnan(phi) else 0.0
    print(f"{label:<22} {V2:>5} {V1:>5} {d:>5.2f} {P:>7.0f}"
          f" {phi_deg:>8.1f} {phi:>8.3f} {Pmax:>7.0f} {margin:>6.0f}%")

print()

# ── Pmax at key voltage combinations ─────────────────────────────
print("── Maximum Power per Phase at Key Voltage Pairs ─────────────")
for V1_t in [650, 700, 750, 800, 850, 920]:
    for V2_t in [200, 400, 600, 800, 1000]:
        Pm = dab_max_power(V1_t, V2_t, n, fs, Ls)
        if V2_t == 200:
            print(f"  V1={V1_t}V:", end="")
        print(f"  V2={V2_t}V:{Pm/1e3:5.1f}kW", end="")
    print()
print()


# ── Generate 4-Panel Plot ─────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle(
    "DAB Power Transfer Analysis — SPS Modulation\n"
    f"n={n:.1f}  fs={fs/1e3:.0f} kHz  Ls={Ls*1e6:.0f} uH  "
    f"P_rated={P_rated/1e3:.0f} kW/phase",
    fontsize=12, fontweight='bold'
)

phi_sweep = np.linspace(0, np.pi / 2, 500)
phi_deg_sweep = np.degrees(phi_sweep)

# ── Panel 1: Power vs phi for various V2, at V1 = 800 V ──────────
ax = axes[0, 0]
V2_values = [200, 400, 600, 800, 1000]
colors_v2 = plt.cm.viridis(np.linspace(0.1, 0.9, len(V2_values)))

for V2_val, color in zip(V2_values, colors_v2):
    P_curve = dab_power(phi_sweep, V1_nom, V2_val, n, fs, Ls) / 1e3
    ax.plot(phi_deg_sweep, P_curve, color=color, linewidth=2,
            label=f"V2={V2_val}V")

ax.axhline(y=P_rated / 1e3, color='red', linestyle='--', alpha=0.7,
           label=f'P_rated = {P_rated/1e3:.0f} kW')
ax.set_xlabel("Phase Shift phi (degrees)")
ax.set_ylabel("Power per Phase (kW)")
ax.set_title("Power vs Phase Shift (V1 = 800 V)")
ax.set_xlim(0, 90)
ax.set_ylim(0, 25)
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)

# ── Panel 2: Required phi vs V2 at constant power levels ─────────
ax = axes[0, 1]
V2_sweep = np.linspace(200, 1000, 200)
P_levels = [10e3, 20e3, 30e3]  # per phase: 10, 20, 30 kW
P_labels = ["10 kW", "20 kW", "30 kW"]
colors_p = ['steelblue', 'darkorange', 'crimson']

# Map V2 to V1 using the PFC bus adjustment strategy
# Linear interpolation: V2=200->V1=650, V2=1000->V1=920
def v1_from_v2(V2_arr):
    """Approximate PFC bus voltage as function of output voltage."""
    return np.clip(650 + (V2_arr - 200) * (920 - 650) / (1000 - 200), 650, 920)

for P_target, label_p, color in zip(P_levels, P_labels, colors_p):
    phi_req = []
    for V2_val in V2_sweep:
        V1_val = v1_from_v2(np.array([V2_val]))[0]
        ph = required_phi(P_target, V1_val, V2_val, n, fs, Ls)
        phi_req.append(np.degrees(ph))
    phi_req = np.array(phi_req)
    valid = ~np.isnan(phi_req)
    ax.plot(V2_sweep[valid], phi_req[valid], color=color, linewidth=2,
            label=f"P = {label_p}/phase")

ax.axhline(y=45, color='gray', linestyle=':', alpha=0.5, label='phi = 45 deg')
ax.set_xlabel("Output Voltage V2 (V)")
ax.set_ylabel("Required Phase Shift (degrees)")
ax.set_title("Phase Shift vs V2 (constant power, adaptive V1)")
ax.set_xlim(200, 1000)
ax.set_ylim(0, 90)
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)

# ── Panel 3: Power vs phi for various V1, at V2 = 800 V ──────────
ax = axes[1, 0]
V1_values = [650, 700, 750, 800, 850, 920]
colors_v1 = plt.cm.plasma(np.linspace(0.1, 0.9, len(V1_values)))

for V1_val, color in zip(V1_values, colors_v1):
    P_curve = dab_power(phi_sweep, V1_val, 800, n, fs, Ls) / 1e3
    ax.plot(phi_deg_sweep, P_curve, color=color, linewidth=2,
            label=f"V1={V1_val}V")

ax.axhline(y=P_rated / 1e3, color='red', linestyle='--', alpha=0.7,
           label=f'P_rated = {P_rated/1e3:.0f} kW')
ax.set_xlabel("Phase Shift phi (degrees)")
ax.set_ylabel("Power per Phase (kW)")
ax.set_title("Power vs Phase Shift (V2 = 800 V)")
ax.set_xlim(0, 90)
ax.set_ylim(0, 25)
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)

# ── Panel 4: Operating map — V2 vs phi, constant power contours ──
ax = axes[1, 1]
phi_grid = np.linspace(0.01, np.pi / 2, 300)
V2_grid = np.linspace(150, 1000, 300)
PHI, V2G = np.meshgrid(phi_grid, V2_grid)

# Use adaptive V1 for each V2
V1G = np.clip(650 + (V2G - 200) * (920 - 650) / (1000 - 200), 650, 920)
PG = dab_power(PHI, V1G, V2G, n, fs, Ls) / 1e3

contour_levels = [2, 5, 8, 10, 12, 15, 17]
cs = ax.contour(np.degrees(PHI), V2G, PG, levels=contour_levels,
                colors='steelblue', linewidths=1.5)
ax.clabel(cs, inline=True, fontsize=8, fmt='%g kW')

# Plot operating points (skip NaN phi)
for r in op_results:
    if np.isnan(r['phi']):
        continue
    phi_deg = np.degrees(r['phi'])
    marker = 'o' if r['margin'] > 30 else 's'
    color = 'green' if r['d'] < 1.5 else ('orange' if r['d'] < 2.5 else 'red')
    ax.plot(phi_deg, r['V2'], marker, color=color, markersize=10,
            markeredgewidth=2, markeredgecolor='black', zorder=5)
    ax.annotate(f"{r['V2']}V", (phi_deg, r['V2']),
                textcoords="offset points", xytext=(8, 5), fontsize=8)

ax.set_xlabel("Phase Shift phi (degrees)")
ax.set_ylabel("Output Voltage V2 (V)")
ax.set_title("Operating Map (constant power contours, adaptive V1)")
ax.set_xlim(0, 90)
ax.set_ylim(150, 1050)
ax.grid(True, alpha=0.3)

plt.tight_layout()
out_path = "/Users/manaspradhan/Library/Mobile Documents/iCloud~md~obsidian/Documents/ClaudeNotes/__Workspaces/PDU-Micro/sim/dab_power_transfer.png"
plt.savefig(out_path, dpi=150)
print(f"Plot saved: {out_path}")
print()
print("=" * 72)
print("ANALYSIS COMPLETE")
print("=" * 72)
