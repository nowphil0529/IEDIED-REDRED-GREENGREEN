"""Lecture 5 Assignment 1 Q3: entrance length on five meshes, in the running Fluent GUI.

Units: SI. Usage: python lecture05_mesh_study.py <out_root> <nx>x<ny> [<nx>x<ny> ...]
For each mesh: build + load (load_case.py), solve to absolute residuals < TOL,
save mesh/residual pictures, then run lecture05_post.py into <out_root>/mesh_<nx>x<ny>.
"""
import json
import os
import shutil
import subprocess
import sys

from lab import LAB, SNAP_DIR, connect, snapshot

TOL, MAX_ITER = 1e-9, 8000
BASE_CASE = os.path.join(LAB, "..", "week05", "cfd_case_lecture05_pipe", "case.json")
py = sys.executable
out_root = os.path.abspath(sys.argv[1])

for spec in sys.argv[2:]:
    nx, ny = map(int, spec.split("x"))
    out = os.path.join(out_root, f"mesh_{nx}x{ny}")
    os.makedirs(out, exist_ok=True)
    case = json.load(open(BASE_CASE))
    case["mesh"].update(nx=nx, ny=ny)
    case_file = os.path.join(out, "case.json")
    json.dump(case, open(case_file, "w"), indent=2)

    subprocess.run([py, os.path.join(LAB, "load_case.py"), case_file], check=True)
    shutil.copyfile(os.path.join(SNAP_DIR, "mesh.png"), os.path.join(out, "mesh.png"))

    solver = connect()
    s = solver.settings
    res = s.solution.monitor.residual
    res.options.criterion_type = "absolute"
    for eq in res.equations.keys():
        res.equations[eq].check_convergence = True
        res.equations[eq].absolute_criteria = TOL
    s.solution.initialization.hybrid_initialize()
    s.solution.run_calculation.iterate(iter_count=MAX_ITER)
    res.plot()
    snapshot(solver, "residuals", out)

    subprocess.run([py, os.path.join(LAB, "lecture05_post.py"), out], check=True)
    print(f"=== {nx}x{ny} done ===", flush=True)
