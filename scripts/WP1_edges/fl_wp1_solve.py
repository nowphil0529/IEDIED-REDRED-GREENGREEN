# Fluent in-process Python journal, read in the Workbench Solution cell by wp1_wb.wbjn (after fl_wp1_setup.py).
# Iterates in chunks of 50 until the corner-tap dp changes by <= 1e-5 (relative) between chunks (min 300, max
# max_iterations), then writes in <case>: result.json, iterations.csv, residuals.csv (from the transcript),
# axis.csv / walls.csv / outlet.csv (node values), wp1.cas.h5 / wp1.dat.h5, fl_solve.log, solve_done.txt.
# Same convergence rule and result keys as wp1_fluent.py (PyFluent version).
import io
import json
import math
import os
import re
import time

CASE = open(r"C:\cfdwork\tmp\wp1_case.txt").read().strip()
P = json.load(io.open(os.path.join(CASE, "params.json"), encoding="utf-8"))
RHO, MU, Q = float(P["rho"]), float(P["mu"]), float(P["Q"])
CHUNK, MIN_IT, MAX_IT, TOL = 50, 300, int(P.get("max_iterations", 5000)), 1e-5
RC, RB, RO = 0.020, 0.002, 0.001
A_O = math.pi * RO ** 2
A_ANN = math.pi / 4 * (0.040 ** 2 - 0.0124 ** 2)
BETA = RO / RB
U_B = Q / (math.pi * RB ** 2)
s = solver                                               # noqa: F821  (given by Fluent)
NE = s.setup.named_expressions
LOGF = open(os.path.join(CASE, "fl_solve.log"), "a")
TRN = os.path.join(CASE, "fluent_transcript.trn")
t_start = time.time()
for fn in ("solve_done.txt", "result_fluent.json"):
    if os.path.exists(os.path.join(CASE, fn)):
        os.remove(os.path.join(CASE, fn))


def log(m):
    LOGF.write(time.strftime("%Y-%m-%d %H:%M:%S  ") + str(m) + "\n")
    LOGF.flush()


def val(name):
    v = NE[name].get_value()
    if isinstance(v, (list, tuple)):
        v = v[0]
    return float(v)


def export(fname, surfaces):
    p = os.path.join(CASE, fname)
    if os.path.exists(p):
        os.remove(p)
    s.execute_tui('/file/export/ascii "%s" %s () yes pressure axial-velocity radial-velocity velocity-magnitude q yes'
                  % (p.replace("\\", "/"), " ".join(surfaces)))
    return os.path.exists(p)


def column_min(fname, col):
    rows = [l.split(",") for l in open(os.path.join(CASE, fname)) if l.strip()]
    head = [h.strip() for h in rows[0]]
    k = head.index(col)
    return min(float(r[k]) for r in rows[1:])


def residuals_from_transcript():
    """Residual lines '  iter  continuity  x-velocity  y-velocity  time/iter' -> residuals.csv"""
    out, head = [], None
    for line in open(TRN, errors="replace"):
        t = line.split()
        if len(t) >= 4 and t[0] == "iter" and head is None:
            head = ["iteration"] + [x for x in t[1:] if x != "time/iter"]
            continue
        if head and len(t) >= len(head) and re.match(r"^\d+$", t[0]):
            try:
                vals = [float(x) for x in t[1:len(head)]]
            except ValueError:
                continue
            out.append("%s,%s" % (t[0], ",".join("%.6e" % v for v in vals)))
    if head and out:
        with open(os.path.join(CASE, "residuals.csv"), "w") as fh:
            fh.write(",".join(head) + "\n" + "\n".join(out) + "\n")
    return len(out)


U_MAX_PIC = 26.0     # m/s, fixed velocity colour range for every case (orifice mean 12.4 m/s, laminar peak ~2x)
VIEWS = {            # name: (x centre, r centre, field width) [m]; 2D view from +z
    "orifice": (0.004, 0.003, 0.022),       # bore end, orifice, jet start
    "edge": (0.0004, 0.0013, 0.0022),       # inlet edge zoom (separation)
    "downstream": (0.02, 0.009, 0.045),     # jet and recirculation in the downstream chamber
}


