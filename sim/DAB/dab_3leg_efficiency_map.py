"""
3-Leg Interleaved DAB Efficiency & ZVS Region Model (Rev 1.0)

Per-leg is a single-phase DAB per Microchip DS70005603A (11 kW DAB Demo).
Module stacks three such legs bus-paralleled, PWM phase-shifted 120°.

This script computes:
  1. Per-leg SPS power transfer P = n*V1*V2*D*(1-D) / (2*Fsw*L), D = theta/pi
  2. Required phase-shift theta for a given V_BUS, V_OUT, F_sw, power level
  3. ZVS boundary for primary + secondary FBs
  4. Loss breakdown (conduction + switching + magnetics + gate + aux)
  5. Per-leg efficiency map over (V_OUT, load)
  6. Module-level efficiency incorporating 3-leg triplen cancellation

Inputs hardcoded from DS70005603A §4 (Payton 63166 TX + Payton 63296 shim).

Usage:
    python dab_3leg_efficiency_map.py
    (produces dab_3leg_efficiency.png)
"""

import numpy as np
import matplotlib.pyplot as plt


# ---- Per-leg reference values from DS70005603A ----
V_BUS_NOM = 750.0          # V, PFC bus nominal (Rev 1.0 setpoint)
V_BUS_MIN = 700.0          # V, full-power lower
V_BUS_MAX = 850.0          # V, full-power upper
V_OUT_MIN = 150.0          # V (module spec)
V_OUT_MAX = 900.0          # V (module spec, 950 V OVP)
F_SW_NOM = 100e3           # Hz
F_SW_MIN = 65e3
F_SW_MAX = 230e3
N_RATIO = 20.0 / 14.0      # Payton 63166 turns ratio
L_LEAKAGE = 30e-6          # H, max
L_SHIM = 47e-6             # H
L_TOTAL = L_LEAKAGE + L_SHIM  # = 77 uH

P_LEG_NOM = 10e3           # W per leg
P_LEG_MAX = 11e3           # W per leg peak (DS70005603A 10.8 kW rated)
P_MODULE = 3 * P_LEG_NOM   # W = 30 kW

# FET spec (MSC025SMA120B4, TO-247-4)
R_DSON = 0.025             # Ohm
C_OSS = 800e-12            # F at 750 V op point
T_DEAD = 100e-9            # s

# Per-leg loss coefficients (rough, matched to §6 loss budget in docs)
TX_LOSS_FULL = 75.0        # W at 10 kW
SHIM_LOSS_FULL = 18.0      # W at 10 kW
GATE_LOSS = 3.0            # W for 8 gate drivers
AUX_LOSS = 5.0             # W per leg (flyback + buck + LDO)


def sps_power(V1, V2, D, Fsw, L=L_TOTAL, n=N_RATIO):
    """DS70005603A Eqn 2-5: P = n*V1*V2*D(1-D) / (2*Fsw*L)."""
    return n * V1 * V2 * D * (1 - D) / (2 * Fsw * L)


def theta_for_power(V1, V2, P, Fsw, L=L_TOTAL, n=N_RATIO):
    """Solve SPS power eqn for D = theta/pi. Returns smaller (lossless) root."""
    k = n * V1 * V2 / (2 * Fsw * L)  # max power at D=0.5
    if P >= k:
        return None  # exceeds max
    # D^2 - D + P/k = 0 -> D = (1 - sqrt(1 - 4P/k)) / 2
    disc = 1 - 4 * P / k
    D = (1 - np.sqrt(disc)) / 2
    return D * np.pi  # theta in rad


def inductor_current_rms(V1, V2, D, Fsw, L=L_TOTAL, n=N_RATIO):
    """Rough RMS of trapezoidal I_L. Not exact — used for conduction loss."""
    # Approximate peak current at switching instant (triangular approximation)
    I_peak = D * V1 / (2 * Fsw * L) + n * V2 / (2 * Fsw * L) * (1 - D)
    I_rms = I_peak / np.sqrt(3)  # triangular approximation
    return I_rms


def zvs_margin(I_L, V_bridge=750, Coss=C_OSS, t_dead=T_DEAD):
    """Check ZVS condition: I_L > I_ZVS_min = 2*Coss*V / t_dead."""
    I_zvs_min = 2 * Coss * V_bridge / t_dead
    return I_L - I_zvs_min  # positive = ZVS achieved


