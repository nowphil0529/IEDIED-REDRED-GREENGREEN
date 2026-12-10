r"""WP1 mesh: chamber - bore - orifice - chamber, 2D axisymmetric, multi-block structured quads (pure Python).

Usage: python wp1_mesh.py <out.msh> [--edge sharp|chamfer|round] [--angle 45] [--level 1.0] [--png mesh.png]
  Damper scale (mm, written in metres). x = axis (flow direction), y = radius. Orifice front face at x = 0.
  Geometry and names: docs/WP1_형상/README.md.

Zones (Fluent): inlet (velocity-inlet), outlet (pressure-outlet), axis, wall, wall-orifice, face-back, tap-up, tap-dn
(walls), plane_p1, plane_p2 (interior lines for section averages), interior.
Prints one JSON line: cells, nodes, faces per zone, min/max cell size, quality numbers.

Face orientation (Fluent 2D): c0 is the cell on the LEFT of the walk n0 -> n1 (same rule as
templates/fluent_pipe/pipe_mesh.py, checked on Fluent 2026 R1). Cells are built counter-clockwise, so each cell
edge walked in cell order has its cell on the left.
"""
import json
import math
import sys

# ---- geometry (mm) ----
RC, RB, RO = 20.0, 2.0, 1.0              # chamber, bore, orifice radius
L_UP, L_B, L_O, L_DN = 40.0, 120.0, 2.0, 200.0
E = 0.4                                  # chamfer depth / round radius (0.2 d)
ANG = 45.0                               # chamfer half angle (deg), set by --angle
T = 0.04                                 # tap strip length (V0: 0.5 mm at 12.5x scale)
X0, XB, X3 = -(L_UP + L_B), -L_B, L_O + L_DN
XP1, XP2 = X0 + 10.0, 102.0              # section planes for p1, p2


def spacing(L, h1, h2, q, hmax):
    """Node offsets 0..L. Cells grow from h1 (start) and h2 (end) by ratio q up to hmax, then are scaled to fit L."""
    a, b = [h1], [h2]
    while sum(a) + sum(b) < L:
        if a[-1] <= b[-1]:
            a.append(min(a[-1] * q, hmax))
        else:
            b.append(min(b[-1] * q, hmax))
    sizes = a + b[::-1]
    k = L / sum(sizes)
    out, s = [0.0], 0.0
    for h in sizes:
        s += h * k
        out.append(s)
    out[-1] = L
    return out


def fixed(p0, p1, n, h_end):
    """n cells from p0 to p1, the last cell (at p1) = h_end, constant ratio (found by bisection)."""
    L = p1 - p0
    lo, hi = 0.5, 2.0
    for _ in range(200):
        r = 0.5 * (lo + hi)
        tot = sum(h_end * r ** k for k in range(n))
        lo, hi = (r, hi) if tot < L else (lo, r)
    sizes = [h_end * r ** k for k in range(n)][::-1]
    k = L / sum(sizes)
    out, acc = [p0], p0
    for h in sizes:
        acc += h * k
        out.append(acc)
    out[-1] = p1
    return out


def seg(p0, p1, h1, h2, q, hmax):
    return [p0 + t for t in spacing(p1 - p0, h1, h2, q, hmax)]


