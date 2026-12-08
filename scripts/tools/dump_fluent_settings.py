# Fluent in-process Python journal: print the solver settings that fl_wp1_setup.py leaves at Fluent defaults
# (pseudo-time method and step, explicit relaxation, discretization). Read-only: the case is read, nothing is saved.
# Started by dump_fluent_settings.ps1, which passes the paths in environment variables:
#   FLQ_CASE  case file to read (.cas.h5)
#   FLQ_OUT   text file to write
import json
import os

out = open(os.environ["FLQ_OUT"], "w")
out.write("case %s\n" % os.environ["FLQ_CASE"])
solver.file.read_case(file_name=os.environ["FLQ_CASE"])  # noqa: F821  (given by Fluent)
sol = solver.solution  # noqa: F821
items = (
    ("methods.p_v_coupling", lambda: sol.methods.p_v_coupling()),
    ("methods.pseudo_time_method", lambda: sol.methods.pseudo_time_method()),
    ("methods.spatial_discretization", lambda: sol.methods.spatial_discretization()),
    ("methods.high_order_term_relaxation", lambda: sol.methods.high_order_term_relaxation()),
    ("controls.p_v_controls", lambda: sol.controls.p_v_controls()),
    ("controls.pseudo_time_explicit_relaxation_factor", lambda: sol.controls.pseudo_time_explicit_relaxation_factor()),
    ("run_calculation.pseudo_time_settings", lambda: sol.run_calculation.pseudo_time_settings()),
)
for name, get in items:
    try:
        out.write("== %s\n%s\n" % (name, json.dumps(get(), indent=1, default=str)))
    except Exception as ex:
        out.write("== %s NOT READ: %s: %s\n" % (name, type(ex).__name__, ex))
out.close()
