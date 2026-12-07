r"""Fluent check job: laminar flow in a round pipe (2D axisymmetric), compared with Hagen-Poiseuille.

Usage: python pipe_fluent.py <case_dir> <params.json>
  Reads <case_dir>\mesh.msh (pipe_mesh.py), solves with PyFluent (batch, no GUI), writes <case_dir>\result.json and
  iterations.csv. Case/data files (.cas.h5/.dat.h5) stay in <case_dir> and are not committed.

Fully developed laminar pipe flow (mean velocity U, radius R, viscosity mu):
  dp/dx = 8 mu U / R^2,  u_max = 2 U.
The pressure drop is taken between the interior lines plane_1 and plane_2 (after the entrance length).
The PyFluent calls follow CAECAE-1 scripts/F03/f03_fluent.py (ran on 2026 R1 with ansys-fluent-core 0.43.1).
"""
import json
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
RHO, MU, U = float(PR["rho"]), float(PR["mu"]), float(PR["U"])
R = float(PR["R_mm"]) / 1000.0
X1, X2 = (float(v) / 1000.0 for v in PR["planes_mm"])
NPROC = int(PR.get("processors", 2))
CHUNK, MIN_IT, MAX_IT, TOL = 50, 200, int(PR.get("max_iterations", 3000)), 1e-5
LOG = os.path.join(CASE, "fluent_log.txt")


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S  ") + msg
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


t_start = time.time()
log("pipe check start: %s, %d processes, Fluent %s" % (CASE, NPROC, PRODUCT))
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
    s.setup.boundary_conditions.velocity_inlet["inlet"].momentum.velocity_magnitude.value = U
    log("set: axisymmetric laminar, rho %g, mu %g, U %g m/s, R %g mm, Re %.1f" % (RHO, MU, U, R * 1e3, RHO * U * 2 * R / MU))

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

    surf_def("p1", "surface-areaavg", ["plane_1"], "pressure")
    surf_def("p2", "surface-areaavg", ["plane_2"], "pressure")
    surf_def("umax2", "surface-facetmax", ["plane_2"], "velocity-magnitude")
    if "m_in" not in rd.flux.keys():
        rd.flux.create("m_in")
    rd.flux["m_in"].report_type = "flux-massflow"
    rd.flux["m_in"].boundaries = ["inlet"]
    if "m_out" not in rd.flux.keys():
        rd.flux.create("m_out")
    rd.flux["m_out"].report_type = "flux-massflow"
    rd.flux["m_out"].boundaries = ["outlet"]

    def rep(name):
        out = rd.compute(report_defs=[name])
        return float(list(out[0].values())[0][0])

    ini = s.solution.initialization
    ini.defaults["x-velocity"] = U
    ini.standard_initialize()

    hist = ["iteration,dp_Pa,u_max,mass_imbalance_pct"]
    it, prev, converged, v = 0, None, False, None
    while it < MAX_IT:
        s.solution.run_calculation.iterate(iter_count=CHUNK)
        it += CHUNK
        v = {k: rep(k) for k in ("p1", "p2", "umax2", "m_in", "m_out")}
        v["dp"] = v["p1"] - v["p2"]
        v["imb"] = (v["m_in"] + v["m_out"]) / v["m_in"] * 100.0
        hist.append("%d,%.6f,%.6f,%.6f" % (it, v["dp"], v["umax2"], v["imb"]))
        log("it %d: dp %.4f Pa, u_max %.5f m/s, mass imbalance %.5f %%" % (it, v["dp"], v["umax2"], v["imb"]))
        if prev is not None and prev[0] == v["dp"] and prev[1] == v["umax2"] and it == CHUNK * 2:
            raise RuntimeError("values did not change between chunks: iterate probably failed silently")
        if it >= MIN_IT and prev is not None and abs(v["dp"] - prev[0]) <= TOL * abs(v["dp"]) \
                and abs(v["umax2"] - prev[1]) <= TOL * abs(v["umax2"]):
            converged = True
            break
        prev = (v["dp"], v["umax2"])
    with open(os.path.join(CASE, "iterations.csv"), "w") as fh:
        fh.write("\n".join(hist) + "\n")

    dp_theory = 8.0 * MU * U * (X2 - X1) / R ** 2
    res = dict(ok=True, converged=converged, iterations=it, processors=NPROC, ansys_code=CODE, pyfluent=pf.__version__,
               Re=RHO * U * 2 * R / MU, dp_Pa=v["dp"], dp_theory_Pa=dp_theory, dp_ratio=v["dp"] / dp_theory,
               u_max=v["umax2"], u_max_ratio=v["umax2"] / (2.0 * U), mass_imbalance_pct=v["imb"],
               minutes=(time.time() - t_start) / 60.0)
    with open(os.path.join(CASE, "result.json"), "w") as fh:
        json.dump(res, fh, indent=2)
    log("result: " + json.dumps(res))
    s.file.write_case_data(file_name=os.path.join(CASE, "pipe.cas.h5"))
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
log("pipe check end, %.1f min" % ((time.time() - t_start) / 60.0))