def build(edge, level):
    f = 1.0 / level
    h0 = 0.008 * f            # first cell at the orifice faces, edges and tap walls (V0 medium 0.1 mm / 12.5)
    q = 1.0 + 0.08 * f        # growth ratio
    HC = RO + E                                 # edge start height on the front face (round)
    ang = math.radians(ANG)
    if edge == "sharp":
        H, XM = RO, 0.0
    elif edge == "chamfer":
        HC = RO + E * math.tan(ang)
        H, XM = HC, 0.0
    else:   # round: core / annulus line meets the arc at its 45-degree point M = (XM, H); centre (E, HC)
        H, XM = HC - E * math.sin(math.pi / 4), E - E * math.cos(math.pi / 4)

    # ---- axial node lines ----
    xa = {}
    xa["up1"] = seg(X0, XP1, 1.0 * f, 0.5 * f, q, 1.0 * f)
    xa["up2"] = seg(XP1, XB, 0.5 * f, 0.02 * f, q, 1.0 * f)           # towards the chamber -> bore step
    xa["bore"] = seg(XB, -T, 0.02 * f, h0, q, 0.4 * f)
    xa["tapu"] = seg(-T, 0.0, h0, h0, 1.0, h0)                       # 5 cells at medium
    if edge == "round":
        xa["tapu"] = seg(-T, 0.0, h0 / 2, h0 / 2, 1.0, h0 / 2)       # 10 cells: the block below also spans the arc
    xe = 0.0 if edge == "sharp" else E
    if edge != "sharp":
        xa["ent"] = seg(XM, E, h0, h0, q, 0.05 * f)
    xa["hole"] = seg(xe, L_O, h0, h0, q, 0.05 * f)
    xa["dn1"] = seg(L_O, XP2, h0, 1.0 * f, q, 1.0 * f)
    xa["dn2"] = seg(XP2, X3, 1.0 * f, 2.0 * f, q, 2.0 * f)

    # ---- radial node lines ----
    ra = {}
    ra["core"] = seg(0.0, H, 0.05 * f, h0, q, 0.05 * f)              # axis -> H (fine at H)
    ra["ann"] = seg(H, RB, h0, h0, q, 0.05 * f)                      # H -> bore wall
    ra["ch_up"] = seg(RB, RC, 0.02 * f, 0.5 * f, q, 0.5 * f)
    ra["hole"] = [r * RO / H for r in ra["core"]]                    # orifice core: core lines scaled (same count)
    ra["dn_a"] = seg(RO, RB, h0, h0, q, 0.05 * f)                    # downstream: orifice radius -> tap-dn
    ra["dn_t"] = seg(RB, RB + T, h0, h0, 1.0, h0)
    ra["dn_c"] = seg(RB + T, RC, h0, 0.5 * f, q, 0.5 * f)

    blocks = []

    def rect(xs, rs):
        B = [(x, rs[0]) for x in xs]
        Tp = [(x, rs[-1]) for x in xs]
        Lf = [(xs[0], r) for r in rs]
        Rt = [(xs[-1], r) for r in rs]
        blocks.append((B, Tp, Lf, Rt))

    # upstream chamber: radial lines = bore core + annulus + chamber
    for xs in (xa["up1"], xa["up2"]):
        rect(xs, ra["core"]); rect(xs, ra["ann"]); rect(xs, ra["ch_up"])
    # bore and tap-up strip
    rect(xa["bore"], ra["core"]); rect(xa["bore"], ra["ann"])
    if edge != "round":
        rect(xa["tapu"], ra["ann"])
    xs = xa["tapu"]
    if edge != "round":
        # core under the tap strip, and the entrance block (chamfer): left edge x = 0 (r 0..H), right edge x = E
        # (r 0..RO), top = chamfer line from (0, H) to (E, RO)
        rect(xs, ra["core"])
        if edge == "chamfer":
            xe_ = xa["ent"]
            u = [(x - xe_[0]) / (xe_[-1] - xe_[0]) for x in xe_]
            blocks.append(([(x, 0.0) for x in xe_], [(E * t, H - E * math.tan(ang) * t) for t in u],
                           [(0.0, r) for r in ra["core"]], [(E, r) for r in ra["hole"]]))
    else:
        # Round: the arc leaves (0, HC) vertically (smooth with the front face), so no block corner may sit there.
        # Block corners are at M instead: annulus block (its right edge = front face + arc pi..1.25pi),
        # core block (x -T..XM) and entrance block (top = arc 1.25pi..1.5pi). Corner angles at M: 45 / 90 / 45 deg.
        n = len(xs) - 1
        bot = fixed(-T, XM, n, h0)                                    # r = H line, fine towards M
        arc_len, face_len = E * math.pi / 4, RB - HC
        path = []
        for r in ra["ann"]:
            sl = (r - H) / (RB - H) * (arc_len + face_len)
            if sl <= arc_len:
                th = 1.25 * math.pi - sl / E
                path.append((E + E * math.cos(th), HC + E * math.sin(th)))
            else:
                path.append((0.0, HC + sl - arc_len))
        path[0], path[-1] = (XM, H), (0.0, RB)
        blocks.append(([(x, H) for x in bot], [(x, RB) for x in xs], [(-T, r) for r in ra["ann"]], path))
        blocks.append(([(x, 0.0) for x in bot], [(x, H) for x in bot], [(-T, r) for r in ra["core"]],
                       [(XM, r) for r in ra["core"]]))
        xe_ = xa["ent"]
        u = [(x - xe_[0]) / (xe_[-1] - xe_[0]) for x in xe_]
        top = [(E + E * math.cos((1.25 + 0.25 * t) * math.pi), HC + E * math.sin((1.25 + 0.25 * t) * math.pi)) for t in u]
        top[0], top[-1] = (XM, H), (E, RO)
        blocks.append(([(x, 0.0) for x in xe_], top, [(XM, r) for r in ra["core"]], [(E, r) for r in ra["hole"]]))
    rect(xa["hole"], ra["hole"])
    # downstream chamber
    for xs in (xa["dn1"], xa["dn2"]):
        rect(xs, ra["hole"]); rect(xs, ra["dn_a"]); rect(xs, ra["dn_t"]); rect(xs, ra["dn_c"])
    return blocks


