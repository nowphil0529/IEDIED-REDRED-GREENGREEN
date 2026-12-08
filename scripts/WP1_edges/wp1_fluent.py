r"""WP1 Fluent run: chamber - bore - orifice - chamber, one edge shape at one oil temperature (fixed flow rate).

Usage: python wp1_fluent.py <case_dir> <params.json>
  Reads <case_dir>\mesh.msh (wp1_mesh.py), solves with PyFluent (batch, no GUI), writes <case_dir>\result.json,
  iterations.csv and fluent_log.txt. Case/data (.cas.h5/.dat.h5) stay in <case_dir> and are not committed.
  params: edge, T_C, rho [kg/m3], mu [Pa s], Q [m3/s], processors, max_iterations
  Also writes residuals.csv (residual history), axis.csv and walls.csv (node x, r, pressure, velocities) for the report.

Outputs (definitions: docs/WP1_형상/README.md 5절):
  dp_tap = AreaAve(p, tap-up) - AreaAve(p, tap-dn)          -> Cd, C, damping force F = dp_tap * A_ann (main result)
  p_back = AreaAve(p, face-back)                             -> check of the tap-dn position
  dp_ch  = AreaAve(p, plane_p1) - AreaAve(p, plane_p2)       -> reference only (includes assumed bore friction)
  u_out_min = min axial velocity on the outlet (< 0 means reverse flow at the outlet)
PyFluent calls follow templates/fluent_pipe/pipe_fluent.py (ran on 2026 R1 with ansys-fluent-core 0.43.1).
"""
import json
import math
import os
import sys
import time

os.environ["TEMP"] = os.environ["TMP"] = r"C:\cfdwork\tmp"
os.makedirs(r"C:\cfdwork\tmp", exist_ok=True)
CODE = os.environ.get("CAE_ANSYS_CODE") or "261"                 # worker sets it (261 = 2026 R1, 252 = 2025 R2)
ROOT = os.environ.get("CAE_ANSYS_ROOT") or r"C:\Program Files\ANSYS Inc\ANSYS Student\v%s" % CODE
os.environ["AWP_ROOT" + CODE] = ROOT
PRODUCT = "%s.%s.0" % (CODE[:2], CODE[2])
import ansys.fluent.core as pf  # noqa: E402

CASE = os.path.abspath(sys.argv[1])
with open(sys.argv[2], encoding="utf-8") as fh:
    PR = json.load(fh)
RHO, MU, Q = float(PR["rho"]), float(PR["mu"]), float(PR["Q"])
NPROC = int(PR.get("processors", 2))
CHUNK, MIN_IT, MAX_IT, TOL = 50, 300, int(PR.get("max_iterations", 5000)), 1e-5

# geometry (m), must match wp1_mesh.py
RC, RB, RO = 0.020, 0.002, 0.001
D_PISTON, D_ROD = 0.040, 0.0124
A_O = math.pi * RO ** 2                                   # orifice area
A_ANN = math.pi / 4 * (D_PISTON ** 2 - D_ROD ** 2)        # piston annulus (rebound)
BETA = RO / RB
U_IN = Q / (math.pi * RC ** 2)                            # uniform inlet velocity on the chamber face
U_B = Q / (math.pi * RB ** 2)                             # bore mean velocity
LOG = os.path.join(CASE, "fluent_log.txt")


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S  ") + msg
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


t_start = time.time()
log("WP1 start: %s, edge %s, T %s C, %d processes, Fluent %s" % (CASE, PR.get("edge"), PR.get("T_C"), NPROC, PRODUCT))
session = pf.launch_fluent(product_version=PRODUCT, dimension=2, precision="double", processor_count=NPROC,
                           mode="solver", ui_mode="hidden_gui", cwd=CASE, cleanup_on_exit=True, start_timeout=300)
