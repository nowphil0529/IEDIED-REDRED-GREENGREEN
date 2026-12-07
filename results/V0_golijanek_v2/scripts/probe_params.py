o = open(r"C:\cfdwork\ied_v2\logs\probe_params.txt", "w")
s = solver
try:
    o.write("parameters state: %s\n" % s.parameters.get_state())
except Exception as ex:
    o.write("state err %s\n" % ex)
try:
    o.write("input children: %s\n" % s.parameters.input_parameters.child_names)
    o.write("enable_in_tui: %s\n" % s.parameters.enable_in_tui())
except Exception as ex:
    o.write("child err %s\n" % ex)
NE = s.setup.named_expressions
for n in ("rho_in", "mu_in", "U_in", "profile", "dp_tap"):
    o.write("%s %s\n" % (n, NE[n].get_state()))
# give the inputs explicit parameter names (outputs got P1..P3 automatically)
for n in ("rho_in", "mu_in", "U_in", "profile"):
    try:
        NE[n].parametername = n
        o.write("set parametername %s ok\n" % n)
    except Exception as ex:
        o.write("parametername %s err %s\n" % (n, ex))
o.write("after: %s\n" % s.parameters.get_state())
o.close()
