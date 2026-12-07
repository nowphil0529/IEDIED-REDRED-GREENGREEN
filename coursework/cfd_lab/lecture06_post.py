"""Lecture 6 Problem 3 post-processing: velocity profiles and Darcy friction factor.

Units: SI (m, kg, s, Pa). Usage: python lecture06_post.py cases/<name>/case.json
Needs the solved case open in the running session (reference values rho, V set).
Darcy f two ways in the fully developed region:
  1) wall shear: f = 4 Cf = 8 tau_w / (rho V^2)
  2) pressure gradient: f = (-dp/dx) D / (rho V^2 / 2)
Saves profiles/skin friction/pressure plots and summary.json next to case.json.
"""
import json
import os
import sys

import matplotlib.pyplot as plt
import numpy as np

from lab import connect

X_CUTS_MM = [5, 10, 20, 50, 300]
FD_RANGE = (0.30, 0.45)  # m, fully developed window (away from the outlet)
F_MOODY = 0.0285  # lecture p.11, moody_NEL(0, 0.02, 13690)

case_file = os.path.abspath(sys.argv[1])
case_dir = os.path.dirname(case_file)
case = json.load(open(case_file))
R, L = case["geometry"]["R"], case["geometry"]["L"]
D = 2 * R
rho, mu = case["physics"]["material"]["density"], case["physics"]["material"]["viscosity"]

solver = connect()
s = solver.settings
V = s.setup.boundary_conditions.velocity_inlet["velocity_inlet"].momentum.velocity_magnitude.value()
Re = rho * V * D / mu

work = os.path.join(case_dir, "work")
nodes_csv, wall_csv, axis_csv = (os.path.join(work, n) for n in ("nodes.csv", "wall.csv", "axis.csv"))
s.file.export.ascii(file_name=nodes_csv,
                    surface_name_list=["interior-fluid", "axis", "wall", "velocity_inlet", "pressure_outlet"],
                    delimiter="comma", quantities=["axial-velocity"], location="node")
s.file.export.ascii(file_name=wall_csv, surface_name_list=["wall"], delimiter="comma",
                    quantities=["wall-shear", "skin-friction-coef", "y-plus", "pressure"], location="cell-center")
s.file.export.ascii(file_name=axis_csv, surface_name_list=["axis"], delimiter="comma",
                    quantities=["pressure", "axial-velocity"], location="cell-center")


def load(path):
    d = np.genfromtxt(path, delimiter=",", skip_header=1)
    return d[np.argsort(d[:, 1])]


nodes = np.genfromtxt(nodes_csv, delimiter=",", skip_header=1)
wall, axis = load(wall_csv), load(axis_csv)
xw, tau, cf, yplus, pw = wall[:, 1], np.abs(wall[:, 3]), wall[:, 4], wall[:, 5], wall[:, 6]
xa, pa, ua = axis[:, 1], axis[:, 3], axis[:, 4]

# --- 1) velocity profiles
colors = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#6250d6"]
x, r, u = nodes[:, 1], nodes[:, 2], nodes[:, 3]
xs = np.unique(x)
fig, ax = plt.subplots(figsize=(7, 4.5))
centerline = {}
for k, xc in enumerate(X_CUTS_MM):
    xn = xs[np.argmin(abs(xs - xc * 1e-3))]
    sel = np.isclose(x, xn)
    rr, idx = np.unique(r[sel], return_index=True)
    uu = u[sel][idx]
    centerline[xc] = float(uu[0])
    ax.plot(rr * 1e3, uu, color=colors[k], lw=2, marker="o", ms=3, label=f"x = {xn * 1e3:g} mm")
ax.set_xlabel("Radial position r [mm]")
ax.set_ylabel("Axial velocity [m/s]")
ax.set_xlim(0, R * 1e3)
ax.set_ylim(0, None)
ax.grid(color="#e5e4e0", lw=0.8)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.legend(frameon=False, loc="lower left")
fig.tight_layout()
fig.savefig(os.path.join(case_dir, "xy_vel_profile.png"), dpi=150)

# --- 2) Darcy friction factor
fd = (xw >= FD_RANGE[0]) & (xw <= FD_RANGE[1])
cf_fd = float(cf[fd].mean())
f_shear = 4 * cf_fd
f_shear_direct = float(8 * tau[fd].mean() / (rho * V**2))  # same thing without Fluent's reference values
fa = (xa >= FD_RANGE[0]) & (xa <= FD_RANGE[1])
dpdx = float(np.polyfit(xa[fa], pa[fa], 1)[0])
f_dp = -dpdx * D / (0.5 * rho * V**2)
dp_total = float(pa[0] - pa[-1])  # whole pipe, includes the entrance region
f_total = dp_total / (L / D) / (0.5 * rho * V**2)
f_blasius = 0.316 * Re**-0.25

fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(xw, cf, color="#2a78d6", lw=2, label="wall")
ax.set_xlabel("Position x [m]")
ax.set_ylabel("Skin friction coefficient Cf")
ax.set_ylim(0, None)
ax.grid(color="#e5e4e0", lw=0.8)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(case_dir, "xy_skin_friction.png"), dpi=150)

fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(xa, pa, color="#2a78d6", lw=2, label="axis")
ax.set_xlabel("Position x [m]")
ax.set_ylabel("Static pressure [Pa]")
ax.grid(color="#e5e4e0", lw=0.8)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(case_dir, "xy_pressure_axis.png"), dpi=150)

summary = {
    "Re": Re,
    "centerline_velocity_m_s": centerline,
    "fully_developed_window_m": FD_RANGE,
    "Cf_fd": cf_fd,
    "tau_w_fd_Pa": float(tau[fd].mean()),
    "yplus_fd": float(yplus[fd].mean()),
    "f_from_Cf": f_shear,
    "f_from_tau_direct": f_shear_direct,
    "dpdx_fd_Pa_per_m": dpdx,
    "f_from_dpdx": f_dp,
    "dp_total_Pa": dp_total,
    "f_whole_pipe_incl_entrance": f_total,
    "f_moody_lecture": F_MOODY,
    "f_blasius": f_blasius,
    "err_f_Cf_vs_moody_pct": (f_shear - F_MOODY) / F_MOODY * 100,
    "err_f_dp_vs_moody_pct": (f_dp - F_MOODY) / F_MOODY * 100,
}
json.dump(summary, open(os.path.join(case_dir, "summary.json"), "w"), indent=2)
print(json.dumps(summary, indent=2))
