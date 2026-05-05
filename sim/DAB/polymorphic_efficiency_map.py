#!/usr/bin/env python3
"""
[ARCHIVED — Rev 1.0, 2026-04-22]
Polymorphic DC-DC topology superseded by 3-leg interleaved DAB (Rev 1.0).
Current active model: dab_3leg_efficiency_map.py

Polymorphic Asymmetric Dual Full-Bridge DC-DC — Efficiency Map
PDU 30 kW DC-DC Stage (single-phase, PWM duty-cycle modulation)

Estimates converter efficiency across the operating range by modeling
individual loss components: primary MOSFET conduction and switching,
secondary SiC Schottky diode conduction, transformer core and copper
losses, and auxiliary overhead.

Design parameters from:
  - 15-Microchip Polymorphic DC-DC Reference Design.md
  - 03-DC-DC Power Transfer Analysis.md (Rev 0.8)
  - MSC025SMA120B4: Rdson = 25 mOhm, TO-247-4 with Kelvin source
  - Secondary: SiC Schottky diodes, Vf ~ 1.5 V at rated current

Outputs:
  1. Efficiency vs output power at V_out = 200V, 400V, 650V
  2. Loss breakdown at rated power
  3. Efficiency vs output voltage at several power levels
  4. Saved plot: polymorphic_efficiency_map.png
  5. Console efficiency and loss tables
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ── Design Parameters ──────────────────────────────────────────────

# Converter
V_bus     = 700.0       # DC bus voltage from PFC (V)
V_out_min = 150.0       # minimum output voltage (V)
V_out_max = 650.0       # maximum output voltage (V)
I_out_max = 60.0        # maximum output current (A)
P_rated   = 30e3        # rated power (W)
fs        = 140e3       # switching frequency (Hz)

# Primary MOSFETs (4× MSC025SMA120B4, 1200V, 25 mΩ, TO-247-4)
N_pri     = 4           # number of primary MOSFETs
Rdson     = 25e-3       # on-resistance at Tj = 150°C (Ohm)
Coss      = 80e-12      # output capacitance energy-equivalent (F)
Qg        = 60e-9       # total gate charge (C)
Vgs       = 18.0        # gate drive voltage (V)

# Secondary SiC Schottky diodes (4×)
N_sec     = 4           # number of secondary diodes
Vf_diode  = 1.5         # forward voltage at rated current (V)
Rd_diode  = 5e-3        # dynamic resistance (Ohm)

# Transformer (single, leakage-integrated)
# Approximate parameters for 30 kW, 140 kHz operation
R_pri_w   = 15e-3       # primary winding AC resistance (Ohm)
R_sec_w   = 12e-3       # secondary winding AC resistance (Ohm)
# Core loss: estimated from Steinmetz for ferrite/nanocrystalline at 140 kHz
P_core_base = 25.0      # core loss at nominal operating point (W)

# Fixed overhead
P_gate    = Qg * Vgs * fs * N_pri   # gate drive loss (W)
P_aux     = 8.0         # control, sensing, CAN transceiver (W)
P_pcb     = 5.0         # PCB trace, connector losses (W)

# ── Helper Functions ──────────────────────────────────────────────

def compute_losses(P_out, V_out, V_in=None):
    """
    Compute all loss components for the Polymorphic DC-DC converter.

    Parameters
    ----------
    P_out : float
        Output power (W).
    V_out : float
        Output DC voltage (V).
    V_in : float or None
        Input DC bus voltage. Default: V_bus (700V).

    Returns
    -------
    dict with loss components and efficiency.
    """
    if V_in is None:
        V_in = V_bus

    if P_out <= 0 or V_out <= 0:
        return {
            'P_out': 0, 'V_in': V_in, 'V_out': V_out,
            'I_out': 0, 'duty': 0,
            'P_cond_pri': 0, 'P_sw_pri': 0, 'P_diode_sec': 0,
            'P_xfmr': 0, 'P_fixed': P_gate + P_aux + P_pcb,
            'P_total_loss': P_gate + P_aux + P_pcb,
            'eta': 0,
        }

    I_out = P_out / V_out
    # Duty cycle (simplified for asymmetric full-bridge)
    # Effective duty depends on transformer turns ratio and topology details
    # For asymmetric FB: D ≈ V_out / (V_in * n_eff) where n_eff accounts for
    # transformer ratio and topology. Approximate:
    n_eff = 1.0  # effective turns ratio (adjustable)
    duty = np.clip(V_out / (V_in * n_eff), 0.05, 0.95)

    # Primary RMS current (simplified)
    # In asymmetric FB, primary current is roughly I_out * n_eff / duty
    # during the power transfer interval
    I_pri_rms = I_out * n_eff * np.sqrt(duty) / duty  # approximate
    I_pri_rms = max(I_pri_rms, I_out * 0.5)  # floor

    # 1. Primary MOSFET conduction loss
    # Two MOSFETs conduct at any time in the H-bridge
    P_cond_pri = I_pri_rms**2 * Rdson * 2  # 2 MOSFETs conducting

    # 2. Primary switching loss
    # Turn-off loss: E_off ≈ 0.5 * Coss * V_in^2 per switch per cycle
    # Turn-on: depends on ZVS achievement; assume partial ZVS at duty > 0.3
    E_sw_per_device = 0.5 * Coss * V_in**2
    zvs_factor = 1.0 if duty < 0.3 else 0.4  # partial ZVS reduces turn-on loss
    P_sw_pri = E_sw_per_device * fs * N_pri * (1.0 + zvs_factor)

    # 3. Secondary diode conduction loss
    # Two diodes conduct at any time
    P_diode_sec = (Vf_diode * I_out + Rd_diode * I_out**2) * 1.0
    # Factor accounts for current sharing across rectifier

    # 4. Transformer losses
    P_cu_xfmr = I_pri_rms**2 * R_pri_w + I_out**2 * R_sec_w
    # Core loss scales with flux density (proportional to V_in * duty / fs)
    flux_factor = (V_in * duty) / (V_bus * 0.5)  # normalized to nominal
    P_core = P_core_base * min(flux_factor**2, 2.0)  # Steinmetz ~B^2.5 simplified
    P_xfmr = P_cu_xfmr + P_core

    # 5. Fixed overhead
    P_fixed = P_gate + P_aux + P_pcb

    # Total
    P_total_loss = P_cond_pri + P_sw_pri + P_diode_sec + P_xfmr + P_fixed
    P_in = P_out + P_total_loss
    eta = P_out / P_in if P_in > 0 else 0

    return {
        'P_out': P_out,
        'V_in': V_in,
        'V_out': V_out,
        'I_out': I_out,
        'duty': duty,
        'P_cond_pri': P_cond_pri,
        'P_sw_pri': P_sw_pri,
        'P_diode_sec': P_diode_sec,
        'P_xfmr': P_xfmr,
        'P_core': P_core,
        'P_cu_xfmr': P_cu_xfmr,
        'P_fixed': P_fixed,
        'P_total_loss': P_total_loss,
        'P_in': P_in,
        'eta': eta,
    }


# ── Print Header ──────────────────────────────────────────────────
print("=" * 72)
print("Polymorphic DC-DC Efficiency Model — Asymmetric Dual Full-Bridge")
print("=" * 72)
print(f"V_bus   = {V_bus:.0f} V")
print(f"V_out   = {V_out_min:.0f}–{V_out_max:.0f} V")
print(f"P_rated = {P_rated/1e3:.0f} kW")
print(f"fs      = {fs/1e3:.0f} kHz")
print(f"Rdson   = {Rdson*1e3:.0f} mΩ  (MSC025SMA120B4 at 150°C)")
print(f"Vf      = {Vf_diode:.1f} V  (SiC Schottky)")
print(f"P_gate  = {P_gate:.1f} W")
print()

# ── Loss Breakdown at Rated Power ─────────────────────────────────
print("── Loss Breakdown at P_rated = 30 kW ────────────────────────")
print(f"{'V_out':>6} {'I_out':>6} {'duty':>5} {'P_cond':>7} {'P_sw':>6}"
      f" {'P_diode':>7} {'P_xfmr':>7} {'P_fix':>6} {'P_loss':>7} {'eta':>7}")
print("-" * 75)

for V_out in [150, 200, 300, 400, 500, 650]:
    I_out = min(P_rated / V_out, I_out_max)
    P_actual = V_out * I_out
    r = compute_losses(P_actual, V_out)
    print(f"{r['V_out']:>6.0f} {r['I_out']:>6.1f} {r['duty']:>5.2f}"
          f" {r['P_cond_pri']:>7.1f} {r['P_sw_pri']:>6.1f}"
          f" {r['P_diode_sec']:>7.1f} {r['P_xfmr']:>7.1f}"
          f" {r['P_fixed']:>6.1f} {r['P_total_loss']:>7.1f}"
          f" {r['eta']*100:>6.2f}%")

print()

# ── Efficiency vs Power Curves ────────────────────────────────────
print("── Peak Efficiency by Output Voltage ───────────────────────")
V_out_plot = [200, 400, 650]
P_sweep = np.linspace(500, 32000, 300)

results_by_vout = {}
for V_out_val in V_out_plot:
    eta_list = []
    for P_val in P_sweep:
        I_val = min(P_val / V_out_val, I_out_max)
        P_actual = V_out_val * I_val
        r = compute_losses(P_actual, V_out_val)
        eta_list.append(r['eta'] * 100)
    results_by_vout[V_out_val] = np.array(eta_list)

for V_out_val in V_out_plot:
    idx_max = np.argmax(results_by_vout[V_out_val])
    P_best = P_sweep[idx_max]
    eta_best = results_by_vout[V_out_val][idx_max]
    print(f"  V_out = {V_out_val}V: peak η = {eta_best:.2f}% at P = {P_best/1e3:.1f} kW")

print()

# ── Generate 3-Panel Plot ────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(16, 5))
fig.suptitle(
    "Polymorphic DC-DC Efficiency — Asymmetric Dual Full-Bridge\n"
    f"V_bus={V_bus:.0f}V  fs={fs/1e3:.0f}kHz  "
    f"Rdson={Rdson*1e3:.0f}mΩ  Vf={Vf_diode:.1f}V  "
    f"4×MSC025SMA120B4 + SiC Schottky",
    fontsize=11, fontweight='bold'
)

# Panel 1: Efficiency vs output power
ax = axes[0]
colors_eff = {200: 'darkorange', 400: 'steelblue', 650: 'green'}
for V_out_val in V_out_plot:
    ax.plot(P_sweep / 1e3, results_by_vout[V_out_val],
            color=colors_eff[V_out_val], linewidth=2,
            label=f"V_out = {V_out_val} V")

ax.axhline(y=96, color='red', linestyle='--', alpha=0.5, label='96% target')
ax.axhline(y=97.5, color='green', linestyle='--', alpha=0.5, label='97.5% peak')
ax.set_xlabel("Output Power (kW)")
ax.set_ylabel("Efficiency (%)")
ax.set_title("Efficiency vs Output Power")
ax.set_xlim(0.5, 32)
ax.set_ylim(88, 100)
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)

# Panel 2: Loss breakdown (stacked bar)
ax = axes[1]
V_out_bars = [150, 200, 300, 400, 500, 650]
bar_data = {'Primary Cond.': [], 'Primary Sw.': [],
            'Diode Cond.': [], 'Transformer': [], 'Fixed': []}

for V_out_val in V_out_bars:
    I_val = min(P_rated / V_out_val, I_out_max)
    P_actual = V_out_val * I_val
    r = compute_losses(P_actual, V_out_val)
    bar_data['Primary Cond.'].append(r['P_cond_pri'])
    bar_data['Primary Sw.'].append(r['P_sw_pri'])
    bar_data['Diode Cond.'].append(r['P_diode_sec'])
    bar_data['Transformer'].append(r['P_xfmr'])
    bar_data['Fixed'].append(r['P_fixed'])

x_pos = np.arange(len(V_out_bars))
bottom = np.zeros(len(V_out_bars))
bar_colors = ['#e53935', '#fb8c00', '#7b1fa2', '#43a047', '#1e88e5']

for (label, values), color in zip(bar_data.items(), bar_colors):
    ax.bar(x_pos, values, bottom=bottom, label=label, color=color, width=0.6)
    bottom += np.array(values)

ax.set_xticks(x_pos)
ax.set_xticklabels([f"{v}V" for v in V_out_bars])
ax.set_xlabel("Output Voltage")
ax.set_ylabel("Loss (W)")
ax.set_title("Loss Breakdown at Rated Power")
ax.legend(fontsize=7, loc='upper left')
ax.grid(True, alpha=0.3, axis='y')

# Panel 3: Efficiency vs V_out at several power levels
ax = axes[2]
V_out_fine = np.linspace(150, 650, 100)
P_levels = [5000, 10000, 20000, 30000]
colors_pl = plt.cm.cool(np.linspace(0.1, 0.9, len(P_levels)))

for P_val, color in zip(P_levels, colors_pl):
    eta_vs_vout = []
    for V_out_val in V_out_fine:
        I_val = min(P_val / V_out_val, I_out_max)
        P_actual = V_out_val * I_val
        r = compute_losses(P_actual, V_out_val)
        eta_vs_vout.append(r['eta'] * 100)
    ax.plot(V_out_fine, eta_vs_vout, color=color, linewidth=2,
            label=f"P = {P_val/1e3:.0f} kW")

ax.axhline(y=96, color='red', linestyle='--', alpha=0.5, label='96% target')
ax.axhline(y=97.5, color='green', linestyle='--', alpha=0.5, label='97.5% peak')
ax.set_xlabel("Output Voltage (V)")
ax.set_ylabel("Efficiency (%)")
ax.set_title("Efficiency vs Output Voltage")
ax.set_xlim(150, 650)
ax.set_ylim(88, 100)
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)

plt.tight_layout()
import os
out_dir = os.path.dirname(os.path.abspath(__file__))
out_path = os.path.join(out_dir, "polymorphic_efficiency_map.png")
plt.savefig(out_path, dpi=150)
print(f"Plot saved: {out_path}")
print()
print("=" * 72)
print("EFFICIENCY MODEL COMPLETE")
print("=" * 72)
