# Fluent in-process Python journal (settings API), read in the Workbench Setup cell by wp1_wb.wbjn.
# WP1 case setup: 2D axisymmetric, steady, laminar, oil with constant properties at one temperature, fixed Q.
# Case folder from C:\cfdwork\tmp\wp1_case.txt, parameters from <case>\params.json (rho, mu, Q, processors, ...).
# Writes <case>\fl_setup.log. Any failed step is logged with "ERR" and makes the setup fail (setup_ok.txt missing).
# Lessons from the first PyFluent run (2025 R2): in an axisymmetric case the velocity fields are axial-velocity /
# radial-velocity (x-velocity does not exist).
import io
import json
import math
import os

CASE = open(r"C:\cfdwork\tmp\wp1_case.txt").read().strip()
LOG = open(os.path.join(CASE, "fl_setup.log"), "w")
P = json.load(io.open(os.path.join(CASE, "params.json"), encoding="utf-8"))
RHO, MU, Q = float(P["rho"]), float(P["mu"]), float(P["Q"])
RC, RB, RO = 0.020, 0.002, 0.001
U_IN = Q / (math.pi * RC ** 2)
s = solver                                               # noqa: F821  (given by Fluent)
S = s.setup
errors = []
if os.path.exists(os.path.join(CASE, "setup_ok.txt")):
    os.remove(os.path.join(CASE, "setup_ok.txt"))


def step(label, fn, required=True):
    try:
        r = fn()
        LOG.write("OK  %s%s\n" % (label, "" if r is None else ": %s" % (r,)))
    except Exception as ex:
        if required:
            errors.append(label)
        LOG.write("%s %s: %s: %s\n" % ("ERR" if required else "WARN", label, type(ex).__name__, ex))
    LOG.flush()


LOG.write("case %s\nparams %s\n" % (CASE, P))

# ---- zones: Workbench names the cell zone after the body; check the boundary names and types
def zones():
    for old in list(S.cell_zone_conditions.fluid.keys()):
        if old != "fluid":
            s.execute_tui('/define/boundary-conditions/zone-name "%s" fluid' % old)
    bc = S.boundary_conditions
    found = {}
    for typ in ("velocity_inlet", "pressure_outlet", "axis", "wall", "interior"):
        try:
            found[typ] = list(getattr(bc, typ).keys())
        except Exception:
            found[typ] = []
    return found


step("zones (before type change)", zones)
for z, typ, attr in (("inlet", "velocity-inlet", "velocity_inlet"), ("outlet", "pressure-outlet", "pressure_outlet"),
                     ("axis", "axis", "axis")):
    def set_type(z=z, typ=typ, attr=attr):
        if z not in getattr(S.boundary_conditions, attr).keys():
            s.execute_tui("/define/boundary-conditions/zone-type %s %s" % (z, typ))
        if z not in getattr(S.boundary_conditions, attr).keys():
            raise RuntimeError("%s is not a %s zone" % (z, typ))
    step("zone type %s -> %s" % (z, typ), set_type)
step("zones (after)", zones)


def planes():
    keys = list(S.boundary_conditions.interior.keys())
    for nm in ("plane_p1", "plane_p2"):
        if nm not in keys:
            raise RuntimeError("interior zone %s not found in %s" % (nm, keys))
    return keys


step("interior planes", planes)

# ---- general / models
step("axisymmetric steady pressure-based", lambda: S.general.solver.set_state(
    {"type": "pressure-based", "two_dim_space": "axisymmetric", "time": "steady"}))
step("gravity off", lambda: S.general.operating_conditions.gravity.set_state({"enable": False}), required=False)
step("laminar", lambda: setattr(S.models.viscous, "model", "laminar"))
step("energy off", lambda: setattr(S.models.energy, "enabled", False))


# ---- material: "oil" (copy of air with the oil's constant density and viscosity at this temperature)
def material():
    F = S.materials.fluid
    if "oil" not in F.keys():
        s.execute_tui("/define/materials/change-create air oil yes constant %r no no yes constant %r no no no no"
                      % (RHO, MU))
    if "oil" not in F.keys():
        raise RuntimeError("material oil not created: %s" % list(F.keys()))
    F["oil"].density.option = "constant"
    F["oil"].density.value = RHO
    F["oil"].viscosity.option = "constant"
    F["oil"].viscosity.value = MU
    rho, mu = F["oil"].density.value(), F["oil"].viscosity.value()
    if abs(rho / RHO - 1) > 1e-6 or abs(mu / MU - 1) > 1e-6:
        raise RuntimeError("oil properties not set: rho %s mu %s" % (rho, mu))
    return "rho %s mu %s" % (rho, mu)


step("material oil", material)


def zone_material():
    z = S.cell_zone_conditions.fluid["fluid"]
    try:
        z.general.material = "oil"
    except Exception:
        s.execute_tui("/define/boundary-conditions/set/fluid fluid () material yes oil quit")
    try:
        return z.general.material()
    except Exception:
        return z.material()


step("cell zone material", zone_material)

# ---- named expressions (Workbench output parameters: dp_tap, Cd, F_damp, Re_D)
NE = S.named_expressions


