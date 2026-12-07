# Fluent 2026 R1 in-process Python: probe settings API paths needed for ied_v2.
out = open(r"C:\cfdwork\ied_v2\logs\probe_api.txt", "w")
s = solver


def tryit(label, fn):
    try:
        r = fn()
        out.write("OK  %s -> %s\n" % (label, r))
    except Exception as ex:
        out.write("ERR %s -> %s: %s\n" % (label, type(ex).__name__, ex))


tryit("general children", lambda: s.setup.general.child_names)
tryit("general.solver", lambda: s.setup.general.solver.get_state())
tryit("2d space allowed", lambda: s.setup.general.solver.two_dim_space.allowed_values())
tryit("operating_conditions", lambda: s.setup.general.operating_conditions.get_state())
tryit("viscous model allowed", lambda: s.setup.models.viscous.model.allowed_values())
tryit("energy", lambda: s.setup.models.energy.get_state())
tryit("materials children", lambda: s.setup.materials.child_names)
tryit("fluid materials", lambda: list(s.setup.materials.fluid.keys()))
tryit("air state", lambda: s.setup.materials.fluid["air"].get_state())
tryit("density option allowed", lambda: s.setup.materials.fluid["air"].density.option.allowed_values())
tryit("cell zones", lambda: list(s.setup.cell_zone_conditions.fluid.keys()))
tryit("bc vi", lambda: list(s.setup.boundary_conditions.velocity_inlet.keys()))
tryit("inlet state", lambda: s.setup.boundary_conditions.velocity_inlet["inlet"].get_state())
tryit("named_expressions add", lambda: s.setup.named_expressions.create("u_in"))
tryit("ne state", lambda: s.setup.named_expressions["u_in"].get_state())
tryit("ne children", lambda: s.setup.named_expressions["u_in"].child_names)
tryit("report defs children", lambda: s.solution.report_definitions.child_names)
tryit("surface rd create", lambda: s.solution.report_definitions.surface.create("p_up"))
tryit("surface rd state", lambda: s.solution.report_definitions.surface["p_up"].get_state())
tryit("surface rd report_type allowed", lambda: s.solution.report_definitions.surface["p_up"].report_type.allowed_values())
tryit("expression rd create", lambda: s.solution.report_definitions.expression.create("dp_rd"))
tryit("expression rd state", lambda: s.solution.report_definitions.expression["dp_rd"].get_state())
tryit("methods", lambda: s.solution.methods.get_state())
tryit("residual", lambda: s.solution.monitor.residual.get_state())
tryit("parameters", lambda: s.parameters.child_names)
tryit("tui define", lambda: dir(s.tui.define)[:50])
out.close()
