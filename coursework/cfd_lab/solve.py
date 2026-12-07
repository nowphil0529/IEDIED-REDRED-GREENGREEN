"""Run iterations in the running Fluent GUI (residuals plot live in the window).

Usage: python solve.py [iterations=350] [--continue]
Without --continue the flow field is re-initialized (hybrid) first.
Saves snapshots/residuals.png.
"""
import sys

from lab import connect, snapshot

args = [a for a in sys.argv[1:] if not a.startswith("--")]
n_iter = int(args[0]) if args else 350

solver = connect()
s = solver.settings
if "--continue" not in sys.argv:
    s.solution.initialization.hybrid_initialize()
s.solution.run_calculation.iterate(iter_count=n_iter)
s.solution.monitor.residual.plot()
print("snapshot:", snapshot(solver, "residuals"))