def pictures():
    """Fluent contour pictures (PNG) in <case>/img: velocity with a fixed range (same for all cases),
    pressure (auto range), stream-function lines (streamlines of the axisymmetric flow). Mirrored about the axis."""
    img = os.path.join(CASE, "img")
    if not os.path.exists(img):
        os.makedirs(img)
    tui = s.execute_tui
    for c in ("/display/set/picture/driver png", "/display/set/picture/use-window-resolution? no",
              "/display/set/picture/x-resolution 1600", "/display/set/picture/y-resolution 900",
              "/display/set/picture/color-mode color", "/display/set/lights/lights-on? no",
              "/display/set/contours/node-values? yes"):
        try:
            tui(c)
        except Exception as ex:
            log("picture option %s: %r" % (c, ex))
    try:
        tui("/display/set/mirror-zones axis ()")
    except Exception as ex:
        log("mirror about axis: %r" % ex)
    saved = []

    def view(name):
        x, r, wdt = VIEWS[name]
        tui("/display/views/camera/target %g %g 0" % (x, r))
        tui("/display/views/camera/position %g %g 1" % (x, r))
        tui("/display/views/camera/up-vector 0 1 0")
        tui("/display/views/camera/field %g %g" % (wdt, wdt * 9.0 / 16.0))

    def save(fname):
        p = os.path.join(img, fname)
        if os.path.exists(p):
            os.remove(p)
        tui('/display/save-picture "%s"' % p.replace("\\", "/"))
        if os.path.exists(p):
            saved.append(fname)
        else:
            log("picture not written: %s" % fname)

    jobs = []
    # velocity, fixed range
    jobs.append(("velocity", ["/display/set/contours/filled-contours? yes", "/display/set/contours/auto-range? no",
                              "/display/contour velocity-magnitude 0 %g" % U_MAX_PIC], ("orifice", "edge", "downstream")))
    # pressure, auto range (absolute level differs a lot between temperatures)
    jobs.append(("pressure", ["/display/set/contours/filled-contours? yes", "/display/set/contours/auto-range? yes",
                              "/display/contour pressure , ,"], ("orifice", "edge")))
    # streamlines = stream-function contour lines
    jobs.append(("streamlines", ["/display/set/contours/filled-contours? no", "/display/set/contours/auto-range? yes",
                                 "/display/set/contours/n-contour 60", "/display/contour stream-function , ,"],
                 ("edge", "downstream")))
    for name, cmds, views in jobs:
        try:
            for c in cmds:
                tui(c)
            for v in views:
                view(v)
                save("%s_%s.png" % (name, v))
        except Exception as ex:
            log("picture %s failed: %r" % (name, ex))
    log("pictures: %s" % saved)
    return saved