def expr(name, definition, out=False, desc=""):
    if name not in NE.keys():
        NE.create(name)
    NE[name].set_state({"definition": definition, "output_parameter": out, "description": desc})


def expressions():
    expr("rho_oil", "%r [kg/m^3]" % RHO, desc="oil density at this temperature")
    expr("mu_oil", "%r [Pa*s]" % MU, desc="oil viscosity at this temperature")
    expr("Q_oil", "%r [m^3/s]" % Q, desc="flow rate (fixed, piston 0.0344 m/s x annulus)")
    expr("A_ori", "PI*(0.001 [m])^2", desc="orifice area, d = 2 mm")
    expr("A_ann", "PI/4*((0.040 [m])^2-(0.0124 [m])^2)", desc="piston annulus (rebound)")
    expr("p_up", "AreaAve(StaticPressure,['tap-up'])", desc="corner tap upstream (bore wall, last 0.04 mm)")
    expr("p_dn", "AreaAve(StaticPressure,['tap-dn'])", desc="corner tap downstream (back face, r 2.00-2.04 mm)")
    expr("p_back", "AreaAve(StaticPressure,['face-back'])", desc="back face average (check of tap-dn)")
    expr("p_1", "AreaAve(StaticPressure,['plane_p1'])", desc="upstream chamber section (reference)")
    expr("p_2", "AreaAve(StaticPressure,['plane_p2'])", desc="downstream chamber section (reference)")
    expr("m_in", "MassFlow(['inlet'])", desc="mass flow in")
    expr("m_out", "MassFlow(['outlet'])", desc="mass flow out (negative)")
    expr("dp_tap", "p_up - p_dn", out=True, desc="corner-tap differential pressure (main result)")
    expr("Cd", "Q_oil/(A_ori*sqrt(2*dp_tap/rho_oil))", out=True, desc="discharge coefficient")
    expr("F_damp", "dp_tap*A_ann", out=True, desc="damping force = dp_tap x annulus area")
    expr("Re_D", "rho_oil*Q_oil/(PI*(0.002 [m])^2)*0.004 [m]/mu_oil", out=True, desc="bore Reynolds number")
    return sorted(NE.keys())


step("named expressions", expressions)

# ---- boundary conditions
step("inlet velocity %.6g m/s" % U_IN, lambda: S.boundary_conditions.velocity_inlet["inlet"].momentum.velocity_magnitude.set_state(
    {"option": "value", "value": U_IN}))
step("outlet 0 Pa", lambda: S.boundary_conditions.pressure_outlet["outlet"].momentum.gauge_pressure.set_state(
    {"option": "value", "value": 0}))

# ---- methods, monitors
M = s.solution
step("coupled", lambda: setattr(M.methods.p_v_coupling, "flow_scheme", "Coupled"))
step("2nd order", lambda: M.methods.spatial_discretization.discretization_scheme.set_state(
    {"pressure": "second-order", "mom": "second-order-upwind"}))
step("residual criterion none (stop on dp_tap)", lambda: setattr(M.monitor.residual.options, "criterion_type", "none"))


def reports():
    RD = M.report_definitions
    for nm, ex in (("rep_dp_tap", "dp_tap"), ("rep_cd", "Cd")):
        if nm not in RD.expression.keys():
            RD.expression.create(nm)
        RD.expression[nm].define = ex
    rp = M.monitor.report_plots
    if "dp_plot" not in rp.keys():
        rp.create("dp_plot")
    rp["dp_plot"].set_state({"report_defs": ["rep_dp_tap"], "print": True, "title": "corner-tap dp [Pa]"})
    rf = M.monitor.report_files
    if "dp_file" not in rf.keys():
        rf.create("dp_file")
    rf["dp_file"].set_state({"report_defs": ["rep_dp_tap", "rep_cd"], "file_name": os.path.join(CASE, "dp_history.out").replace("\\", "/"),
                             "print": True})


step("report definitions (dp plot / file)", reports, required=False)


def init():
    I = M.initialization
    # Only set a key that exists: assigning a missing key prints a Fluent error, and Workbench then raises
    # "Generic Command" for the whole journal (D09 direct run, 2026-12-08). 2026 R1 axisymmetric: "x-velocity".
    try:
        keys = list(I.defaults.keys())
    except Exception as ex:
        keys = []
        LOG.write("    defaults keys not readable: %s\n" % ex)
    key = next((k for k in ("x-velocity", "axial-velocity") if k in keys), None)
    if key:
        I.defaults[key] = U_IN
        LOG.write("    initial %s = %g m/s\n" % (key, U_IN))
    else:
        LOG.write("    no axial velocity default among %s, initial velocity 0\n" % keys)
    I.standard_initialize()


step("standard initialization", init)

LOG.write("named expressions: %s\n" % {k: NE[k].definition() for k in NE.keys()})
if errors:
    LOG.write("SETUP FAILED: %s\n" % errors)
else:
    open(os.path.join(CASE, "setup_ok.txt"), "w").write("ok\n")
    LOG.write("setup done\n")
LOG.close()
