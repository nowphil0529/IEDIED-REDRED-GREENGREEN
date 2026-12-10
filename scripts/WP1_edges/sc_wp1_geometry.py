# Python Script, API Version = V261
# SpaceClaim (run from Workbench by wp1_wb.wbjn): WP1 2D axisymmetric fluid surface, one edge shape.
#   chamber D40 x 40 - bore D4 x 120 - orifice D2 x 2 - chamber D40 x 200 (mm), x = axis (flow), y = radius.
#   Orifice front face at x = 0. Edge: sharp | chamfer (45 deg, 0.4) | round (R 0.4) | borda (re-entrant tube:
#   the orifice tube D2/D2.4 sticks LP = 1 mm upstream; its lip is at x = 0, the plate front face at x = LP,
#   so the hole stays 2 mm long (L/d 1) and the back face, tap-up and tap-dn are where they are for the other edges).
# Downstream option (job param "downstream"): chamber (default, D40 x 200) | pipe (V5: D4 x 200 = 50D, same as the
#   bore, so the orifice sits between two D4 pipes like Golijanek / V0). Pipe: tap-dn is the corner tap on the pipe wall
#   right behind the plate (x = L_O .. L_O + T at r = RB), the mirror of tap-up.
# The surface is split into 4-sided faces so that every face takes a mapped (quad) mesh (wb_wp1_mesh.py).
# Named selections (edges): inlet, outlet, axis, wall, wall-orifice, face-back, tap-up, tap-dn, plane_p1, plane_p2.
# Input : <case>\sc_params.txt = "<edge>" ; case folder from C:\cfdwork\tmp\wp1_case.txt (written by run_wp1_job.ps1)
# Output: <case>\wp1_geom.scdocx, log <case>\sc_geometry.log
# The pure-geometry part (faces()) also runs in normal Python: python sc_wp1_geometry.py <edge> out.png (check plot).
import math

# ---- geometry (mm), same as wp1_mesh.py and the WP1 README (docs) ----
RC, RB, RO = 20.0, 2.0, 1.0
L_UP, L_B, L_O, L_DN = 40.0, 120.0, 2.0, 200.0
E = 0.4                     # chamfer depth / round radius
LP, RT = 1.0, 1.2            # borda: protrusion length, tube outer radius (wall 0.2 mm)
T = 0.04                    # tap strip length (tap-up on the bore wall, tap-dn on the back face)
X0, XB, X3 = -(L_UP + L_B), -L_B, L_O + L_DN
XP1, XP2 = X0 + 10.0, 102.0  # section planes for p1, p2 (interior edges)
# extra split positions (mm) so that each face can take a simple geometric grading (wb_wp1_mesh.py)
XB1, XB2 = XB + 7.0, -8.0    # bore: graded 0.02 -> 0.4 | uniform 0.4 | graded 0.4 -> h0
XD1 = L_O + 20.0             # downstream: graded h0 -> 1.0 | uniform 1.0 (to XP2) | graded 1.0 -> 2.0
RU = 8.0                     # upstream chamber: graded 0.02 -> 0.5 (RB..RU) | uniform 0.5
RD = 9.0                     # downstream chamber: graded h0 -> 0.5 (RB+T..RD) | uniform 0.5
HC = RO + E                  # edge start height on the front face (round; chamfer: see hc())
ANG = 45.0                   # chamfer half angle (deg) between the bore wall line and the chamfer face; depth E fixed
DOWN = "chamber"             # downstream: chamber | pipe


def hc(edge):
    """Edge start height on the front face: chamfer = RO + E tan(ANG), round = RO + E."""
    return RO + E * math.tan(math.radians(ANG)) if edge == "chamfer" else HC


def edge_heights(edge):
    """H = core / annulus split height in the bore, XM = x of the core block end (round: arc 45-degree point M)."""
    if edge == "sharp":
        return RO, 0.0
    if edge == "chamfer":
        return hc(edge), 0.0
    if edge == "borda":
        return RO, 0.0
    return HC - E * math.sin(math.pi / 4), E - E * math.cos(math.pi / 4)


