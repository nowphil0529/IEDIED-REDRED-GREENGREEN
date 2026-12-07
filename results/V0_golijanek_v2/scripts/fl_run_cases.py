# Fluent 2026 R1 in-process Python journal: run many cases in one Fluent session.
# Job list: C:\cfdwork\ied_v2\05_solve\jobs.json  -> [{id, rho, mu, U, profile, base}]
#   base = case file to start from (the Workbench Setup output, or a mesh + fl_setup.py run)
# For each job: read base case, set the input expressions, initialize, iterate to 1e-9, write case/data,
# export wall / axis / field CSV, mass balance, and append a summary line to 05_solve/summary.jsonl.
import json
import os
import time

W = r"C:\cfdwork\ied_v2"
OUT = W + r"\05_solve"
RES = W + r"\06_results\csv"
if not os.path.exists(RES):
    os.makedirs(RES)
LOG = open(W + r"\logs\fl_run_cases.log", "a")
s = solver
jobs = json.load(open(OUT + r"\jobs.json"))
done = set()
if os.path.exists(OUT + r"\summary.jsonl"):
    done = set(json.loads(l)["id"] for l in open(OUT + r"\summary.jsonl") if l.strip())


def w(m):
    LOG.write(time.strftime("%H:%M:%S ") + str(m) + "\n")
    LOG.flush()


def export(fname, surfaces):
    s.execute_tui('/file/export/ascii "%s" %s () yes pressure axial-velocity radial-velocity velocity-magnitude q yes'
                  % (fname.replace("\\", "/"), " ".join(surfaces)))


for job in jobs:
    jid = job["id"]
    if jid in done:
        w("skip %s (already done)" % jid)
        continue
    t0 = time.time()
    try:
        s.file.read_case(file_name=job["base"])
        NE = s.setup.named_expressions
        NE["rho_in"].definition = "%r [kg/m^3]" % job["rho"]
        NE["mu_in"].definition = "%r [Pa*s]" % job["mu"]
        NE["U_in"].definition = "%r [m/s]" % job["U"]
        NE["profile"].definition = "%d" % job["profile"]
        hist = OUT + "\\hist_%s.out" % jid
        if os.path.exists(hist):
            os.remove(hist)            # a leftover history would be appended to
        rf = s.solution.monitor.report_files["tapfile"]
        rf.file_name = hist.replace("\\", "/")
        s.solution.run_calculation.iter_count = int(job.get("iters", 12000))
        s.solution.initialization.initialize()
        s.solution.run_calculation.iterate(iter_count=int(job.get("iters", 12000)))
        dp = NE["dp_tap"].get_value()
        C = NE["C_cfd"].get_value()
        Re = NE["Re_D"].get_value()
        pup, pdn = NE["p_up"].get_value(), NE["p_dn"].get_value()
        s.file.write_case_data(file_name=(OUT + "\\%s.cas.h5" % jid).replace("\\", "/"))
        mf = OUT + "\\%s_massflow.txt" % jid
        if os.path.exists(mf):
            os.remove(mf)
        s.execute_tui('/report/fluxes/mass-flow no inlet outlet () yes "%s"' % mf.replace("\\", "/"))
        for f_ in ("wall", "axis", "field"):
            p_ = RES + "\\%s_%s.csv" % (jid, f_)
            if os.path.exists(p_):
                os.remove(p_)
        export(RES + "\\%s_wall.csv" % jid, ["wall", "tap-up", "tap-dn", "wall-orifice"])
        export(RES + "\\%s_axis.csv" % jid, ["axis"])
        interiors = [k for k in s.setup.boundary_conditions.interior.keys()]
        export(RES + "\\%s_field.csv" % jid, interiors)
        n_it = sum(1 for l in open(OUT + "\\hist_%s.out" % jid) if l[:1].isdigit())
        rec = dict(job, dp=dp, C=C, Re=Re, p_up=pup, p_dn=pdn, iterations=n_it, minutes=round((time.time() - t0) / 60, 2))
        open(OUT + r"\summary.jsonl", "a").write(json.dumps(rec) + "\n")
        w("done %s dp=%.3f C=%.5f Re=%.1f it=%d (%.1f min)" % (jid, dp, C, Re, n_it, rec["minutes"]))
    except Exception as ex:
        w("FAILED %s: %s: %s" % (jid, type(ex).__name__, ex))
w("all jobs finished")
open(W + r"\logs\fl_run_cases.done", "w").write("done\n")
LOG.close()
