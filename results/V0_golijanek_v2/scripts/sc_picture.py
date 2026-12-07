# Python Script, API Version = V261
# Picture-only geometry (NOT used for CFD): the same cross-section as orifice_2d.scdocx but cut to
# x = -50 ... 75 mm so that "zoom to extents" frames the orifice. Faces are coloured by role and the
# same named selections are created. Also saves 270-degree revolved cut-away 3D versions.
import os
from System.Drawing import Color
W = r"C:\cfdwork\ied_v2"
LOG = W + r"\logs\sc_picture.log"
G = W + r"\02_geometry"
RO, R, XF1, XF2, TU, TD = 12.5, 25.0, 0.0, 25.0, -0.5, 25.5


def log(m):
    f = open(LOG, "a")
    f.write(str(m) + "\n")
    f.close()


def P(x, y):
    return Point.Create(MM(x), MM(y), MM(0))


def line(a, b):
    SketchLine.Create(P(*a), P(*b))


def colour(ents, rgb):
    ColorHelper.SetColor(Selection.Create(ents), SetColorOptions(), Color.FromArgb(255, rgb[0], rgb[1], rgb[2]))


def build(XI, XO, name, revolve):
    ClearAll()
    ViewHelper.SetSketchPlane(Plane.PlaneXY)
    pts = [(XI, 0), (XO, 0), (XO, R), (XF2, R), (XF2, RO), (XF1, RO), (XF1, R), (XI, R)]
    for i in range(len(pts)):
        line(pts[i], pts[(i + 1) % len(pts)])
    for a, b in (((XF1, 0), (XF1, RO)), ((XF2, 0), (XF2, RO)), ((XI, RO), (XF1, RO)), ((XF2, RO), (XO, RO)),
                 ((TU, 0), (TU, R)), ((TD, 0), (TD, R))):
        line(a, b)
    ViewHelper.SetViewMode(InteractionMode.Solid, None)
    body = GetRootPart().Bodies[0]
    for fc in body.Faces:
        bb = fc.Shape.GetBoundingBox(Matrix.Identity)
        x0, x1, y1 = bb.MinCorner.X * 1000, bb.MaxCorner.X * 1000, bb.MaxCorner.Y * 1000
        if x0 > -0.01 and x1 < 25.01:
            rgb = (231, 76, 60)        # bore
        elif x1 - x0 < 0.6:
            rgb = (243, 156, 18)       # tap strips
        elif y1 < 12.6:
            rgb = (133, 193, 233)      # core
        else:
            rgb = (36, 113, 163)       # annulus
        colour([fc], rgb)
    groups = {"inlet": [], "outlet": [], "axis": [], "wall": [], "wall-orifice": [], "tap-up": [], "tap-dn": []}
    t = 1e-6
    for e in body.Edges:
        a, b = e.Shape.StartPoint, e.Shape.EndPoint
        x1, y1, x2, y2 = a.X * 1000, a.Y * 1000, b.X * 1000, b.Y * 1000
        xm, ym, vert = (x1 + x2) / 2, (y1 + y2) / 2, abs(x1 - x2) < t
        if vert and abs(xm - XI) < t:
            groups["inlet"].append(e)
        elif vert and abs(xm - XO) < t:
            groups["outlet"].append(e)
        elif not vert and abs(ym) < t:
            groups["axis"].append(e)
        elif not vert and abs(ym - R) < t:
            groups["tap-up" if TU - t < xm < XF1 + t else ("tap-dn" if XF2 - t < xm < TD + t else "wall")].append(e)
        elif (vert and ym > RO + t and (abs(xm - XF1) < t or abs(xm - XF2) < t)) or \
             (not vert and abs(ym - RO) < t and XF1 - t < xm < XF2 + t):
            groups["wall-orifice"].append(e)
    for k, v in groups.items():
        Selection.Create(v).CreateAGroup(k)
    RenameObject.Execute(Selection.Create([body]), "fluid")
    DocumentSave.Execute(G + "\\" + name + "_2d.scdocx")
    log("saved %s_2d" % name)
    if revolve:
        faces = list(GetRootPart().Bodies[0].Faces)
        RevolveFaces.Execute(Selection.Create(faces), Line.Create(Point.Origin, Direction.DirX), DEG(270), RevolveFaceOptions())
        DocumentSave.Execute(G + "\\" + name + "_3d.scdocx")
        log("saved %s_3d (bodies %d)" % (name, GetRootPart().Bodies.Count))


if os.path.exists(LOG):
    os.remove(LOG)
try:
    build(-50.0, 75.0, "pic_zoom", True)
    build(-1500.0, 1025.0, "pic_full", True)
    log("done")
except Exception as ex:
    log("ERROR: %s" % ex)