def per_leg_efficiency(V_OUT, P_leg, V_BUS=V_BUS_NOM, Fsw=F_SW_NOM):
    """Estimate per-leg efficiency at operating point."""
    # Clamp P_leg below current-limit region (60 A / 3 legs = 20 A per leg)
    I_out = P_leg / V_OUT
    if I_out > 20.0:
        P_leg = 20.0 * V_OUT
    if P_leg < 50:
        return 0.0

    theta = theta_for_power(V_BUS, V_OUT, P_leg, Fsw)
    if theta is None:
        return 0.0

    D = theta / np.pi
    I_rms = inductor_current_rms(V_BUS, V_OUT, D, Fsw)

    # Conduction loss: primary 4 FETs + secondary 4 FETs @ I_rms each half-cycle
    P_cond_pri = 4 * I_rms**2 * R_DSON
    P_cond_sec = 4 * (I_rms / N_RATIO)**2 * R_DSON  # secondary sees n:1 scaled current

    # Switching loss: hard-switching fraction at ZVS boundary
    zvs = zvs_margin(I_rms)
    if zvs > 0:
        P_sw = 5.0  # small residual
    else:
        P_sw = 20.0  # fallback when hard-switched

    # Magnetics loss scales ~P_leg (core loss modest, I² copper)
    P_mag = (TX_LOSS_FULL + SHIM_LOSS_FULL) * (P_leg / P_LEG_NOM)

    P_loss = P_cond_pri + P_cond_sec + P_sw + P_mag + GATE_LOSS + AUX_LOSS
    eta = P_leg / (P_leg + P_loss)
    return eta * 100


def module_efficiency(V_OUT, P_module):
    """Module = 3 legs, triplen ripple cancellation does not change η materially
       but loss sum is 3× per-leg at equal share."""
    P_leg = P_module / 3
    eta_leg = per_leg_efficiency(V_OUT, P_leg)
    return eta_leg  # per-leg approximation


def plot_efficiency_map():
    V_out_arr = np.linspace(V_OUT_MIN, V_OUT_MAX, 50)
    load_frac = np.linspace(0.1, 1.0, 20)  # 10% to 100% of rated power

    eta_grid = np.zeros((len(load_frac), len(V_out_arr)))
    for i, lf in enumerate(load_frac):
        for j, V in enumerate(V_out_arr):
            P_target = lf * P_MODULE
            # Current-limit region: cap I_out at 60 A total
            I_max_total = 60.0
            P_actual = min(P_target, V * I_max_total)
            eta_grid[i, j] = module_efficiency(V, P_actual)

    # Plot
    fig, ax = plt.subplots(figsize=(10, 6))
    c = ax.pcolormesh(V_out_arr, load_frac * 100, eta_grid, cmap="viridis",
                      vmin=90, vmax=99, shading="auto")
    fig.colorbar(c, ax=ax, label="Per-leg Efficiency (%)")
    ax.set_xlabel("V_OUT (V)")
    ax.set_ylabel("Load (% of 30 kW)")
    ax.set_title("PDU-Micro 30 kW 3-Leg Interleaved DAB — Per-Leg Efficiency\n"
                 f"(V_BUS = {V_BUS_NOM:.0f} V, F_sw = {F_SW_NOM/1e3:.0f} kHz, "
                 f"L_total = {L_TOTAL*1e6:.0f} µH, n = {N_RATIO:.2f})")
    ax.axvline(500, color="white", linestyle="--", alpha=0.5, label="Constant-power knee")
    ax.axvline(750, color="red", linestyle="--", alpha=0.5, label="Unity V_BUS/n ≈ 525 V (actually here for V_OUT=V_BUS)")
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig("dab_3leg_efficiency_map.png", dpi=150)
    print("Saved dab_3leg_efficiency_map.png")


def print_operating_points():
    print("\nPer-leg operating points (V_BUS = 750 V, F_sw = 100 kHz, L = 77 µH):")
    print(f"{'V_OUT':>8} {'P_leg':>8} {'theta°':>8} {'eta %':>8}")
    for V_out in [150, 300, 500, 750, 900]:
        P = min(10e3, 20 * V_out)  # 20 A per-leg cap
        theta = theta_for_power(V_BUS_NOM, V_out, P, F_SW_NOM)
        if theta is None:
            print(f"{V_out:>8} exceeds max power")
            continue
        eta = per_leg_efficiency(V_out, P)
        print(f"{V_out:>8} {P:>8.0f} {np.degrees(theta):>8.1f} {eta:>8.2f}")


if __name__ == "__main__":
    print_operating_points()
    try:
        plot_efficiency_map()
    except ImportError:
        print("(matplotlib not available — skipping plot)")
