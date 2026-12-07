"""Build the mesh from a case.json and set the case up in the running Fluent GUI.

Usage: python load_case.py cases/<name>/case.json
Replaces whatever case is open in Fluent. Shows the mesh and saves snapshots/mesh.png.
"""
import json
import os
import sys

from geometry.rect_axisym import write_msh
from lab import connect, snapshot

case_file = os.path.abspath(sys.argv[1])
case = json.load(open(case_file))
work = os.path.join(os.path.dirname(case_file), "work")
os.makedirs(work, exist_ok=True)

geo, mesh = case["geometry"], case["mesh"]
msh = os.path.join(work, "mesh.msh")
edges = {k: tuple(v) for k, v in geo.get("edges", {}).items()}
cells = write_msh(msh, geo["L"], geo["R"], mesh["nx"], mesh["ny"], mesh.get("wall_ratio", 1.0), edges=edges)
print(f"mesh: {mesh['nx']} x {mesh['ny']} = {cells} cells, wall_ratio {mesh.get('wall_ratio', 1.0)}")

solver = connect()
s = solver.settings
s.file.read_case(file_name=msh)
if "periodic" in mesh:
    # Translational periodic pair via the TUI (as in the lecture; the settings-API command rejects
    # these arguments in 26.1). Answers: rotational? no, create periodic zones? yes, auto translation? yes
    zone, shadow = mesh["periodic"]
    solver.tui.mesh.modify_zones.make_periodic(zone, shadow, "no", "yes", "yes")
    # Pure Couette: no driving pressure gradient across the periodic pair (slide 77).
    # Set through the settings API; the TUI pressure-gradient-specification command errors in 26.1.
    pc = s.setup.boundary_conditions.settings.periodic_conditions
    pc.type = "pressure-gradient"
    pc.pressure_gradient = mesh.get("periodic_pressure_gradient", 0.0)
    print("periodic:", pc())

phys = case["physics"]
s.setup.general.solver.two_dim_space = phys["two_dim_space"]
s.setup.models.viscous.model = phys["viscous"]
if phys["viscous"] == "k-epsilon":
    s.setup.models.viscous.k_epsilon_model = phys.get("k_epsilon_model", "standard")
    s.setup.models.viscous.near_wall_treatment.wall_treatment = phys.get("wall_treatment", "standard-wall-fn")
mat = s.setup.materials.fluid[phys["material"]["name"]]
mat.density.value = phys["material"]["density"]
mat.viscosity.value = phys["material"]["viscosity"]

for name, v in case["bc"].get("velocity_inlet", {}).items():
    s.setup.boundary_conditions.velocity_inlet[name].momentum.velocity_magnitude.value = v
# Moving wall: translational, +x direction, speed in m/s.
for name, speed in case["bc"].get("moving_wall", {}).items():
    m = s.setup.boundary_conditions.wall[name].momentum
    m.wall_motion = "Moving Wall"
    m.velocity_spec = "Translational"
    m.speed = speed
    m.direction = [1, 0]
# Turbulent inlet: intensity as a fraction (0.0486 = 4.86 %), hydraulic diameter in m.
for name, t in case["bc"].get("inlet_turbulence", {}).items():
    turb = s.setup.boundary_conditions.velocity_inlet[name].turbulence
    turb.turbulence_specification = "Intensity and Hydraulic Diameter"
    turb.turbulent_intensity = t["intensity"]
    turb.hydraulic_diameter = t["hydraulic_diameter"]

sol = case["solver"]
s.solution.methods.p_v_coupling.flow_scheme = sol["scheme"]
if not sol.get("check_convergence", True):
    s.solution.monitor.residual.options.criterion_type = "none"

# Cell-zone surface so contours fill the area (2D boundary/interior surfaces are only lines).
zs = s.results.surfaces.zone_surface
if "fluid-surface" not in zs.keys():
    zs.create("fluid-surface")
    zs["fluid-surface"].zone_name = "fluid"

g = s.results.graphics
if "mesh" not in g.mesh.keys():
    g.mesh.create("mesh")
g.mesh["mesh"].surfaces_list = g.mesh["mesh"].surfaces_list.allowed_values()
g.views.mirror_zones = ["axis"] if phys["two_dim_space"] == "axisymmetric" else []
g.mesh["mesh"].display()
print("snapshot:", snapshot(solver, "mesh"))
