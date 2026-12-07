# Fluent in-process Python: build base cases (same setup as the Workbench case) on other meshes.
W = r"C:\cfdwork\ied_v2"
LOG = open(W + r"\logs\fl_make_base.log", "a")
for tag in ("coarse", "fine", "medium_long50D"):
    try:
        solver.file.read_case(file_name="C:/cfdwork/ied_v2/03_mesh/orifice_%s.msh" % tag)
        exec(open(W + r"\scripts\fl_setup.py").read(), {"solver": solver, "__name__": "fl_setup"})
        solver.file.write_case(file_name="C:/cfdwork/ied_v2/05_solve/base_%s.cas.h5" % tag)
        LOG.write("base %s ok\n" % tag)
    except Exception as ex:
        LOG.write("base %s FAILED %s\n" % (tag, ex))
    LOG.flush()
LOG.close()
