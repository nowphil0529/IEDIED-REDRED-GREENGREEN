"""Lecture 5 Problem 2: laminar pipe entrance flow, 2D axisymmetric Fluent run.

Units: SI (m, kg, s, Pa).
Usage: python run_fluent.py <nx> <ny>
Writes run_<nx>x<ny>/nodes.csv with node values of axial velocity on the whole domain.
"""
import os
import sys

import ansys.fluent.core as pyfluent

from make_mesh import write_msh

V_IN = 0.01  # m/s
N_ITER = 350

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("AWP_ROOT261", r"C:\Program Files\ANSYS Inc\ANSYS Student\v261")

nx, ny = int(sys.argv[1]), int(sys.argv[2])
run_dir = os.path.join(HERE, f"run_{nx}x{ny}")
os.makedirs(run_dir, exist_ok=True)
mesh = os.path.join(run_dir, "pipe.msh")
write_msh(mesh, nx, ny)

solver = pyfluent.launch_fluent(
    product_version="26.1.0",
    dimension=2,
    precision="double",
    processor_count=1,
    mode="solver",
    ui_mode="no_gui",
    cwd=run_dir,
)
s = solver.settings
try:
    s.file.read_case(file_name=mesh)
    s.mesh.check()

    s.setup.general.solver.two_dim_space = "axisymmetric"
    s.setup.models.viscous.model = "laminar"
    air = s.setup.materials.fluid["air"]
    print("air density  :", air.density.value())
    print("air viscosity:", air.viscosity.value())

    s.setup.boundary_conditions.velocity_inlet["velocity_inlet"].momentum.velocity_magnitude.value = V_IN
    s.solution.methods.p_v_coupling.flow_scheme = "SIMPLE"
    s.solution.monitor.residual.options.criterion_type = "none"

    s.solution.initialization.hybrid_initialize()
    s.solution.run_calculation.iterate(iter_count=N_ITER)

    s.file.export.ascii(
        file_name=os.path.join(run_dir, "nodes.csv"),
        surface_name_list=["interior-fluid", "axis", "wall", "velocity_inlet", "pressure_outlet"],
        delimiter="comma",
        quantities=["axial-velocity", "velocity-magnitude"],
        location="node",
    )
    s.file.write(file_type="case-data", file_name=os.path.join(run_dir, "pipe.cas.h5"))
finally:
    solver.exit()
