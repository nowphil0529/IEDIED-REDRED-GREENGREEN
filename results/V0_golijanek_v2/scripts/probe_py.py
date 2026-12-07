out = open(r"C:\cfdwork\ied_v2\logs\probe_py.txt", "w")
out.write("globals: %s\n" % sorted(k for k in globals().keys() if not k.startswith("__"))[:80])
for nm in ("solver", "session", "settings", "setup", "solution"):
    out.write("%s in globals: %s\n" % (nm, nm in globals()))
try:
    s = solver
    out.write("solver ok %s\n" % type(s))
    out.write("children: %s\n" % s.setup.child_names)
except Exception as ex:
    out.write("solver err %s\n" % ex)
out.close()
