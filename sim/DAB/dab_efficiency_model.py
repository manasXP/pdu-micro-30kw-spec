#!/usr/bin/env python3
"""
DEPRECATED (Rev 0.8) — Replaced by polymorphic_efficiency_map.py
This script modeled the 3-phase interleaved DAB topology which was replaced
by the Microchip Polymorphic asymmetric dual full-bridge DC-DC converter.
Retained for historical reference only.

DAB (Dual Active Bridge) — Efficiency Model
PDU 30 kW DC-DC Stage (3 x 10 kW interleaved phases)

Estimates DAB converter efficiency across the full operating range by
modeling individual loss components: MOSFET conduction, switching (ZVS
and hard-switching), transformer core and copper losses, and series
inductor losses.

Design parameters from:
  - 02-Magnetics Design.md: Ls = 47 uH, n = 1.0, fs = 100 kHz,
    E65/32/27 core (3C97), Np = Ns = 20
  - 03-DAB Power Transfer Analysis.md: operating points, efficiency targets
  - Microchip SiC Device Selection.md: MSC080SMA120B —
    Rdson = 80 mOhm (150 deg C), Coss = 100 pF, Qg = 45 nC
  - Microchip DAB Reference Design.md: 8 switches per phase

Outputs:
  1. Efficiency vs output power at V2 = 400V, 600V, 800V
  2. Loss breakdown at rated power for each V2
  3. Saved plot: dab_efficiency_model.png
  4. Console efficiency and loss tables
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ── Design Parameters ──────────────────────────────────────────────

# DAB converter
n       = 1.0          # transformer turns ratio
fs      = 100e3        # switching frequency (Hz)
Ls      = 47e-6        # total series inductance referred to primary (H)
P_rated = 10e3         # rated power per phase (W)

# MOSFET parameters (MSC080SMA120B, Microchip SiC)
Rdson   = 80e-3        # on-resistance at Tj = 150 deg C (Ohm)
Coss    = 100e-12      # output capacitance at 800V (F)
Qg      = 45e-9        # total gate charge (C)
Vgs     = 18.0         # gate drive voltage (V)
t_dead  = 150e-9       # dead time (s)
Vf_body = 3.5          # body diode forward voltage (V)
N_sw    = 8            # switches per phase (4 primary + 4 secondary)

# Transformer parameters (E65/32/27, 3C97 ferrite)
Np      = 20           # primary turns
Ns      = 20           # secondary turns
Ae      = 540e-6       # effective core area (m^2) — E65/32/27
Ve      = 79.1e-6      # effective core volume (m^3) — E65/32/27
le      = 147e-3       # effective magnetic path length (m)
# Steinmetz parameters for 3C97 ferrite (approximate)
# Pv = k_se * f^alpha * B_peak^beta  [W/m^3, Hz, T]
# Fitted to ~80 kW/m^3 at 100 kHz, 100 mT (typical 3C97 data)
k_se    = 5.0          # Steinmetz coefficient [W/m^3 / (Hz^alpha * T^beta)]
alpha   = 1.3          # frequency exponent
beta    = 2.5          # flux density exponent
# Winding resistance (approximate from wire gauge and turns)
R_pri   = 30e-3        # primary winding AC resistance at 100 kHz (Ohm)
R_sec   = 30e-3        # secondary winding AC resistance at 100 kHz (Ohm)

# External series inductor (PQ40/40, Kool-Mu or similar)
# ~37 uH of the total 47 uH Ls
R_ind   = 20e-3        # inductor winding resistance (Ohm)
# Inductor core loss estimated as 30% of transformer core loss (smaller core)
ind_core_loss_factor = 0.30

# Fixed overhead losses per phase
P_gate  = Qg * Vgs * fs * N_sw  # gate drive loss (W)
P_aux   = 5.0          # auxiliary circuits, sensing, control (W per phase)
P_pcb   = 10.0         # PCB trace, busbar, connector losses (W per phase)

# ── Helper Functions ──────────────────────────────────────────────

def dab_power_sps(phi, V1, V2, n=1.0, fs=100e3, Ls=47e-6):
    """SPS power transfer equation."""
    return n * V1 * V2 * phi * (np.pi - np.abs(phi)) / (2 * np.pi**2 * fs * Ls)


def required_phi(P, V1, V2, n=1.0, fs=100e3, Ls=47e-6):
    """Find phi for a given power level (numerical)."""
    if P <= 0:
        return 0.0
    phi_sweep = np.linspace(0.001, np.pi / 2, 20000)
    P_sweep = dab_power_sps(phi_sweep, V1, V2, n, fs, Ls)
    idx = np.argmin(np.abs(P_sweep - P))
    return phi_sweep[idx]


def inductor_rms_current_sps(phi, V1, V2, n=1.0, fs=100e3, Ls=47e-6):
    """
    Exact RMS inductor current for SPS modulation.

    Under SPS, the inductor current is piecewise linear with two slopes
    per half-period. The RMS value is computed from the trapezoidal
    waveform defined by the currents at the switching instants.

    i1 = current at primary switch instant (t=0)
    i2 = current at secondary switch instant (t = phi/(2*pi*fs))

    From half-cycle symmetry (i(T/2) = -i(0)):
    i1 = [n*V2*(pi - 2*phi) - V1*pi] / (4*pi*fs*Ls)
    i2 = i1 + (V1 + n*V2)*phi / (2*pi*fs*Ls)

    I_rms = sqrt((1/pi) * integral of i_L^2 over half period)
    """
    omega = 2 * np.pi * fs
    # Currents at switching instants (derived from half-cycle symmetry)
    denom = 4 * np.pi * fs * Ls
    i1 = (n * V2 * (np.pi - 2 * phi) - V1 * np.pi) / denom
    i2 = i1 + (V1 + n * V2) * phi / (2 * np.pi * fs * Ls)

    # The waveform over one half-period [0, pi/omega] has two linear segments:
    # Segment 1: t in [0, phi/omega], current goes from i1 to i2
    # Segment 2: t in [phi/omega, pi/omega], current goes from i2 to -i1
    #
    # RMS of a linear segment from ia to ib over duration dt:
    # I_rms_seg^2 = (ia^2 + ia*ib + ib^2) / 3

    # Normalized durations (fractions of half-period)
    if phi < 0.001:
        # Near-zero phase shift: current is approximately zero
        return 0.0

    d1 = phi / np.pi          # segment 1 fraction
    d2 = 1.0 - d1             # segment 2 fraction

    seg1_rms2 = (i1**2 + i1 * i2 + i2**2) / 3.0
    seg2_rms2 = (i2**2 + i2 * (-i1) + (-i1)**2) / 3.0

    I_rms2 = d1 * seg1_rms2 + d2 * seg2_rms2
    return np.sqrt(max(I_rms2, 0))


def zvs_check(phi, V1, V2, n=1.0, fs=100e3, Ls=47e-6, Coss=100e-12, t_dead=150e-9):
    """
    Check ZVS conditions for primary and secondary bridges.
    Returns (pri_zvs: bool, sec_zvs: bool).
    """
    denom = 4 * np.pi * fs * Ls
    i1 = (n * V2 * (np.pi - 2 * phi) - V1 * np.pi) / denom
    i2 = i1 + (V1 + n * V2) * phi / (2 * np.pi * fs * Ls)

    I_zvs_pri = 2 * V1 * Coss / t_dead
    I_zvs_sec = 2 * V2 * Coss / t_dead

    pri_zvs = np.abs(i1) > I_zvs_pri
    sec_zvs = i2 > I_zvs_sec
    return pri_zvs, sec_zvs


def v1_from_v2(V2):
    """PFC bus voltage as function of output voltage (adaptive)."""
    return np.clip(650 + (V2 - 200) * (920 - 650) / (1000 - 200), 650, 920)


# ── Loss Model ────────────────────────────────────────────────────

def compute_losses(P_out, V2, V1=None):
    """
    Compute all loss components for one DAB phase.

    Parameters
    ----------
    P_out : float
        Output power per phase (W).
    V2 : float
        Output (secondary) DC voltage (V).
    V1 : float or None
        Primary bus voltage. If None, uses adaptive V1.

    Returns
    -------
    dict with loss components and total efficiency.
    """
    if V1 is None:
        V1 = v1_from_v2(V2)

    phi = required_phi(P_out, V1, V2, n, fs, Ls)
    I_rms = inductor_rms_current_sps(phi, V1, V2, n, fs, Ls)

    # 1. MOSFET conduction loss: I_rms^2 * Rdson * N_sw
    # Each switch carries the inductor current for approximately half the time.
    # For a full-bridge, 2 switches conduct at any time per bridge.
    # Total conduction loss = I_rms^2 * Rdson * 4 (two bridges, two switches each)
    # But with n=1, primary and secondary have similar currents, so
    # P_cond = I_rms_pri^2 * Rdson * 4 + I_rms_sec^2 * Rdson * 4
    # With n=1: I_rms_sec ~ I_rms_pri (referred), so:
    I_rms_pri = I_rms
    I_rms_sec = I_rms * V1 / (n * V2) if V2 > 0 else I_rms  # approximate
    # More accurate: secondary current = primary current / n (referred)
    I_rms_sec = I_rms / n  # referred to secondary through turns ratio

    P_cond_pri = I_rms_pri**2 * Rdson * 4   # 4 primary switches, 2 conducting at a time
    P_cond_sec = I_rms_sec**2 * Rdson * 4   # 4 secondary switches
    P_cond = P_cond_pri + P_cond_sec

    # 2. Switching losses
    pri_zvs, sec_zvs = zvs_check(phi, V1, V2, n, fs, Ls, Coss, t_dead)

    # ZVS transition: only Coss energy loss (Eoff), turn-on is lossless
    # E_coss = 0.5 * Coss * V^2 per switch per transition, 2 transitions per period
    E_coss_pri = 0.5 * Coss * V1**2
    E_coss_sec = 0.5 * Coss * V2**2

    if pri_zvs:
        # ZVS: only Coss discharge loss (much reduced)
        P_sw_pri = E_coss_pri * fs * 4  # 4 switches, turn-off only
    else:
        # Hard switching: estimate Eon + Eoff from typical SiC data
        # Hard-switching loss ~ 3-5x the Coss energy due to overlap
        P_sw_pri = E_coss_pri * fs * 4 * 5.0  # 5x penalty for hard switching

    if sec_zvs:
        P_sw_sec = E_coss_sec * fs * 4
    else:
        P_sw_sec = E_coss_sec * fs * 4 * 5.0

    P_sw = P_sw_pri + P_sw_sec

    # 3. Body diode conduction during dead time
    # Each dead-time interval: body diode carries I_L for t_dead
    # 4 transitions per period per bridge = 8 total dead-time events
    # Average body diode loss ~ Vf * I_avg_during_deadtime * (t_dead * 8 * fs)
    # Approximate: I_avg ~ I_rms * 0.7 (average vs rms)
    P_diode = Vf_body * I_rms * 0.7 * t_dead * 8 * fs

    # 4. Transformer core loss (Steinmetz equation with square-wave)
    # For square-wave excitation: delta_B = V1 / (4 * Np * fs * Ae)
    delta_B = V1 / (4 * Np * fs * Ae)  # peak-to-peak flux density (T)
    B_peak = delta_B / 2  # peak flux density (T)

    # Steinmetz: Pv = k * f^alpha * B_peak^beta  (W/m^3, Hz, T)
    Pv = k_se * fs**alpha * B_peak**beta  # W/m^3
    P_core_xfmr = Pv * Ve

    # 5. Transformer copper loss
    P_cu_xfmr = I_rms_pri**2 * R_pri + I_rms_sec**2 * R_sec

    # 6. Series inductor losses
    P_cu_ind = I_rms**2 * R_ind
    P_core_ind = P_core_xfmr * ind_core_loss_factor  # proportional estimate

    # 7. Fixed overhead
    P_fixed = P_gate + P_aux + P_pcb

    # Total losses
    P_magnetics = P_core_xfmr + P_cu_xfmr + P_core_ind + P_cu_ind
    P_total_loss = P_cond + P_sw + P_diode + P_magnetics + P_fixed

    # Efficiency
    if P_out > 0:
        P_in = P_out + P_total_loss
        eta = P_out / P_in
    else:
        eta = 0.0
        P_in = P_total_loss

    return {
        'P_out': P_out,
        'V1': V1,
        'V2': V2,
        'phi_deg': np.degrees(phi),
        'I_rms': I_rms,
        'P_cond': P_cond,
        'P_sw': P_sw,
        'P_diode': P_diode,
        'P_core_xfmr': P_core_xfmr,
        'P_cu_xfmr': P_cu_xfmr,
        'P_core_ind': P_core_ind,
        'P_cu_ind': P_cu_ind,
        'P_magnetics': P_magnetics,
        'P_gate': P_gate,
        'P_fixed': P_fixed,
        'P_total_loss': P_total_loss,
        'P_in': P_out + P_total_loss,
        'eta': eta,
        'pri_zvs': pri_zvs,
        'sec_zvs': sec_zvs,
    }


# ── Print Header ──────────────────────────────────────────────────
print("=" * 72)
print("DAB Efficiency Model — Per-Phase Loss Breakdown")
print("=" * 72)
print(f"n     = {n:.1f}")
print(f"fs    = {fs/1e3:.0f} kHz")
print(f"Ls    = {Ls*1e6:.0f} uH")
print(f"Rdson = {Rdson*1e3:.0f} mOhm  (MSC080SMA120B at 150 deg C)")
print(f"Coss  = {Coss*1e12:.0f} pF")
print(f"Qg    = {Qg*1e9:.0f} nC, Vgs = {Vgs:.0f} V")
print(f"N_sw  = {N_sw} switches per phase")
print(f"P_gate = {P_gate:.1f} W (fixed)")
print()

# ── Loss Breakdown at Rated Power ─────────────────────────────────
print("── Loss Breakdown at P_rated = 10 kW/phase ─────────────────")
print(f"{'V2':>5} {'V1':>5} {'phi':>6} {'I_rms':>6}"
      f" {'P_cond':>7} {'P_sw':>6} {'P_diod':>7} {'P_mag':>6} {'P_fix':>6}"
      f" {'P_loss':>7} {'eta':>7} {'ZVS':>10}")
print("-" * 90)

for V2_val in [200, 300, 400, 600, 800, 1000]:
    P_target = 10000 if V2_val >= 300 else 6667
    r = compute_losses(P_target, V2_val)
    zvs_str = ("Y" if r['pri_zvs'] else "N") + "/" + ("Y" if r['sec_zvs'] else "N")
    print(f"{r['V2']:>5.0f} {r['V1']:>5.0f} {r['phi_deg']:>6.1f} {r['I_rms']:>6.1f}"
          f" {r['P_cond']:>7.1f} {r['P_sw']:>6.1f} {r['P_diode']:>7.1f}"
          f" {r['P_magnetics']:>6.1f} {r['P_fixed']:>6.1f}"
          f" {r['P_total_loss']:>7.1f} {r['eta']*100:>6.2f}% {zvs_str:>10}")

print()

# ── Efficiency vs Power Curves ────────────────────────────────────
print("── Efficiency vs Output Power ──────────────────────────────")
V2_plot_values = [400, 600, 800]
P_sweep = np.linspace(500, 12000, 200)

results_by_v2 = {}
for V2_val in V2_plot_values:
    eta_list = []
    for P_val in P_sweep:
        r = compute_losses(P_val, V2_val)
        eta_list.append(r['eta'] * 100)
    results_by_v2[V2_val] = np.array(eta_list)

# Print a few key points
for V2_val in V2_plot_values:
    idx_max = np.argmax(results_by_v2[V2_val])
    P_best = P_sweep[idx_max]
    eta_best = results_by_v2[V2_val][idx_max]
    print(f"  V2 = {V2_val}V: peak eta = {eta_best:.2f}% at P = {P_best/1e3:.1f} kW")

print()

# ── Generate Plot ─────────────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(16, 5))
fig.suptitle(
    "DAB Efficiency Model — Per-Phase Analysis\n"
    f"n={n:.1f}  fs={fs/1e3:.0f} kHz  Ls={Ls*1e6:.0f} uH  "
    f"Rdson={Rdson*1e3:.0f} mOhm  Coss={Coss*1e12:.0f} pF  "
    f"N_sw={N_sw}",
    fontsize=11, fontweight='bold'
)

# ── Panel 1: Efficiency vs output power ───────────────────────────
ax = axes[0]
colors_eff = {'400': 'darkorange', '600': 'steelblue', '800': 'green'}
for V2_val in V2_plot_values:
    ax.plot(P_sweep / 1e3, results_by_v2[V2_val],
            color=colors_eff[str(V2_val)], linewidth=2,
            label=f"V2 = {V2_val} V")

ax.axhline(y=96, color='red', linestyle='--', alpha=0.5, label='96% target')
ax.axhline(y=98, color='green', linestyle='--', alpha=0.5, label='98% target')
ax.axvline(x=P_rated / 1e3, color='gray', linestyle=':', alpha=0.5,
           label=f'P_rated = {P_rated/1e3:.0f} kW')
ax.set_xlabel("Output Power per Phase (kW)")
ax.set_ylabel("Efficiency (%)")
ax.set_title("Efficiency vs Output Power")
ax.set_xlim(0.5, 12)
ax.set_ylim(90, 100)
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)

# ── Panel 2: Loss breakdown (stacked bar) at rated power ─────────
ax = axes[1]
V2_bars = [200, 300, 400, 600, 800, 1000]
bar_data = {'Conduction': [], 'Switching': [], 'Body Diode': [],
            'Magnetics': [], 'Fixed (gate+aux)': []}

for V2_val in V2_bars:
    P_target = 10000 if V2_val >= 300 else 6667
    r = compute_losses(P_target, V2_val)
    bar_data['Conduction'].append(r['P_cond'])
    bar_data['Switching'].append(r['P_sw'])
    bar_data['Body Diode'].append(r['P_diode'])
    bar_data['Magnetics'].append(r['P_magnetics'])
    bar_data['Fixed (gate+aux)'].append(r['P_fixed'])

x_pos = np.arange(len(V2_bars))
bottom = np.zeros(len(V2_bars))
bar_colors = ['#e53935', '#fb8c00', '#fdd835', '#43a047', '#1e88e5']

for (label, values), color in zip(bar_data.items(), bar_colors):
    ax.bar(x_pos, values, bottom=bottom, label=label, color=color, width=0.6)
    bottom += np.array(values)

ax.set_xticks(x_pos)
ax.set_xticklabels([f"{v}V" for v in V2_bars])
ax.set_xlabel("Output Voltage V2")
ax.set_ylabel("Loss per Phase (W)")
ax.set_title("Loss Breakdown at Rated Power")
ax.legend(fontsize=7, loc='upper left')
ax.grid(True, alpha=0.3, axis='y')

# ── Panel 3: Efficiency vs V2 at several power levels ────────────
ax = axes[2]
V2_fine = np.linspace(200, 1000, 100)
P_levels_plot = [3000, 5000, 7500, 10000]
colors_pl = plt.cm.cool(np.linspace(0.1, 0.9, len(P_levels_plot)))

for P_val, color in zip(P_levels_plot, colors_pl):
    eta_vs_v2 = []
    for V2_val in V2_fine:
        r = compute_losses(P_val, V2_val)
        eta_vs_v2.append(r['eta'] * 100)
    ax.plot(V2_fine, eta_vs_v2, color=color, linewidth=2,
            label=f"P = {P_val/1e3:.1f} kW")

ax.axhline(y=96, color='red', linestyle='--', alpha=0.5, label='96% target')
ax.axhline(y=98, color='green', linestyle='--', alpha=0.5, label='98% target')
ax.set_xlabel("Output Voltage V2 (V)")
ax.set_ylabel("Efficiency (%)")
ax.set_title("Efficiency vs Output Voltage")
ax.set_xlim(200, 1000)
ax.set_ylim(90, 100)
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)

plt.tight_layout()
out_path = "/Users/manaspradhan/Library/Mobile Documents/iCloud~md~obsidian/Documents/ClaudeNotes/__Workspaces/PDU-Micro/sim/dab_efficiency_model.png"
plt.savefig(out_path, dpi=150)
print(f"Plot saved: {out_path}")
print()

# ── System-Level Summary ──────────────────────────────────────────
print("── System-Level Efficiency (3 phases + overhead) ───────────")
print(f"{'V2':>5} {'P_total':>8} {'Phase_loss':>11} {'Sys_OH':>7} {'Total_loss':>11}"
      f" {'eta_sys':>8}")
print("-" * 55)

for V2_val in [200, 300, 400, 600, 800, 1000]:
    P_target = 10000 if V2_val >= 300 else 6667
    r = compute_losses(P_target, V2_val)
    P_total = P_target * 3 if V2_val >= 300 else P_target * 3
    phase_loss = r['P_total_loss'] * 3
    sys_overhead = 40  # W
    total_loss = phase_loss + sys_overhead
    eta_sys = P_total / (P_total + total_loss) * 100
    print(f"{V2_val:>5} {P_total:>8.0f} {phase_loss:>11.1f} {sys_overhead:>7.0f}"
          f" {total_loss:>11.1f} {eta_sys:>7.2f}%")

print()
print("=" * 72)
print("EFFICIENCY MODEL COMPLETE")
print("=" * 72)
