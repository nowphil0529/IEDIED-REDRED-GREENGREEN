# Fluent in-process Python: transient (time-dependent) laminar check for one case, started from its
# steady result. Records corner-tap pressures every time step -> 05_solve/trans_<id>.out
import json
import os
import time
W = r"C:\cfdwork\ied_v2"
OUT = W + r"\05_solve"
cfg = json.load(open(OUT + r"\transient.json"))     # {id, dt, steps, iters_per_step}
LOG = open(W + r"\logs\fl_transient.log", "a")
s = solver


def w(m):
    LOG.write(time.strftime("%H:%M:%S ") + str(m) + "\n")
    LOG.flush()


try:
    jid = cfg["id"]
    s.file.read_case_data(file_name=(OUT + "\\%s.cas.h5" % jid).replace("\\", "/"))
    w("time allowed %s" % s.setup.general.solver.time.allowed_values())
    s.setup.general.solver.time = "unsteady-2nd-order"
    rf = s.solution.monitor.report_files["tapfile"]
    rf.file_name = (OUT + "\\trans_%s.out" % jid).replace("\\", "/")
    w("report file state %s" % rf.get_state())
    try:
        rf.frequency_of = "time-step"
    except Exception as ex:
        w("frequency_of: %s" % ex)
    tc = s.solution.run_calculation.transient_controls
    w("transient controls children %s" % tc.child_names)
    tc.time_step_size = cfg["dt"]
    try:
        tc.max_iter_per_time_step = cfg["iters_per_step"]
    except Exception as ex:
        w("max_iter_per_time_step: %s" % ex)
    for e in s.solution.monitor.residual.equations.keys():
        s.solution.monitor.residual.equations[e].absolute_criteria = 1e-6
    t0 = time.time()
    s.solution.run_calculation.dual_time_iterate(time_step_count=cfg["steps"], max_iter_per_step=cfg["iters_per_step"])
    w("transient done %s in %.1f min" % (jid, (time.time() - t0) / 60))
    s.file.write_case_data(file_name=(OUT + "\\%s_transient.cas.h5" % jid).replace("\\", "/"))
except Exception as ex:
    w("FAILED %s: %s" % (type(ex).__name__, ex))
LOG.close()
open(W + r"\logs\fl_transient.done", "w").write("done\n")
