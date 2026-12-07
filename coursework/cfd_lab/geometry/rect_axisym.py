"""Structured quad mesh of a rectangle (x: axial, y: radial) as a Fluent ASCII .msh file.

Units: SI (m). Domain x in [0, L], y in [0, R]; y = 0 is the axis (or a wall/symmetry
if the case is planar). Boundary names: velocity_inlet, pressure_outlet, wall, axis.
wall_ratio = (cell height at y=0) / (cell height at y=R); > 1 refines toward the wall.
Generalized from week05/make_mesh.py (that file is kept unchanged).
"""


def node_coords(length, n, ratio=1.0):
    """n cells on [0, length], geometric sizes with first/last size = ratio."""
    if ratio == 1.0:
        return [length * k / n for k in range(n + 1)]
    q = (1.0 / ratio) ** (1.0 / (n - 1))
    h0 = length * (1 - q) / (1 - q**n)
    pts, x = [0.0], 0.0
    for k in range(n):
        x += h0 * q**k
        pts.append(x)
    pts[-1] = length
    return pts


BC_CODES = {"wall": 0x3, "velocity-inlet": 0xA, "pressure-outlet": 0x5, "axis": 0x25, "symmetry": 0x7}


def write_msh(path, L, R, nx, ny, wall_ratio=1.0, axis_type="axis", edges=None):
    """edges: optional {"left"|"right"|"top"|"bottom": (zone type, zone name)} overriding the
    default inlet/outlet/wall/axis edges (e.g. a Couette channel with moving and fixed walls)."""
    xs = node_coords(L, nx)
    ys = node_coords(R, ny, wall_ratio)

    def nid(i, j):  # node index (1-based)
        return i + j * (nx + 1) + 1

    def cid(i, j):  # cell index (1-based)
        return i + j * nx + 1

    nodes = [(xs[i], ys[j]) for j in range(ny + 1) for i in range(nx + 1)]

    # Each face: (n0, n1, c0, c1); c0 lies to the left when walking n0 -> n1
    # (Fluent's right-hand rule; the opposite order gives negative cell volumes).
    interior = []
    for j in range(ny):
        for i in range(1, nx):  # vertical faces
            interior.append((nid(i, j + 1), nid(i, j), cid(i, j), cid(i - 1, j)))
    for j in range(1, ny):
        for i in range(nx):  # horizontal faces
            interior.append((nid(i + 1, j), nid(i, j), cid(i, j - 1), cid(i, j)))
    inlet = [(nid(0, j + 1), nid(0, j), cid(0, j), 0) for j in range(ny)]
    outlet = [(nid(nx, j), nid(nx, j + 1), cid(nx - 1, j), 0) for j in range(ny)]
    axis = [(nid(i, 0), nid(i + 1, 0), cid(i, 0), 0) for i in range(nx)]
    wall = [(nid(i + 1, ny), nid(i, ny), cid(i, ny - 1), 0) for i in range(nx)]

    sides = {
        "left": ("velocity-inlet", "velocity_inlet"),
        "right": ("pressure-outlet", "pressure_outlet"),
        "top": ("wall", "wall"),
        "bottom": (axis_type, "axis" if axis_type == "axis" else f"bottom_{axis_type}"),
    }
    sides.update(edges or {})
    faces = {"left": inlet, "right": outlet, "top": wall, "bottom": axis}
    # (zone id, bc type, zone type name, zone name, faces); bc types are hex in the file
    zones = [(3, 0x2, "interior", "interior-fluid", interior)]
    for zid, side in enumerate(("left", "right", "top", "bottom"), start=4):
        ztype, name = sides[side]
        zones.append((zid, BC_CODES[ztype], ztype, name, faces[side]))
    n_nodes, n_cells = len(nodes), nx * ny
    n_faces = sum(len(z[4]) for z in zones)

    out = ['(0 "rect_axisym mesh")', "(2 2)"]
    out.append(f"(10 (0 1 {n_nodes:x} 0 2))")
    out.append(f"(10 (1 1 {n_nodes:x} 1 2)(")
    out += [f"{x:.10e} {y:.10e}" for x, y in nodes]
    out.append("))")
    out.append(f"(12 (0 1 {n_cells:x} 0))")
    out.append(f"(12 (2 1 {n_cells:x} 1 3))")
    out.append(f"(13 (0 1 {n_faces:x} 0))")
    first = 1
    for zid, bc, _, _, faces in zones:
        last = first + len(faces) - 1
        out.append(f"(13 ({zid:x} {first:x} {last:x} {bc:x} 2)(")
        out += [f"{a:x} {b:x} {c0:x} {c1:x}" for a, b, c0, c1 in faces]
        out.append("))")
        first = last + 1
    out.append("(45 (2 fluid fluid)())")
    for zid, _, ztype, name, _ in zones:
        out.append(f"(45 ({zid} {ztype} {name})())")
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")
    return n_cells
