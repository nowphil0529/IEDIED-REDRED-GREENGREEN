"""Couette flow post-processing (Lecture 6, slides 81-88): profiles, wall forces, hand-calc check.

Units: SI (m, kg, s, Pa, N). Usage: python couette_post.py <case.json> <x_mm> [<x_mm> ...]
Needs the solved case open in the running session.
Hand calc (pure Couette, dp/dx = 0): u = U y/a, tau = mu U/a, F = tau L b.
b (span normal to the 2D plane) is case["post"]["span_b"]; Fluent's reference depth is set to it,
then the force is also reported per 1 m depth to check how Fluent scales 2D forces.
Saves to the case folder: xy_vel_profile_fluent.png (Fluent window), xy_vel_profile.png
(CFD vs analytical, slide 88), velocity contour, summary.json.
"""
import json
import os
import shutil
import sys

import matplotlib.pyplot as plt
import numpy as np

from lab import connect, snapshot

case_file = os.path.abspath(sys.argv[1])
case_dir = os.path.dirname(case_file)
x_cuts = [float(v) * 1e-3 for v in sys.argv[2:]]
case = json.load(open(case_file))
L, a = case["geometry"]["L"], case["geometry"]["R"]
mu = case["physics"]["material"]["viscosity"]
U = next(iter(case["bc"]["moving_wall"].values()))
b = case.get("post", {}).get("span_b", 1.0)

solver = connect()
s = solver.settings

# --- sampling lines across the full gap (slide 81)
ls = s.results.surfaces.line_surface
names = []
for xc in x_cuts:
    name = f"x{xc * 1e3:g}mm"
    if name not in ls.keys():
        ls.create(name)
    ls[name].p0 = [xc, 0.0, 0.0]  # Fluent wants 3 components even in 2D
    ls[name].p1 = [xc, a, 0.0]
    names.append(name)

# --- Fluent XY plot: x-velocity on the x axis, y coordinate as position (slide 82)
xy = s.results.plot.xy_plot
if "velocity-profiles" in xy.keys():
    del xy["velocity-profiles"]  # start fresh: the axis toggles below only work one way
xy.create("velocity-profiles")
p = xy["velocity-profiles"]
# Order matters: x-position off, then y-position on (only editable after that), then the field.
p.options.position_on_x_axis = False
p.options.position_on_y_axis = True
p.plot_direction.direction_vector = {"x_component": 0, "y_component": 1}
p.x_axis_function = "x-velocity"
p.surfaces_list = names
p.display()
shutil.copy(snapshot(solver, "couette_profiles"), os.path.join(case_dir, "xy_vel_profile_fluent.png"))

# --- velocity contour (slide 80)
g = s.results.graphics
if "contour-x-velocity" not in g.contour.keys():
    g.contour.create("contour-x-velocity")
c = g.contour["contour-x-velocity"]
c.field = "x-velocity"
c.filled = True
c.surfaces_list = ["fluid-surface"]
c.display()
shutil.copy(snapshot(solver, "couette_contour"), os.path.join(case_dir, "contour_x_velocity.png"))

# --- profile data for the analytical comparison (slide 88)
csv = os.path.join(case_dir, "work", "lines.csv")
s.file.export.ascii(file_name=csv, surface_name_list=names, delimiter="comma",
                    quantities=["x-velocity"], location="node")
d = np.genfromtxt(csv, delimiter=",", skip_header=1)
colors = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#6250d6"]
fig, ax = plt.subplots(figsize=(6, 4.5))
yy = np.linspace(0, a, 50)
ax.plot(U * yy / a, yy * 1e3, color="#52514e", lw=2, label="Analytical u = Uy/a")
max_err = 0.0
for k, xc in enumerate(x_cuts):
    sel = np.isclose(d[:, 1], xc, atol=1e-9)
    y, idx = np.unique(d[sel, 2], return_index=True)
    u = d[sel, 3][idx]
    max_err = max(max_err, float(np.max(np.abs(u - U * y / a))))
    ax.plot(u, y * 1e3, ls="none", marker="o", ms=5 - k, color=colors[k], label=f"Fluent, x = {xc * 1e3:g} mm")
ax.set_xlabel("u [m/s]")
ax.set_ylabel("y [mm]")
ax.set_xlim(0, U * 1.05)
ax.set_ylim(0, a * 1e3)
ax.grid(color="#e5e4e0", lw=0.8)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.legend(frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig(os.path.join(case_dir, "xy_vel_profile.png"), dpi=150)

# --- wall forces in x (slides 84-85), via report definitions so the numbers come back to Python
walls = list(s.setup.boundary_conditions.wall.keys())
rd = s.solution.report_definitions
forces = {}
for depth in (1.0, b):
    s.setup.reference_values.depth = depth
    for w in walls:
        name = f"fx-{w}"
        if name not in rd.force.keys():
            rd.force.create(name)
        rd.force[name].zones = [w]
        rd.force[name].force_vector = [1, 0]
    res = rd.compute(report_defs=[f"fx-{w}" for w in walls])
    forces[depth] = {w: float(list(r.values())[0][0]) for w, r in zip(walls, res)}
# Console force report like the lecture's screenshot (reference depth = b now)
s.results.report.forces(option="forces", wall_zones=walls, direction_vector=[1, 0])

tau = mu * U / a
F_hand = tau * L * b
F_fluent = forces[b]["wall_moving"]
summary = {
    "L_m": L, "a_m": a, "U_m_s": U, "span_b_m": b,
    "tau_hand_Pa": tau,
    "F_hand_N": F_hand,
    "F_hand_per_1m_N": tau * L,
    "fluent_fx_depth_1m_N": forces[1.0],
    "fluent_fx_depth_b_N": forces[b],
    "F_fluent_moving_wall_N": F_fluent,
    "err_F_pct": (abs(F_fluent) - F_hand) / F_hand * 100,
    "net_fx_N": sum(forces[b].values()),
    "profile_max_abs_err_m_s": max_err,
}
json.dump(summary, open(os.path.join(case_dir, "summary.json"), "w"), indent=2)
print(json.dumps(summary, indent=2))
