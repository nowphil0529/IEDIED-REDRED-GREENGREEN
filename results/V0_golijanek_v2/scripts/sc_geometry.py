# Python Script, API Version = V261
# SpaceClaim 2026 R1 - ied_v2 geometry.
#  (1) 2D axisymmetric fluid surface for Workbench (x = axis/flow, y = radius, y = 0 is the axis), mm.
#      9 rectangles so that every face can take a mapped (quad) mesh:
#        upstream core / annulus, each split at x = -0.5 mm (tap strip), bore,
#        downstream core / annulus, each split at x = 25.5 mm (tap strip).
#      Named selections (edges): inlet, outlet, axis, wall, wall-orifice, tap-up, tap-dn.
#  (2) Picture exports of the sketch and the named selections (GUI mode only).
import os
W = r"C:\cfdwork\ied_v2"
LOG = W + r"\logs\sc_geometry.log"
REQ = W + r"\logs\sc_geo_req.txt"          # optional: "<downstream length mm>,<output name>"
XO_MM, NAME = 1025.0, "orifice_2d"
if os.path.exists(REQ):
    a, b = open(REQ).read().strip().split(",")
    XO_MM, NAME = 25.0 + float(a), b.strip()
OUT = W + "\\02_geometry\\" + NAME + ".scdocx"
XI, XF1, XF2, XO = -1500.0, 0.0, 25.0, XO_MM
TU, TD = -0.5, 25.5          # tap strip ends
RO, R = 12.5, 25.0


def log(m):
    f = open(LOG, "a")
    f.write(str(m) + "\n")
    f.close()


def P(x, y):
    return Point.Create(MM(x), MM(y), MM(0))


def line(a, b):
    SketchLine.Create(P(*a), P(*b))


if os.path.exists(LOG):
    os.remove(LOG)
try:
    ClearAll()
    ViewHelper.SetSketchPlane(Plane.PlaneXY)
    # outer boundary (stepped outline)
    pts = [(XI, 0), (XO, 0), (XO, R), (XF2, R), (XF2, RO), (XF1, RO), (XF1, R), (XI, R)]
    for i in range(len(pts)):
        line(pts[i], pts[(i + 1) % len(pts)])
    # split lines -> 9 rectangles
    line((XF1, 0), (XF1, RO))          # bore inlet plane
    line((XF2, 0), (XF2, RO))          # bore outlet plane
    line((XI, RO), (XF1, RO))          # upstream core | annulus
    line((XF2, RO), (XO, RO))          # downstream core | annulus
    line((TU, 0), (TU, R))             # upstream tap strip
    line((TD, 0), (TD, R))             # downstream tap strip
    ViewHelper.SetViewMode(InteractionMode.Solid, None)
    bodies = GetRootPart().Bodies
    faces, edges = [], []
    for b in bodies:
        faces += list(b.Faces)
        edges += list(b.Edges)
    log("bodies %d faces %d edges %d" % (bodies.Count, len(faces), len(edges)))

    def ends(e):
        s = e.Shape
        a, b = s.StartPoint, s.EndPoint
        return (a.X * 1000, a.Y * 1000), (b.X * 1000, b.Y * 1000)

    groups = {"inlet": [], "outlet": [], "axis": [], "wall": [], "wall-orifice": [], "tap-up": [], "tap-dn": []}
    tol = 1e-6
    for e in edges:
        (x1, y1), (x2, y2) = ends(e)
        xm, ym = (x1 + x2) / 2, (y1 + y2) / 2
        vertical = abs(x1 - x2) < tol
        if vertical and abs(xm - XI) < tol:
            groups["inlet"].append(e)
        elif vertical and abs(xm - XO) < tol:
            groups["outlet"].append(e)
        elif not vertical and abs(ym) < tol:
            groups["axis"].append(e)
        elif not vertical and abs(ym - R) < tol:
            if TU - tol < xm < XF1 + tol:
                groups["tap-up"].append(e)
            elif XF2 - tol < xm < TD + tol:
                groups["tap-dn"].append(e)
            else:
                groups["wall"].append(e)
        elif vertical and ym > RO + tol and (abs(xm - XF1) < tol or abs(xm - XF2) < tol):
            groups["wall-orifice"].append(e)
        elif not vertical and abs(ym - RO) < tol and XF1 - tol < xm < XF2 + tol:
            groups["wall-orifice"].append(e)
    for k, v in groups.items():
        log("%s: %d edges" % (k, len(v)))
        Selection.Create(v).CreateAGroup(k)
    RenameObject.Execute(Selection.Create(list(bodies)), "fluid")
    DocumentSave.Execute(OUT)
    log("saved " + OUT)
except Exception as ex:
    log("ERROR: %s" % ex)

