"""Cantilever beam tip deflection: MAPDL vs. Euler-Bernoulli theory."""
import os

from ansys.mapdl.core import launch_mapdl

L, E, b, h, P = 1.0, 200e9, 0.02, 0.04, 1000.0  # m, Pa, m, m, N
I = b * h**3 / 12
theory = P * L**3 / (3 * E * I)

mapdl = launch_mapdl(
    exec_file=r"C:\Program Files\ANSYS Inc\ANSYS Student\v261\ansys\bin\winx64\ANSYS261.exe",
    run_location=os.path.join(os.path.dirname(os.path.abspath(__file__)), "run"),
    override=True,
    loglevel="ERROR",
)
mapdl.clear()
mapdl.prep7()
mapdl.et(1, "BEAM188")
mapdl.sectype(1, "BEAM", "RECT")
mapdl.secdata(h, b)  # BEAM188 RECT: first value spans global Y (bending direction)
mapdl.mp("EX", 1, E)
mapdl.mp("PRXY", 1, 0.3)
n = 20
for i in range(n + 1):
    mapdl.n(i + 1, L * i / n, 0, 0)
for i in range(n):
    mapdl.e(i + 1, i + 2)
mapdl.d(1, "ALL")
mapdl.f(n + 1, "FY", -P)
mapdl.run("/SOLU")
mapdl.antype("STATIC")
mapdl.solve()
mapdl.finish()
mapdl.post1()
mapdl.set(1, 1)
uy = mapdl.post_processing.nodal_displacement("Y")[-1]
print(f"MAPDL  tip deflection: {uy*1e3:.4f} mm")
print(f"Theory tip deflection: {-theory*1e3:.4f} mm")
print(f"Error: {abs(uy + theory) / theory * 100:.3f} %")
mapdl.exit()
