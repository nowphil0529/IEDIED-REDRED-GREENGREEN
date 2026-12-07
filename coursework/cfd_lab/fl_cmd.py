"""Run one PyFluent statement against the running session (for ad-hoc requests).

Usage: python fl_cmd.py "<python code using s (= solver.settings) and solver>"
Example: python fl_cmd.py "s.setup.boundary_conditions.velocity_inlet['velocity_inlet'].momentum.velocity_magnitude.value = 0.02"
An expression's value is printed.
"""
import sys

from lab import connect

solver = connect()
ns = {"solver": solver, "s": solver.settings}
code = sys.argv[1]
try:
    print(eval(code, ns))
except SyntaxError:
    exec(code, ns)
    print("done")
