"""Entrance length vs. mesh for Assignment 1 Q3 (reads mesh_*/summary.json).

Units: mm. Usage: python plot_mesh_study.py
"""
import json
import os

import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
MESHES = [(10, 5), (20, 10), (40, 20), (80, 40), (160, 80)]

rows = []
for nx, ny in MESHES:
    j = json.load(open(os.path.join(HERE, f"mesh_{nx}x{ny}", "summary.json")))
    rows.append((nx * ny, j["Le_wall_shear_2pct_mm"], j["Le_centerline_99pct_mm"], j["Le_hand_mm"]))

cells = [r[0] for r in rows]
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(cells, [r[1] for r in rows], color="#2a78d6", lw=2, marker="o", ms=6,
        label="Fluent: wall shear within 2 %")
ax.plot(cells, [r[2] for r in rows], color="#eb6834", lw=2, marker="s", ms=6,
        label="Fluent: centerline 99 %")
ax.axhline(rows[0][3], color="#52514e", lw=2, ls="--", label="Hand calc. 0.05 Re D = 13.7 mm")
for c, (nx, ny) in zip(cells, MESHES):
    ax.annotate(f"{nx}x{ny}", (c, 0), xytext=(0, 4), textcoords="offset points",
                ha="center", fontsize=8, color="#52514e")
ax.set_xscale("log")
ax.set_xlabel("Number of cells")
ax.set_ylabel("Entrance length [mm]")
ax.set_ylim(0, 40)
ax.grid(color="#e5e4e0", lw=0.8)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "entrance_length_vs_mesh.png"), dpi=150)
for r in rows:
    print(f"{r[0]:6d} cells: wall {r[1]:6.2f} mm, centerline {r[2]:6.2f} mm")
