"""Compare Fluent axial-velocity profile at x = 5 mm with the hand calculation.

Units: SI (m, m/s). Usage: python compare_x5.py run_20x10
Hand calculation (fully developed): u(r) = 2 V_avg (1 - r^2 / R^2).
"""
import os
import sys

import matplotlib.pyplot as plt
import numpy as np

R, V_AVG, X_CUT = 0.01, 0.01, 0.005  # m, m/s, m
RHO, MU, D = 1.225, 1.7894e-5, 0.02

run_dir = sys.argv[1]
data = np.genfromtxt(os.path.join(run_dir, "nodes.csv"), delimiter=",", skip_header=1)
x, r, u = data[:, 1], data[:, 2], data[:, 3]
sel = np.isclose(x, X_CUT, atol=1e-9)
order = np.argsort(r[sel])
r5, u5 = r[sel][order], u[sel][order]
r5, idx = np.unique(r5, return_index=True)  # nodes shared by several surfaces appear twice
u5 = u5[idx]

u_hand = 2 * V_AVG * (1 - r5**2 / R**2)
Re = RHO * V_AVG * D / MU

print(f"Re = {Re:.2f}, entrance length (hand) = {0.05 * Re * D * 1e3:.1f} mm")
print(f"{'r [mm]':>7} {'Fluent [m/s]':>13} {'Hand [m/s]':>11} {'diff [%]':>9}")
for ri, uf, uh in zip(r5, u5, u_hand):
    diff = (uf - uh) / uh * 100 if uh > 0 else float("nan")
    print(f"{ri*1e3:7.1f} {uf:13.5f} {uh:11.5f} {diff:9.1f}")

Q_in = np.pi * R**2 * V_AVG
Q_x5 = np.trapezoid(u5 * 2 * np.pi * r5, r5)
print(f"Centerline: Fluent {u5[0]:.5f} m/s vs hand V_max {2*V_AVG:.5f} m/s "
      f"({(u5[0] - 2*V_AVG) / (2*V_AVG) * 100:+.1f} %)")
print(f"Flow rate check at x = 5 mm: {Q_x5:.4e} vs inlet {Q_in:.4e} m^3/s "
      f"({(Q_x5 - Q_in) / Q_in * 100:+.2f} %)")

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(r5, u5, color="#2a78d6", lw=2, marker="o", ms=5, label="Fluent, x = 5 mm")
r_fine = np.linspace(0, R, 200)
ax.plot(r_fine, 2 * V_AVG * (1 - r_fine**2 / R**2), color="#eb6834", lw=2, ls="--",
        label="Hand calc. (fully developed)")
ax.set_xlabel("Position r [m]")
ax.set_ylabel("Axial velocity [m/s]")
ax.set_title(f"Velocity profile at x = 5 mm ({os.path.basename(run_dir)} mesh)", loc="left")
ax.set_xlim(0, R)
ax.set_ylim(0, 0.021)
ax.grid(color="#e5e4e0", lw=0.8)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.legend(frameon=False)
fig.tight_layout()
out = os.path.join(run_dir, "profile_x5mm.png")
fig.savefig(out, dpi=150)
print("saved", out)