s = session.settings
try:
    s.file.read_case(file_name=os.path.join(CASE, "mesh.msh"))
    s.mesh.check()
    s.setup.general.solver.two_dim_space = "axisymmetric"
    s.setup.models.energy.enabled = False
    s.setup.models.viscous.model = "laminar"
    fl = s.setup.materials.fluid["air"]          # the default fluid, given the oil's constant properties
    fl.density.option = "constant"
    fl.density.value = RHO
    fl.viscosity.option = "constant"
    fl.viscosity.value = MU
    s.setup.boundary_conditions.velocity_inlet["inlet"].momentum.velocity_magnitude.value = U_IN
    re_d = RHO * U_B * 2 * RB / MU
    log("set: axisymmetric laminar, rho %g, mu %g, Q %g m3/s, U_in %.6g, U_bore %.5g m/s, Re_D %.1f" % (RHO, MU, Q, U_IN, U_B, re_d))

    m = s.solution.methods
    m.p_v_coupling.flow_scheme = "Coupled"
    m.spatial_discretization.discretization_scheme = {"pressure": "second-order", "mom": "second-order-upwind"}
    s.solution.monitor.residual.options.criterion_type = "none"

    rd = s.solution.report_definitions

    def surf_def(name, rtype, zones, field=None):
        if name not in rd.surface.keys():
            rd.surface.create(name)
        rd.surface[name].report_type = rtype
        if field:
            rd.surface[name].field = field
        rd.surface[name].surface_names = zones

    for nm, z in (("pup", "tap-up"), ("pdn", "tap-dn"), ("pback", "face-back"), ("pp1", "plane_p1"), ("pp2", "plane_p2")):
        surf_def(nm, "surface-areaavg", [z], "pressure")
    try:
        surf_def("uoutmin", "surface-facetmin", ["outlet"], "axial-velocity")   # axisymmetric field name
    except Exception as ex:                       # only a check value: do not lose the run over a field name
        log("u_out_min report not available: %r" % ex)
        if "uoutmin" in rd.surface.keys():        # a half-made definition makes every compute fail (2025 R2 run)
            del rd.surface["uoutmin"]
    for nm, z in (("m_in", "inlet"), ("m_out", "outlet")):
        if nm not in rd.flux.keys():
            rd.flux.create(nm)
        rd.flux[nm].report_type = "flux-massflow"
        rd.flux[nm].boundaries = [z]

    def rep(name):
        out = rd.compute(report_defs=[name])
        return float(list(out[0].values())[0][0])

    ini = s.solution.initialization
    try:
        ini.defaults["axial-velocity"] = U_IN
    except Exception as ex:
        log("default axial velocity not set: %r" % ex)
    ini.standard_initialize()

    keys = tuple(k for k in ("pup", "pdn", "pback", "pp1", "pp2", "uoutmin", "m_in", "m_out")
                 if k in rd.surface.keys() or k in rd.flux.keys())
    hist = ["iteration,dp_tap_Pa,p_up,p_dn,p_back,p1,p2,u_out_min,mass_imbalance_pct"]
    rows, it, prev, converged = [], 0, None, False
    while it < MAX_IT:
        s.solution.run_calculation.iterate(iter_count=CHUNK)
        it += CHUNK
        v = {k: rep(k) for k in keys}
        v["dp"] = v["pup"] - v["pdn"]
        v["imb"] = (v["m_in"] + v["m_out"]) / v["m_in"] * 100.0
        rows.append(v)
        hist.append("%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6g,%.6f" % (it, v["dp"], v["pup"], v["pdn"], v["pback"], v["pp1"],
                                                                  v["pp2"], v.get("uoutmin", float("nan")), v["imb"]))
        log("it %d: dp_tap %.3f Pa, p_back %.3f, mass imbalance %.5f %%, u_out_min %.4g" % (it, v["dp"], v["pback"], v["imb"], v.get("uoutmin", float("nan"))))
        if prev is not None and prev == v["dp"] and it == CHUNK * 2:
            raise RuntimeError("values did not change between chunks: iterate probably failed silently")
        if it >= MIN_IT and prev is not None and abs(v["dp"] - prev) <= TOL * abs(v["dp"]):
            converged = True
            break
        prev = v["dp"]
    with open(os.path.join(CASE, "iterations.csv"), "w") as fh:
        fh.write("\n".join(hist) + "\n")

    # extra outputs for the report; a failure here is logged and does not fail the run
    exported = {}
    try:                                           # residual history -> residuals.csv
        idx, data = session.monitors.get_monitor_set_data(monitor_set_name="residual")
        names = list(data.keys())
        with open(os.path.join(CASE, "residuals.csv"), "w") as fh:
            fh.write("iteration," + ",".join(names) + "\n")
            for i, n in enumerate(idx):
                fh.write("%d,%s\n" % (int(n), ",".join("%.6e" % data[k][i] for k in names)))
        exported["residuals.csv"] = True
    except Exception as ex:
        exported["residuals.csv"] = False
        log("residual export failed: %r" % ex)
    for fname, zones in (("axis.csv", ["axis"]), ("walls.csv", ["wall-orifice", "face-back", "tap-up", "tap-dn", "wall"])):
        try:                                       # node values: x, r, p, u, v (recirculation length, wall pressure)
            s.file.export.ascii(file_name=os.path.join(CASE, fname), surface_name_list=zones, delimiter="comma",
                                cell_func_domain=["pressure", "x-velocity", "y-velocity"], location="node")
            exported[fname] = os.path.exists(os.path.join(CASE, fname))
        except Exception as ex:
            exported[fname] = False
            log("%s export failed: %r" % (fname, ex))
    log("exports: %s" % exported)

    # reported value: last value if converged, otherwise the mean of the last 10 chunks (500 iterations)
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
    res = dict(ok=True, converged=converged, state=state, iterations=it, processors=NPROC, ansys_code=CODE,
               pyfluent=pf.__version__, edge=PR.get("edge"), T_C=PR.get("T_C"), rho=RHO, mu=MU, Q=Q,
               Re_D=re_d, Re_ori=2 * re_d, dp_tap_Pa=dp, dp_spread_last500_pct=spread,
               Cd=cd, C=cd * math.sqrt(1 - BETA ** 4), F_N=dp * A_ANN,
               p_up_Pa=pick["pup"], p_dn_Pa=pick["pdn"], p_back_Pa=pick["pback"], dp_back_Pa=pick["pup"] - pick["pback"],
               dp_ch_Pa=pick["pp1"] - pick["pp2"], F_ch_N=(pick["pp1"] - pick["pp2"]) * A_ANN,
               u_out_min=pick.get("uoutmin"), outlet_reverse_flow=(pick["uoutmin"] < 0) if "uoutmin" in pick else None,
               mass_imbalance_pct=pick["imb"], exports=exported, minutes=(time.time() - t_start) / 60.0)
    with open(os.path.join(CASE, "result.json"), "w") as fh:
        json.dump(res, fh, indent=2)
    log("result: " + json.dumps(res))
    s.file.write_case_data(file_name=os.path.join(CASE, "wp1.cas.h5"))
except Exception as e:
    log("FAILED: %r" % e)
    with open(os.path.join(CASE, "result.json"), "w") as fh:
        json.dump(dict(ok=False, error=repr(e), minutes=(time.time() - t_start) / 60.0), fh, indent=2)
    raise
finally:
    try:
        session.exit()
    except Exception:
        pass
log("WP1 end, %.1f min" % ((time.time() - t_start) / 60.0))