res = None
try:
    if not os.path.exists(os.path.join(CASE, "setup_ok.txt")):
        raise RuntimeError("setup did not finish (setup_ok.txt missing, see fl_setup.log)")
    if os.path.exists(TRN):
        os.remove(TRN)
    s.execute_tui('/file/start-transcript "%s"' % TRN.replace("\\", "/"))
    log("solve start: %s, edge %s, T %s C, rho %g, mu %g, Q %g" % (CASE, P.get("edge"), P.get("T_C"), RHO, MU, Q))
    s.solution.initialization.standard_initialize()
    hist = ["iteration,dp_tap_Pa,p_up,p_dn,p_back,p1,p2,mass_imbalance_pct"]
    rows, it, prev, converged = [], 0, None, False
    while it < MAX_IT:
        s.solution.run_calculation.iterate(iter_count=CHUNK)
        it += CHUNK
        v = {k: val(k) for k in ("p_up", "p_dn", "p_back", "p_1", "p_2", "m_in", "m_out")}
        v["dp"] = v["p_up"] - v["p_dn"]
        v["imb"] = (v["m_in"] + v["m_out"]) / v["m_in"] * 100.0
        rows.append(v)
        hist.append("%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f" % (it, v["dp"], v["p_up"], v["p_dn"], v["p_back"], v["p_1"],
                                                            v["p_2"], v["imb"]))
        log("it %d: dp_tap %.3f Pa, p_back %.3f, mass imbalance %.5f %%" % (it, v["dp"], v["p_back"], v["imb"]))
        if prev is not None and prev == v["dp"] and it == CHUNK * 2:
            raise RuntimeError("values did not change between chunks: iterate probably failed silently")
        if it >= MIN_IT and prev is not None and abs(v["dp"] - prev) <= TOL * abs(v["dp"]):
            converged = True
            break
        prev = v["dp"]
    with open(os.path.join(CASE, "iterations.csv"), "w") as fh:
        fh.write("\n".join(hist) + "\n")

    tail = rows[-10:]
    dps = [r["dp"] for r in tail]
    dp_mean = sum(dps) / len(dps)
    spread = (max(dps) - min(dps)) / abs(dp_mean) * 100.0
    if converged:
        state, pick = "converged", rows[-1]
    else:
        state = "oscillating" if spread > 0.05 else "slow"
        pick = {k: sum(r[k] for r in tail) / len(tail) for k in tail[0]}
    dp = pick["dp"]
    cd = Q / (A_O * math.sqrt(2.0 * dp / RHO))
    re_d = RHO * U_B * 2 * RB / MU
    res = dict(ok=True, converged=converged, state=state, iterations=it, solver="workbench-fluent",
               edge=P.get("edge"), T_C=P.get("T_C"), rho=RHO, mu=MU, Q=Q,
               Re_D=re_d, Re_d=2 * re_d, dp_tap_Pa=dp, dp_spread_last500_pct=spread,
               Cd=cd, C=cd * math.sqrt(1 - BETA ** 4), F_N=dp * A_ANN,
               p_up_Pa=pick["p_up"], p_dn_Pa=pick["p_dn"], p_back_Pa=pick["p_back"], dp_back_Pa=pick["p_up"] - pick["p_back"],
               dp_ch_Pa=pick["p_1"] - pick["p_2"], F_ch_N=(pick["p_1"] - pick["p_2"]) * A_ANN,
               mass_imbalance_pct=pick["imb"])
    try:                                                 # Fluent's own value of the expressions (same definition)
        res["fluent_Cd"], res["fluent_F_N"] = val("Cd"), val("F_damp")
    except Exception as ex:
        log("expression Cd / F_damp not read: %r" % ex)

    exported = {}
    for fname, surf in (("axis.csv", ["axis"]), ("walls.csv", ["wall-orifice", "face-back", "tap-up", "tap-dn", "wall"]),
                        ("outlet.csv", ["outlet"])):
        try:
            exported[fname] = export(fname, surf)
        except Exception as ex:
            exported[fname] = False
            log("%s export failed: %r" % (fname, ex))
    res["exports"] = exported
    try:
        res["u_out_min"] = column_min("outlet.csv", "axial-velocity")
        res["outlet_reverse_flow"] = res["u_out_min"] < 0
    except Exception as ex:
        res["u_out_min"], res["outlet_reverse_flow"] = None, None
        log("u_out_min from outlet.csv failed: %r" % ex)
    s.file.write_case_data(file_name=os.path.join(CASE, "wp1.cas.h5").replace("\\", "/"))
    try:
        res["pictures"] = pictures()
    except Exception as ex:
        res["pictures"] = []
        log("pictures failed: %r" % ex)
    res["minutes_fluent"] = (time.time() - t_start) / 60.0
    log("result: " + json.dumps(res))
except Exception as e:
    log("FAILED: %r" % e)
    res = dict(ok=False, error=repr(e), minutes_fluent=(time.time() - t_start) / 60.0)
finally:
    try:
        s.execute_tui("/file/stop-transcript")
        n = residuals_from_transcript()
        log("residuals.csv: %d rows" % n)
    except Exception as ex:
        log("residual history failed: %r" % ex)
    with open(os.path.join(CASE, "result_fluent.json"), "w") as fh:
        json.dump(res, fh, indent=2)
    open(os.path.join(CASE, "solve_done.txt"), "w").write("done\n")
    LOGF.close()
