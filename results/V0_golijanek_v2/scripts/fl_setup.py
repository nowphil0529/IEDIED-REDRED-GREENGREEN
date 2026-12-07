# Fluent 2026 R1 in-process Python journal (settings API): complete ied_v2 case setup.
# Works both in a Workbench Setup cell and in standalone Fluent. Reads optional overrides from
# C:\cfdwork\ied_v2\04_setup\setup_params.json  (rho, mu, U, profile, iters, crit).
import json
import os

W = r"C:\cfdwork\ied_v2"
LOG = open(W + r"\logs\fl_setup.log", "w")
P = dict(rho=855.6, mu=0.0179676, U=0.156048, profile=1, iters=8000, crit=1e-9)   # default = case S3_4 (V2)
pf = W + r"\04_setup\setup_params.json"
if os.path.exists(pf):
    P.update(json.load(open(pf)))
LOG.write("params %s\n" % P)
s = solver
S = s.setup


def step(label, fn):
    try:
        fn()
        LOG.write("OK  %s\n" % label)
    except Exception as ex:
        LOG.write("ERR %s: %s: %s\n" % (label, type(ex).__name__, ex))
    LOG.flush()


# ---- zone names: Workbench names the cell zone after the body -> rename to "fluid"
def rename_zones():
    for old in list(S.cell_zone_conditions.fluid.keys()):
        if old != "fluid":
            s.execute_tui('/define/boundary-conditions/zone-name "%s" fluid' % old)


step("rename cell zone", rename_zones)

# ---- General / Models  (Lecture 04 p.42-43)
step("axisymmetric steady pressure-based", lambda: S.general.solver.set_state(
    {"type": "pressure-based", "two_dim_space": "axisymmetric", "time": "steady"}))
step("gravity off", lambda: S.general.operating_conditions.gravity.set_state({"enable": False}))
step("laminar", lambda: setattr(S.models.viscous, "model", "laminar"))
step("energy off", lambda: setattr(S.models.energy, "enabled", False))

# ---- Named expressions. Inputs become Workbench input parameters.
NE = S.named_expressions


def expr(name, definition, inp=False, out=False, desc=""):
    if name not in NE.keys():
        NE.create(name)
    NE[name].set_state({"definition": definition, "input_parameter": inp, "output_parameter": out,
                        "description": desc})


step("expressions", lambda: [
    expr("rho_in", "%r [kg/m^3]" % P["rho"], inp=True, desc="oil density (paper Table 1)"),
    expr("mu_in", "%r [Pa*s]" % P["mu"], inp=True, desc="dynamic viscosity = rho * nu"),
    expr("U_in", "%r [m/s]" % P["U"], inp=True, desc="mean pipe velocity = Q / (pi D^2 / 4)"),
    expr("profile", "%d" % P["profile"], inp=True, desc="1 = fully developed parabola, 0 = uniform"),
    expr("D_pipe", "0.05 [m]", desc="pipe diameter DN50"),
    expr("d_ori", "0.025 [m]", desc="orifice bore"),
    expr("u_inlet", "U_in*(profile*2*(1-(y/(D_pipe/2))^2) + (1-profile))",
         desc="inlet axial velocity profile"),
    expr("p_up", "AreaAve(StaticPressure,['tap-up'])", desc="corner tap +p"),
    expr("p_dn", "AreaAve(StaticPressure,['tap-dn'])", desc="corner tap -p"),
    expr("dp_tap", "p_up - p_dn", out=True, desc="corner-tap differential pressure"),
    expr("Q_vol", "U_in*PI*D_pipe^2/4", desc="volume flow rate"),
    expr("C_cfd", "Q_vol*sqrt(1-(d_ori/D_pipe)^4)/(PI*d_ori^2/4*sqrt(2*dp_tap/rho_in))", out=True,
         desc="discharge coefficient, paper Eq. (1)"),
    expr("Re_D", "rho_in*U_in*D_pipe/mu_in", out=True, desc="pipe Reynolds number"),
])

# ---- Material: Hydrol L-HL 22 with expression-driven properties  (Lecture 04 p.44)
def material():
    F = S.materials.fluid
    if "hydrol-l-hl22" not in F.keys():
        s.execute_tui("/define/materials/copy fluid air")
        s.execute_tui('/define/materials/change-create air hydrol-l-hl22 yes constant 855.6 no no yes constant 0.0179676 no no no no')
    F["hydrol-l-hl22"].density.set_state({"option": "value", "value": "rho_in"})
    F["hydrol-l-hl22"].viscosity.set_state({"option": "value", "value": "mu_in"})
    LOG.write("    material state %s\n" % F["hydrol-l-hl22"].get_state())


step("material", material)
step("cell zone material", lambda: S.cell_zone_conditions.fluid["fluid"].set_state(
    {"general": {"material": "hydrol-l-hl22"}}) if "general" in S.cell_zone_conditions.fluid["fluid"].child_names
    else s.execute_tui("/define/boundary-conditions/set/fluid fluid () material yes hydrol-l-hl22 quit"))

# ---- Boundary conditions  (Lecture 04 p.45)
step("inlet velocity expression", lambda: S.boundary_conditions.velocity_inlet["inlet"].momentum.velocity_magnitude.set_state(
    {"option": "value", "value": "u_inlet"}))
step("outlet 0 Pa", lambda: S.boundary_conditions.pressure_outlet["outlet"].momentum.gauge_pressure.set_state(
    {"option": "value", "value": 0}) if "momentum" in S.boundary_conditions.pressure_outlet["outlet"].child_names
    else None)

# ---- Methods / residuals
M = s.solution
step("SIMPLE", lambda: setattr(M.methods.p_v_coupling, "flow_scheme", "SIMPLE"))
step("2nd order", lambda: M.methods.spatial_discretization.discretization_scheme.set_state(
    {"pressure": "second-order", "mom": "second-order-upwind"}))
step("residual criteria", lambda: [M.monitor.residual.equations[e].set_state({"absolute_criteria": P["crit"]})
                                   for e in M.monitor.residual.equations.keys()])

# ---- Report definitions: dp and C every iteration -> plot + file (the "during the run" pictures)
def reports():
    RD = M.report_definitions.surface
    for nm, surf in (("pup", "tap-up"), ("pdn", "tap-dn")):
        if nm not in RD.keys():
            RD.create(nm)
        RD[nm].set_state({"report_type": "surface-areaavg", "field": "pressure", "surface_names": [surf]})
    rf = M.monitor.report_files
    if "tapfile" not in rf.keys():
        rf.create("tapfile")
    rf["tapfile"].set_state({"report_defs": ["pup", "pdn"], "file_name": P.get("hist", "tap_history.out"), "print": True})
    rp = M.monitor.report_plots
    if "tapplot" not in rp.keys():
        rp.create("tapplot")
    rp["tapplot"].set_state({"report_defs": ["pup", "pdn"], "print": True, "title": "corner-tap pressure [Pa]"})
    LOG.write("    report state %s\n" % RD["pup"].get_state())


step("report definitions", reports)

# ---- Initialization + iteration count (Workbench Solution cell uses iter_count)
LOG.write("    init type %s\n" % M.initialization.initialization_type())
step("initialize", lambda: M.initialization.initialize())
step("iter_count", lambda: setattr(M.run_calculation, "iter_count", int(P["iters"])))
LOG.write("named expressions: %s\n" % {k: NE[k].definition() for k in NE.keys()})
LOG.write("setup done\n")
LOG.close()
