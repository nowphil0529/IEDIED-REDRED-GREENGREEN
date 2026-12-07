r"""2D axisymmetric pipe mesh for Fluent (pure Python, no meshing licence needed).

Usage: python pipe_mesh.py <out.msh> --R 1.0 --L 60 --nx 120 --ny 20 [--planes 18,54]
  lengths in mm. x = pipe axis (Fluent axisymmetric: axis on y = 0), y = radius.
  Zones: inlet (velocity-inlet, x = 0), outlet (pressure-outlet, x = L), wall (y = R), axis (y = 0),
  plane_1, plane_2 ... (interior lines x = planes[k], for section reports), interior.
  Prints a JSON line: cells, nodes, faces per zone.

Face orientation (Fluent 2D): c0 is the cell on the LEFT of the walk n0 -> n1 (same as coursework/cfd_lab/geometry/rect_axisym.py).
If Fluent ever reports left-handed faces, flip RIGHT_HANDED below and run again.
"""
import json
import sys

RIGHT_HANDED = False   # Fluent: c0 is on the LEFT of n0 -> n1 (2026-12-07: True gave 2400 left-handed cells)


def build(R, L, nx, ny, planes):
    x = [L * i / nx for i in range(nx + 1)]
    # mild clustering towards the wall (tanh), y[0] = 0, y[ny] = R
    import math
    beta = 1.2
    y = [R * (1.0 - math.tanh(beta * (1.0 - j / ny)) / math.tanh(beta)) for j in range(ny + 1)]
    iplanes = []
    for xp in planes:
        i = round(xp / L * nx)
        if not 0 < i < nx:
            raise ValueError("plane x = %g outside the pipe" % xp)
        iplanes.append(i)
    return x, y, iplanes


def write_msh(path, x, y, iplanes):
    nx, ny = len(x) - 1, len(y) - 1
    nid = lambda i, j: j * (nx + 1) + i + 1          # noqa: E731
    cid = lambda i, j: j * nx + i + 1                # noqa: E731  cell (i, j): lower-left node (i, j)
    zones = {}

    def add(name, a, b, c_right, c_left):
        """face from node a to node b; c_right / c_left: cell on the right / left of a -> b (0 = none)."""
        if not RIGHT_HANDED:
            c_right, c_left = c_left, c_right
        if c_right == 0:                              # c0 must exist: walk the other way
            a, b, c_right, c_left = b, a, c_left, c_right
        zones.setdefault(name, []).append((a, b, c_right, c_left))

    # x-normal faces at column i, walk +y: right side = +x = cell (i, j)
    for i in range(nx + 1):
        for j in range(ny):
            right = cid(i, j) if i < nx else 0
            left = cid(i - 1, j) if i > 0 else 0
            name = "inlet" if i == 0 else "outlet" if i == nx else (
                "plane_%d" % (iplanes.index(i) + 1) if i in iplanes else "interior")
            add(name, nid(i, j), nid(i, j + 1), right, left)
    # y-normal faces at row j, walk +x: right side = -y = cell (i, j-1)
    for j in range(ny + 1):
        for i in range(nx):
            right = cid(i, j - 1) if j > 0 else 0
            left = cid(i, j) if j < ny else 0
            name = "axis" if j == 0 else "wall" if j == ny else "interior"
            add(name, nid(i, j), nid(i + 1, j), right, left)

    spec = [("interior", 0x2, "interior")] + [("plane_%d" % (k + 1), 0x2, "interior") for k in range(len(iplanes))] + [
        ("wall", 0x3, "wall"), ("inlet", 0xa, "velocity-inlet"), ("outlet", 0x5, "pressure-outlet"), ("axis", 0x25, "axis")]
    n_nodes, n_cells = (nx + 1) * (ny + 1), nx * ny
    n_faces = sum(len(v) for v in zones.values())
    with open(path, "w") as fh:
        fh.write('(0 "axisymmetric pipe, x = axis")\n(2 2)\n')
        fh.write("(10 (0 1 %x 0 2))\n(10 (1 1 %x 1 2)(\n" % (n_nodes, n_nodes))
        fh.write("\n".join("%.12e %.12e" % (x[i] / 1000.0, y[j] / 1000.0) for j in range(ny + 1) for i in range(nx + 1)))
        fh.write("\n))\n(12 (0 1 %x 0))\n(12 (2 1 %x 1 3))\n" % (n_cells, n_cells))
        fh.write("(13 (0 1 %x 0))\n" % n_faces)
        first = 1
        for zid, (name, bc, _) in enumerate(spec, start=3):
            fl = zones[name]
            last = first + len(fl) - 1
            fh.write("(13 (%x %x %x %x 2)(\n" % (zid, first, last, bc))
            fh.write("\n".join("%x %x %x %x" % f for f in fl))
            fh.write("\n))\n")
            first = last + 1
        fh.write("(45 (2 fluid fluid)())\n")
        for zid, (name, _, ztype) in enumerate(spec, start=3):
            fh.write("(45 (%d %s %s)())\n" % (zid, ztype, name))
    return dict(cells=n_cells, nodes=n_nodes, faces={k: len(v) for k, v in zones.items()})


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = dict(R=1.0, L=60.0, nx=120, ny=20, planes="18,54")
    out = a[0]
    for k in list(opt):
        if "--" + k in a:
            opt[k] = type(opt[k])(a[a.index("--" + k) + 1])
    planes = [float(v) for v in str(opt["planes"]).split(",") if v]
    x, y, ip = build(opt["R"], opt["L"], opt["nx"], opt["ny"], planes)
    info = write_msh(out, x, y, ip)
    info.update(R_mm=opt["R"], L_mm=opt["L"], nx=opt["nx"], ny=opt["ny"], planes_mm=[x[i] for i in ip],
                dy_wall_mm=y[-1] - y[-2])
    print(json.dumps(info))