def faces(edge):
    """List of faces; each face = 4 sides, side = ("L", p, q) line or ("A", centre, p, q) arc (counter-clockwise p->q)."""
    H, XM = edge_heights(edge)
    HC = hc(edge)
    rnd = edge == "round"
    out = []

    def rect(x0, x1, r0, r1):
        a, b, c, d = (x0, r0), (x1, r0), (x1, r1), (x0, r1)
        out.append([("L", a, b), ("L", b, c), ("L", c, d), ("L", d, a)])

    rows_b = [0.0, H, HC, RB] if rnd else [0.0, H, RT, RB] if edge == "borda" else [0.0, H, RB]  # bore rows
    for x0, x1 in ((X0, XP1), (XP1, XB)):                       # upstream chamber
        rr = rows_b + [RU, RC]
        for r0, r1 in zip(rr[:-1], rr[1:]):
            rect(x0, x1, r0, r1)
    for x0, x1 in ((XB, XB1), (XB1, XB2), (XB2, -T)):           # bore
        for r0, r1 in zip(rows_b[:-1], rows_b[1:]):
            rect(x0, x1, r0, r1)
    C = (E, HC)                                                 # round: arc centre
    M = (XM, H)
    if edge == "sharp":
        rect(-T, 0.0, 0.0, RO)
        rect(-T, 0.0, RO, RB)
        xe = 0.0
    elif edge == "borda":
        for r0, r1 in zip(rows_b[:-1], rows_b[1:]):             # strip in front of the lip
            rect(-T, 0.0, r0, r1)
        rect(0.0, LP, 0.0, RO)                                  # inside the protruding tube
        rect(0.0, LP, RT, RB)                                   # dead-end pocket around the tube
        xe = LP
    elif edge == "chamfer":
        rect(-T, 0.0, 0.0, HC)
        rect(-T, 0.0, HC, RB)
        out.append([("L", (0.0, 0.0), (E, 0.0)), ("L", (E, 0.0), (E, RO)), ("L", (E, RO), (0.0, HC)),
                    ("L", (0.0, HC), (0.0, 0.0))])
        xe = E
    else:
        rect(-T, XM, 0.0, H)                                    # core under the strip, up to M
        # lower annulus: bottom (-T,H)->M, arc M->(0,HC) (theta 1.25pi -> pi, clockwise), top (0,HC)->(-T,HC), left
        out.append([("L", (-T, H), M), ("A", C, (0.0, HC), M), ("L", (0.0, HC), (-T, HC)), ("L", (-T, HC), (-T, H))])
        rect(-T, 0.0, HC, RB)
        # entrance: axis (XM,0)->(E,0), right x = E, top arc (E,RO)->M (theta 1.5pi -> 1.25pi), left x = XM
        out.append([("L", (XM, 0.0), (E, 0.0)), ("L", (E, 0.0), (E, RO)), ("A", C, M, (E, RO)), ("L", M, (XM, 0.0))])
        xe = E
    rect(xe, L_O, 0.0, RO)                                      # orifice bore
    if DOWN == "pipe":                                          # downstream pipe D4: tap strip, then the pipe
        rows_d = [0.0, RO, RB]
        cols_d = ((L_O, L_O + T), (L_O + T, XD1), (XD1, XP2), (XP2, X3))
    else:                                                       # downstream chamber D40
        rows_d = [0.0, RO, RB, RB + T, RD, RC]
        cols_d = ((L_O, XD1), (XD1, XP2), (XP2, X3))
    for x0, x1 in cols_d:
        for r0, r1 in zip(rows_d[:-1], rows_d[1:]):
            rect(x0, x1, r0, r1)
    return out


def unique_sides(fl):
    """Each geometric side once (lines by rounded end points, arcs by end points)."""
    seen, out = set(), []
    for f in fl:
        for s in f:
            p, q = s[-2], s[-1]
            k = (s[0],) + tuple(sorted([(round(p[0], 6), round(p[1], 6)), (round(q[0], 6), round(q[1], 6))]))
            if k not in seen:
                seen.add(k)
                out.append(s)
    return out


def side_key(p, q):
    return tuple(sorted([(round(p[0], 4), round(p[1], 4)), (round(q[0], 4), round(q[1], 4))]))


def side_counts(fl):
    """Number of faces that share each side (1 = boundary, 2 = interior), keyed by end points."""
    c = {}
    for f in fl:
        for s in f:
            k = side_key(s[-2], s[-1])
            c[k] = c.get(k, 0) + 1
    return c


def classify(p, q, n_faces, edge):
    """Named selection of an edge from its end points (mm) and number of adjacent faces (same rules as wp1_mesh.py)."""
    (x1, y1), (x2, y2) = p, q
    xm, ym, tol = 0.5 * (x1 + x2), 0.5 * (y1 + y2), 1e-4
    vertical = abs(x1 - x2) < tol
    if n_faces > 1:
        if vertical and abs(xm - XP1) < tol:
            return "plane_p1"
        if vertical and abs(xm - XP2) < tol:
            return "plane_p2"
        return None
    if ym < tol and abs(y1 - y2) < tol:
        return "axis"
    if vertical and abs(xm - X0) < tol:
        return "inlet"
    if vertical and abs(xm - X3) < tol:
        return "outlet"
    if abs(y1 - RB) < tol and abs(y2 - RB) < tol and -T - tol < xm < 0.0:
        return "tap-up"
    if DOWN == "pipe" and abs(y1 - RB) < tol and abs(y2 - RB) < tol and L_O < xm < L_O + T:
        return "tap-dn"
    if DOWN != "pipe" and vertical and abs(xm - L_O) < tol and RB - tol < ym < RB + T + tol:
        return "tap-dn"
    if vertical and abs(xm - L_O) < tol and ym > RO:
        return "face-back"
    if -tol < xm < L_O - tol:
        return "wall-orifice"
    return "wall"


try:
    SketchLine                      # noqa: F821  (defined only inside SpaceClaim)
    IN_SC = True