def tfi(B, Tp, Lf, Rt):
    ni, nj = len(B) - 1, len(Lf) - 1
    P00, P10, P01, P11 = B[0], B[-1], Tp[0], Tp[-1]
    du = [math.dist(B[i], B[0]) for i in range(ni + 1)]
    dv = [math.dist(Lf[j], Lf[0]) for j in range(nj + 1)]
    pts = {}
    for j in range(nj + 1):
        v = dv[j] / dv[-1]
        for i in range(ni + 1):
            u = du[i] / du[-1]
            p = []
            for k in range(2):
                p.append((1 - u) * Lf[j][k] + u * Rt[j][k] + (1 - v) * B[i][k] + v * Tp[i][k]
                         - ((1 - u) * (1 - v) * P00[k] + u * (1 - v) * P10[k] + (1 - u) * v * P01[k] + u * v * P11[k]))
            if j == 0:
                p = list(B[i])
            elif j == nj:
                p = list(Tp[i])
            if i == 0:
                p = list(Lf[j])
            elif i == ni:
                p = list(Rt[j])
            pts[i, j] = tuple(p)
    return ni, nj, pts


def assemble(blocks):
    key = lambda p: (round(p[0] * 1e7), round(p[1] * 1e7))   # noqa: E731  (0.1 nm in mm units)
    nodes, nidx, cells = [], {}, []

    def node(p):
        k = key(p)
        if k not in nidx:
            nidx[k] = len(nodes) + 1
            nodes.append(p)
        return nidx[k]

    for blk in blocks:
        ni, nj, pts = tfi(*blk)
        ids = {ij: node(p) for ij, p in pts.items()}
        for j in range(nj):
            for i in range(ni):
                cells.append((ids[i, j], ids[i + 1, j], ids[i + 1, j + 1], ids[i, j + 1]))   # counter-clockwise
    return nodes, cells


def classify(nodes, a, b, edge):
    (x1, y1), (x2, y2) = nodes[a - 1], nodes[b - 1]
    xm, ym, tol = 0.5 * (x1 + x2), 0.5 * (y1 + y2), 1e-6
    if ym < tol and abs(y1 - y2) < tol:
        return "axis"
    if abs(xm - X0) < tol:
        return "inlet"
    if abs(xm - X3) < tol:
        return "outlet"
    if abs(ym - RB) < tol and -T - tol < xm < 0.0:
        return "tap-up"
    if abs(xm - L_O) < tol and abs(x1 - x2) < tol and RB - tol < ym < RB + T + tol:
        return "tap-dn"
    if abs(xm - L_O) < tol and abs(x1 - x2) < tol and ym > RO:
        return "face-back"
    if -tol < xm < L_O - tol:
        return "wall-orifice"
    return "wall"


