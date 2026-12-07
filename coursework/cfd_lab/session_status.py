"""Print the state of the running Fluent session without changing anything.

Usage: python session_status.py [server_info_file]
"""
import sys

from lab import SERVER_INFO, connect

solver = connect(sys.argv[1] if len(sys.argv) > 1 else SERVER_INFO)
s = solver.settings
print("active         :", solver.is_active())
try:
    print("2D space       :", s.setup.general.solver.two_dim_space())
except Exception:
    sys.exit("no case loaded yet (use load_case.py)")
print("viscous model  :", s.setup.models.viscous.model())
bcs = s.setup.boundary_conditions
for kind in ("velocity_inlet", "pressure_outlet", "wall", "axis"):
    names = list(getattr(bcs, kind).keys())
    print(f"{kind:15}:", names)
for name in bcs.velocity_inlet.keys():
    print(f"  {name} |V| [m/s]:", bcs.velocity_inlet[name].momentum.velocity_magnitude.value())
print("graphics       :", {k: list(getattr(s.results.graphics, k).keys()) for k in ("mesh", "contour")})
# No solver.exit(): the Fluent window stays open after this script ends.
