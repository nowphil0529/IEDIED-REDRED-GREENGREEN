"""GUI test of run_fluent.py: same case, but the Fluent window opens and stays open.

Units: SI (m, kg, s, Pa).
Usage: python run_fluent_gui.py <nx> <ny>
Results go to run_gui_<nx>x<ny>/ so the no-GUI results are left untouched.
Close the Fluent window yourself when done (File > Exit).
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
run_dir = os.path.join(HERE, f"run_gui_{nx}x{ny}")
os.makedirs(run_dir, exist_ok=True)
mesh = os.path.join(run_dir, "pipe.msh")
write_msh(mesh, nx, ny)

solver = pyfluent.launch_fluent(
    product_version="26.1.0",
    dimension=2,
    precision="double",
    processor_count=1,
    mode="solver",
    ui_mode="gui",
    cwd=run_dir,
    cleanup_on_exit=False,  # keep Fluent running after this script ends
    start_watchdog=False,
)
s = solver.settings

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
s.solution.run_calculation.iterate(iter_count=N_ITER)  # residual plot updates live in the GUI

s.file.export.ascii(
    file_name=os.path.join(run_dir, "nodes.csv"),
    surface_name_list=["interior-fluid", "axis", "wall", "velocity_inlet", "pressure_outlet"],
    delimiter="comma",
    quantities=["axial-velocity", "velocity-magnitude"],
    location="node",
)
s.file.write(file_type="case-data", file_name=os.path.join(run_dir, "pipe.cas.h5"))

# Graphics objects for the GUI (Results > Graphics); the contour is displayed last.
g = s.results.graphics
g.mesh.create("pipe-mesh")
g.mesh["pipe-mesh"].surfaces_list = g.mesh["pipe-mesh"].surfaces_list.allowed_values()
g.contour.create("velocity-contour")
contour = g.contour["velocity-contour"]
contour.field = "velocity-magnitude"
contour.surfaces_list = contour.surfaces_list.allowed_values()
g.views.mirror_zones = ["axis"]  # show the full pipe, mirrored about the axis
contour.display()

print("Done. Fluent stays open; close it from the Fluent window (File > Exit).")