def write_msh(path, nodes, cells, edge):
    faces = {}
    for c, cell in enumerate(cells, start=1):
        for k in range(4):
            a, b = cell[k], cell[(k + 1) % 4]
            kk = (min(a, b), max(a, b))
            if kk in faces:
                faces[kk][3] = c
            else:
                faces[kk] = [a, b, c, 0]          # cell c is on the left of a -> b
    zones = {}
    for f in faces.values():
        if f[3]:
            (x1, _), (x2, _) = nodes[f[0] - 1], nodes[f[1] - 1]
            name = "interior"
            if abs(x1 - x2) < 1e-6:
                if abs(x1 - XP1) < 1e-6:
                    name = "plane_p1"
                elif abs(x1 - XP2) < 1e-6:
                    name = "plane_p2"
        else:
            name = classify(nodes, f[0], f[1], edge)
        zones.setdefault(name, []).append(f)
    spec = [("interior", 0x2, "interior"), ("plane_p1", 0x2, "interior"), ("plane_p2", 0x2, "interior"),
            ("wall", 0x3, "wall"), ("wall-orifice", 0x3, "wall"), ("face-back", 0x3, "wall"),
            ("tap-up", 0x3, "wall"), ("tap-dn", 0x3, "wall"),
            ("inlet", 0xa, "velocity-inlet"), ("outlet", 0x5, "pressure-outlet"), ("axis", 0x25, "axis")]
    missing = [n for n, _, _ in spec if n not in zones]
    extra = [n for n in zones if n not in [s[0] for s in spec]]
    if missing or extra:
        raise RuntimeError("zone problem: missing %s, extra %s" % (missing, extra))
    n_faces = sum(len(v) for v in zones.values())
    with open(path, "w") as fh:
        fh.write('(0 "WP1 chamber-bore-orifice-chamber, %s edge, x = axis, metres")\n(2 2)\n' % edge)
        fh.write("(10 (0 1 %x 0 2))\n(10 (1 1 %x 1 2)(\n" % (len(nodes), len(nodes)))
        fh.write("\n".join("%.12e %.12e" % (x / 1000.0, y / 1000.0) for x, y in nodes))
        fh.write("\n))\n(12 (0 1 %x 0))\n(12 (2 1 %x 1 3))\n" % (len(cells), len(cells)))
        fh.write("(13 (0 1 %x 0))\n" % n_faces)
        first = 1
        for zid, (name, bc, _) in enumerate(spec, start=3):
            fl = zones[name]
            last = first + len(fl) - 1
            fh.write("(13 (%x %x %x %x 2)(\n" % (zid, first, last, bc))
            fh.write("\n".join("%x %x %x %x" % tuple(f) for f in fl))
            fh.write("\n))\n")
            first = last + 1
        fh.write("(45 (2 fluid fluid)())\n")
        for zid, (name, _, ztype) in enumerate(spec, start=3):
            fh.write("(45 (%d %s %s)())\n" % (zid, ztype, name))
    return {k: len(v) for k, v in zones.items()}


def quality(nodes, cells):
    """Signed areas (all must be > 0), max aspect ratio, max deviation of cell angles from 90 deg."""
    amin, ar_max, dev_max = 1e30, 0.0, 0.0
    hmin, hmax = 1e30, 0.0
    for c in cells:
        p = [nodes[i - 1] for i in c]
        area = 0.5 * sum(p[k][0] * p[(k + 1) % 4][1] - p[(k + 1) % 4][0] * p[k][1] for k in range(4))
        amin = min(amin, area)
        L = [math.dist(p[k], p[(k + 1) % 4]) for k in range(4)]
        ar_max = max(ar_max, max(L) / min(L))
        hmin, hmax = min(hmin, min(L)), max(hmax, max(L))
        for k in range(4):
            a, b, cc = p[k - 1], p[k], p[(k + 1) % 4]
            v1 = (a[0] - b[0], a[1] - b[1]); v2 = (cc[0] - b[0], cc[1] - b[1])
            cosang = (v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2))
            dev_max = max(dev_max, abs(math.degrees(math.acos(max(-1.0, min(1.0, cosang)))) - 90.0))
    return dict(min_area_mm2=amin, max_aspect=ar_max, max_angle_dev_deg=dev_max, h_min_mm=hmin, h_max_mm=hmax)


def plot(path, nodes, cells, edge):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    polys = [[nodes[i - 1] for i in c] for c in cells]
    fig, axs = plt.subplots(3, 1, figsize=(12, 13))
    for ax, (xl, yl, title) in zip(axs, [((X0, X3), (0, RC), "full domain"), ((-3, 6), (0, 4), "orifice"),
                                          ((-0.15, 0.7), (0.8, 2.1), "inlet edge")]):
        ax.add_collection(PolyCollection(polys, facecolor="none", edgecolor="k", linewidth=0.15 if title == "full domain" else 0.3))
        ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect("equal" if title != "full domain" else "auto")
        ax.set_title("%s edge: %s (%d cells)" % (edge, title, len(cells)))
    fig.savefig(path, dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    a = sys.argv[1:]
    out = a[0]
    edge = a[a.index("--edge") + 1] if "--edge" in a else "sharp"
    level = float(a[a.index("--level") + 1]) if "--level" in a else 1.0
    ANG = float(a[a.index("--angle") + 1]) if "--angle" in a else 45.0
    if edge not in ("sharp", "chamfer", "round"):
        raise SystemExit("edge must be sharp, chamfer or round")
    blocks = build(edge, level)
    nodes, cells = assemble(blocks)
    fz = write_msh(out, nodes, cells, edge)
    info = dict(edge=edge, angle=ANG, level=level, cells=len(cells), nodes=len(nodes), faces=fz)
    info.update(quality(nodes, cells))
    if "--png" in a:
        plot(a[a.index("--png") + 1], nodes, cells, edge)
    print(json.dumps(info))
