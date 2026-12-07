"""Lecture 5 Assignment 1 (Topic 2) post-processing on the running Fluent session.

Units: SI (m, m/s, Pa). Usage: python lecture05_post.py <out_dir>
Follows lecture slides 67-74:
  - line surfaces x = 5, 10, 20, 50, 100 mm; XY plot of velocity magnitude vs r
    with the hand-calculation curve loaded from a file (slide 73-74)
  - XY plot of wall shear stress along the wall (slide 67)
Entrance length L_e: first x where wall shear stress is within 2 % of its fully developed
value (slide 10 definition). Secondary: centerline velocity reaching 99 % of its
fully developed value. Writes PNGs and summary.json into out_dir.
"""
import json
import os
import sys

import numpy as np

from lab import connect, snapshot

R, L = 0.01, 0.1
RHO, MU = 1.225, 1.7894e-5
CUTS = [("x=0p005m", 0.005), ("x=0p010m", 0.010), ("x=0p020m", 0.020),
        ("x=0p050m", 0.050), ("x=0p100m", 0.100)]

out = os.path.abspath(sys.argv[1])
os.makedirs(out, exist_ok=True)
solver = connect()
s = solver.settings
V = s.setup.boundary_conditions.velocity_inlet["velocity_inlet"].momentum.velocity_magnitude.value()

# --- Line surfaces (slides 69-70); a newly read mesh drops them, so recreate if missing
ls = s.results.surfaces.line_surface
for name, x in CUTS:
    if name not in ls.keys():
        ls.create(name)
    ls[name].p0 = [x, 0.0, 0.0]  # Fluent expects 3 components even in 2D
    ls[name].p1 = [x, R, 0.0]

# --- Hand-calculation curve as a Fluent XY file (slide 73)
hand = os.path.join(out, "xy-vel-profile-hand-calculation.xy")
r = np.linspace(0, R, 21)
with open(hand, "w") as f:
    f.write('(title "Velocity Magnitude")\n(labels "Position" "Velocity Magnitude")\n\n')
    f.write('((xy/key/label "Hand-calculation")\n')
    f.writelines(f"{ri:.6e}\t{2 * V * (1 - ri**2 / R**2):.6e}\n" for ri in r)
    f.write(")\n")


def setup_xy(name, field, direction, surfaces):
    xy = s.results.plot.xy_plot
    if name not in xy.keys():
        xy.create(name)
    p = xy[name]
    p.y_axis_function = field
    dx, dy = direction
    p.plot_direction.direction_vector = {"x_component": dx, "y_component": dy}
    p.x_axis_data.x_axis_direction = {"x_component": dx, "y_component": dy}
    p.surfaces_list = surfaces
    return p


# --- XY plot: velocity profiles + hand calculation (slides 72-74)
vp = setup_xy("vel-profile", "velocity-magnitude", (0, 1), [n for n, _ in CUTS])
loaded = vp.free_file_data.file_data_list.allowed_values() or []
if loaded:  # drop curves loaded by earlier runs so the legend shows one hand curve
    vp.free_file_data(file_data_list=loaded)
vp.read_from_file(file_name=hand)
vp.display()
print("snapshot:", snapshot(solver, "xy_vel_profile", out))

# --- XY plot: wall shear stress (slide 67)
ws = setup_xy("wall-shear-stress", "wall-shear", (1, 0), ["wall"])
ws.display()
print("snapshot:", snapshot(solver, "xy_wall_shear_stress", out))

# --- Data for the entrance length
s.file.export.ascii(file_name=os.path.join(out, "wall.csv"), surface_name_list=["wall"],
                    delimiter="comma", quantities=["wall-shear"], location="cell-center")
s.file.export.ascii(file_name=os.path.join(out, "axis.csv"), surface_name_list=["axis"],
                    delimiter="comma", quantities=["axial-velocity"], location="node")


def load(path):
    d = np.genfromtxt(path, delimiter=",", skip_header=1)
    d = d[np.argsort(d[:, 1])]
    return d[:, 1], d[:, 3]


def first_crossing(x, y, target, decreasing):
    """First x where y crosses target, linearly interpolated."""
    ok = y <= target if decreasing else y >= target
    k = int(np.argmax(ok))
    if not ok.any():
        return float("nan")
    if k == 0:
        return float(x[0])
    return float(x[k - 1] + (target - y[k - 1]) * (x[k] - x[k - 1]) / (y[k] - y[k - 1]))


xw, tw = load(os.path.join(out, "wall.csv"))
xa, ua = load(os.path.join(out, "axis.csv"))
fd = (xw > 0.06) & (xw < 0.09)  # fully developed band, away from inlet and outlet
tau_fd = float(tw[fd].mean())
u_fd = float(ua[(xa > 0.06) & (xa < 0.09)].mean())
tau_theory = 4 * MU * V / R
Re = RHO * V * 2 * R / MU

summary = {
    "V_avg": V, "Re": Re,
    "Le_hand_mm": 0.05 * Re * 2 * R * 1e3,
    "tau_fd_fluent": tau_fd, "tau_fd_theory": tau_theory,
    "u_center_fd_fluent": u_fd, "u_max_theory": 2 * V,
    "Le_wall_shear_2pct_mm": first_crossing(xw, tw, 1.02 * tau_fd, True) * 1e3,
    "Le_centerline_99pct_mm": first_crossing(xa, ua, 0.99 * u_fd, False) * 1e3,
    "wall_shear_first_face_x_mm": float(xw[0] * 1e3),
}
json.dump(summary, open(os.path.join(out, "summary.json"), "w"), indent=2)
for k, v in summary.items():
    print(f"{k:28}: {v:.5g}")
