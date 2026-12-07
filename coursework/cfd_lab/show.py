"""Display something in the running Fluent GUI and save it as snapshots/<what>.png.

Usage: python show.py mesh | residuals | <field> [<field> ...]
Fields are Fluent names, e.g. velocity-magnitude, pressure, axial-velocity.
"""
import sys

from lab import connect, snapshot

solver = connect()
s = solver.settings
g = s.results.graphics

for what in sys.argv[1:]:
    if what == "mesh":
        g.mesh["mesh"].display()
    elif what == "residuals":
        s.solution.monitor.residual.plot()
    else:
        name = f"contour-{what}"
        if name not in g.contour.keys():
            g.contour.create(name)
        c = g.contour[name]
        c.field = what
        c.filled = True
        allowed = c.surfaces_list.allowed_values()
        c.surfaces_list = ["fluid-surface"] if "fluid-surface" in allowed else allowed
        c.display()
    print("snapshot:", snapshot(solver, what))
