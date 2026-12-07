o = open(r"C:\cfdwork\ied_v2\logs\probe_run.txt", "w")
try:
    solver.solution.run_calculation.iterate(iter_count=30)
    for n in ("p_up", "p_dn", "dp_tap", "C_cfd", "Re_D"):
        try:
            o.write("%s = %s\n" % (n, solver.setup.named_expressions[n].get_value()))
        except Exception as ex:
            o.write("%s err %s\n" % (n, ex))
    o.write("bc inlet %s\n" % solver.setup.boundary_conditions.velocity_inlet["inlet"].momentum.velocity_magnitude.get_state())
    o.write("params %s\n" % solver.parameters.input_parameters.get_state() if hasattr(solver.parameters.input_parameters, "get_state") else "")
except Exception as ex:
    o.write("ERR %s\n" % ex)
o.write("end\n")
o.close()
