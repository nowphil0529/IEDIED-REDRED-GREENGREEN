"""Export node data from the running session and compare pipe velocity profiles with theory.

Units: SI. Usage: python pipe_profile.py cases/<name>/case.json <x_mm> [<x_mm> ...]
Theory (fully developed laminar): u(r) = 2 V_avg (1 - r^2/R^2), L_e = 0.05 Re D.
V_avg is read from the session's velocity_inlet, so it follows any change made with fl_cmd.py.
Saves snapshots/profile.png and prints the centerline comparison.
"""
import json
import os
import sys

import matplotlib.pyplot as plt
import numpy as np

from lab import SNAP_DIR, connect

case_file = os.path.abspath(sys.argv[1])
case = json.load(open(case_file))
x_cuts = [float(v) * 1e-3 for v in sys.argv[2:]]
R = case["geometry"]["R"]
mat = case["physics"]["material"]

solver = connect()
s = solver.settings
V = s.setup.boundary_conditions.velocity_inlet["velocity_inlet"].momentum.velocity_magnitude.value()
csv = os.path.join(os.path.dirname(case_file), "work", "nodes.csv")
s.file.export.ascii(
    file_name=csv,
    surface_name_list=["interior-fluid", "axis", "wall", "velocity_inlet", "pressure_outlet"],
    delimiter="comma",
    quantities=["axial-velocity"],
    location="node",
)

data = np.genfromtxt(csv, delimiter=",", skip_header=1)
x, r, u = data[:, 1], data[:, 2], data[:, 3]
Re = mat["density"] * V * 2 * R / mat["viscosity"]
print(f"V_avg = {V} m/s, Re = {Re:.2f}, L_e (hand) = {0.05 * Re * 2 * R * 1e3:.1f} mm, "
      f"u_max (hand) = {2 * V:.5f} m/s")

colors = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6"]
fig, ax = plt.subplots(figsize=(7, 4.5))
for k, xc in enumerate(x_cuts):
    xs = np.unique(x)
    xn = xs[np.argmin(abs(xs - xc))]  # nearest node column
    sel = np.isclose(x, xn)
    rr, idx = np.unique(r[sel], return_index=True)
    uu = u[sel][idx]
    print(f"x = {xn*1e3:6.2f} mm: centerline {uu[0]:.5f} m/s ({(uu[0] - 2*V) / (2*V) * 100:+.1f} % vs hand)")
    ax.plot(rr, uu, color=colors[k % len(colors)], lw=2, marker="o", ms=4, label=f"Fluent, x = {xn*1e3:g} mm")
rf = np.linspace(0, R, 200)
ax.plot(rf, 2 * V * (1 - rf**2 / R**2), color="#52514e", lw=2, ls="--", label="Hand calc. (fully developed)")
ax.set_xlabel("Position r [m]")
ax.set_ylabel("Axial velocity [m/s]")
ax.set_xlim(0, R)
ax.set_ylim(0, 2.1 * V)
ax.grid(color="#e5e4e0", lw=0.8)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.legend(frameon=False)
fig.tight_layout()
os.makedirs(SNAP_DIR, exist_ok=True)
out = os.path.join(SNAP_DIR, "profile.png")
fig.savefig(out, dpi=150)
print("saved", out)