except NameError:
    IN_SC = False

if IN_SC:
    import os
    import traceback
    CASE = open(r"C:\cfdwork\tmp\wp1_case.txt").read().strip()
    LOG = os.path.join(CASE, "sc_geometry.log")
    _tok = open(os.path.join(CASE, "sc_params.txt")).read().split()
    EDGE = _tok[0]
    if len(_tok) > 1:
        ANG = float(_tok[1])
    if len(_tok) > 2:
        DOWN = _tok[2]
    OUT = os.path.join(CASE, "wp1_geom.scdocx")

    def log(m):
        f = open(LOG, "a")
        f.write(str(m) + "\n")
        f.close()

    def P(p):
        return Point.Create(MM(p[0]), MM(p[1]), MM(0))  # noqa: F821

    try:
        log("edge %s, chamfer half angle %s, downstream %s" % (EDGE, ANG, DOWN))
        ClearAll()                                                      # noqa: F821
        ViewHelper.SetSketchPlane(Plane.PlaneXY)                        # noqa: F821
        fl = faces(EDGE)
        sides = unique_sides(fl)
        for s in sides:
            if s[0] == "L":
                SketchLine.Create(P(s[1]), P(s[2]))                     # noqa: F821
            else:
                # counter-clockwise from p to q around the centre
                SketchArc.CreateSweepArc(P(s[1]), P(s[2]), P(s[3]), False)  # noqa: F821
        log("sketched %d sides (%d arcs), expected faces %d" % (len(sides), sum(1 for s in sides if s[0] == "A"), len(fl)))
        ViewHelper.SetViewMode(InteractionMode.Solid, None)             # noqa: F821
        bodies = list(GetRootPart().Bodies)                             # noqa: F821
        nf = sum(b.Faces.Count for b in bodies)
        log("bodies %d faces %d (expected %d)" % (len(bodies), nf, len(fl)))
        counts = side_counts(fl)
        groups = {}
        arc_len = 0.0
        unknown = []
        for b in bodies:
            for e in b.Edges:
                a, c = e.Shape.StartPoint, e.Shape.EndPoint
                p, q = (a.X * 1000, a.Y * 1000), (c.X * 1000, c.Y * 1000)
                n = counts.get(side_key(p, q))
                if n is None:                       # an edge that is not a planned side: do not guess its zone
                    unknown.append((p, q))
                    continue
                if abs(p[0] - q[0]) > 1e-4 and abs(p[1] - q[1]) > 1e-4 and EDGE == "round":
                    arc_len += e.Shape.Length * 1000
                k = classify(p, q, n, EDGE)
                if k:
                    groups.setdefault(k, []).append(e)
        if unknown:
            raise RuntimeError("edges not in the plan (sketch was split differently): %s" % unknown)
        if EDGE == "round":
            log("round: arc length %.4f mm (expected %.4f)" % (arc_len, E * math.pi / 2))
        for k in sorted(groups):
            log("%s: %d edges" % (k, len(groups[k])))
            Selection.Create(groups[k]).CreateAGroup(k)                 # noqa: F821
        RenameObject.Execute(Selection.Create(bodies), "fluid")         # noqa: F821
        DocumentSave.Execute(OUT)                                       # noqa: F821
        log("saved %s" % OUT)
    except Exception:
        log("ERROR\n" + traceback.format_exc())

elif __name__ == "__main__":
    import sys
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    edge = sys.argv[1] if len(sys.argv) > 1 else "round"
    if len(sys.argv) > 3:
        ANG = float(sys.argv[3])
    if len(sys.argv) > 4:
        DOWN = sys.argv[4]
    fl = faces(edge)
    sides = unique_sides(fl)
    print(edge, "faces", len(fl), "sides", len(sides))
    fig, axs = plt.subplots(1, 2, figsize=(14, 5))
    for ax, lim in zip(axs, ((X0 - 5, X3 + 5, -1, RC + 1), (-0.3, 2.3, -0.05, 2.3))):  # args: edge out.png [ang] [down]
        for s in sides:
            if s[0] == "L":
                ax.plot([s[1][0], s[2][0]], [s[1][1], s[2][1]], "k-", lw=0.8)
            else:
                c, p, q = s[1], s[2], s[3]
                t0, t1 = math.atan2(p[1] - c[1], p[0] - c[0]), math.atan2(q[1] - c[1], q[0] - c[0])
                while t1 < t0:
                    t1 += 2 * math.pi
                ts = [t0 + (t1 - t0) * i / 40 for i in range(41)]
                ax.plot([c[0] + E * math.cos(t) for t in ts], [c[1] + E * math.sin(t) for t in ts], "r-", lw=1.2)
        ax.set_xlim(lim[0], lim[1])
        ax.set_ylim(lim[2], lim[3])
        ax.set_aspect("equal" if lim[1] - lim[0] < 10 else "auto")
    fig.savefig(sys.argv[2] if len(sys.argv) > 2 else "geom.png", dpi=110)
