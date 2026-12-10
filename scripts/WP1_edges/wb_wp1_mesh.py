# Ansys Meshing (Mechanical Python), sent from Workbench by wp1_wb.wbjn, which prepends
#   CASE = r"<case folder>"   EDGE = "<sharp|chamfer|round>"   LEVEL = <1.0>   SHOTS = True/False   ANG   DOWN
# DOWN = "pipe" (V5): downstream D4 pipe. Columns: DS tap strip (h0 cells), D1 graded h0 -> 0.2 mm, D2 uniform 0.2 mm,
#   D3 graded 0.2 -> 2.0 mm; rows CORE (0..RO) and DA (RO..RB) only.
# 2D axisymmetric WP1 surface (sc_wp1_geometry.py): every face is 4-sided -> mapped quads, edge sizings with
# number of divisions + geometric bias. All edges of one axial column (or radial row) get the same division count,
# so opposite sides of every face match. Sizes follow wp1_mesh.py / V0: first cell h0 = 0.008 mm (/ LEVEL) at the
# orifice faces, edges and taps, growth <= about 1.08.
# Writes <case>\mesh_info.json, <case>\wb_mesh.log and (SHOTS) <case>\img\mesh_*.png.
# plan() and group_of() are plain Python: python wb_wp1_mesh.py checks them against sc_wp1_geometry.faces().
import math

# geometry (mm): must match sc_wp1_geometry.py (checked by the __main__ test below)
RC, RB, RO = 20.0, 2.0, 1.0
L_O, E, T = 2.0, 0.4, 0.04
LP, RT = 1.0, 1.2
X0, XP1, XB, XB1, XB2 = -160.0, -150.0, -120.0, -113.0, -8.0
XD1, XP2, X3 = 22.0, 102.0, 202.0
RU, RD = 8.0, 9.0
HC = RO + E
TOL = 1e-4
try:
    ANG                                                         # set by wp1_wb.wbjn (job param chamfer_deg)
except NameError:
    ANG = 45.0
try:
    DOWN                                                        # set by wp1_wb.wbjn (job param downstream)
except NameError:
    DOWN = "chamber"


def hc(edge):
    return RO + E * math.tan(math.radians(ANG)) if edge == "chamfer" else HC


def edge_heights(edge):
    if edge == "sharp":
        return RO, 0.0
    if edge == "chamfer":
        return hc(edge), 0.0
    if edge == "borda":
        return RO, 0.0
    return HC - E * math.sin(math.pi / 4), E - E * math.cos(math.pi / 4)


def n_graded(L, hs, hb):
    """Divisions of a geometric grading from hs to hb over L."""
    q = (L - hs) / (L - hb)
    return max(2, int(round(1 + math.log(hb / hs) / math.log(q))))


def n_two_sided(L, h0, hmax, q):
    """Even division count: cells grow from h0 at both ends by q (capped at hmax) until they meet."""
    s, h, n = 0.0, h0, 0
    while s < L / 2.0:
        s += h
        n += 1
        h = min(h * q, hmax)
    return 2 * n


def plan(edge, level):
    """Groups: name -> (divisions, mode, first cell [mm], fine end). mode: uni | one | two. fine end: 'lo' / 'hi' (x or r)."""
    f = 1.0 / level
    h0, q = 0.008 * f, 1.0 + 0.08 * f
    H, XM = edge_heights(edge)
    xe = 0.0 if edge == "sharp" else LP if edge == "borda" else E
    g = {}
    g["U1"] = (max(1, int(round((XP1 - X0) / (1.0 * f)))), "uni", None, None)
    g["U2"] = (n_graded(XB - XP1, 0.02 * f, 1.0 * f), "one", 0.02 * f, "hi")
    g["B1"] = (n_graded(XB1 - XB, 0.02 * f, 0.4 * f), "one", 0.02 * f, "lo")
    g["B2"] = (int(round((XB2 - XB1) / (0.4 * f))), "uni", None, None)
    g["B3"] = (n_graded(-T - XB2, h0, 0.4 * f), "one", h0, "hi")
    g["S"] = (int(round(20 * level)) if edge == "round" else max(1, int(round(T / h0))), "uni", None, None)
    if edge == "borda":
        g["ENT"] = (n_two_sided(LP, h0, 0.05 * f, q), "two", h0, None)
    elif edge != "sharp":
        g["ENT"] = (n_two_sided(E - XM, h0, 0.05 * f, q), "two", h0, None)
    g["HOLE"] = (n_two_sided(L_O - xe, h0, 0.05 * f, q), "two", h0, None)
    if DOWN == "pipe":
        g["DS"] = (max(1, int(round(T / h0))), "uni", None, None)
        g["D1"] = (n_graded(XD1 - L_O - T, h0, 0.2 * f), "one", h0, "lo")
        g["D2"] = (int(round((XP2 - XD1) / (0.2 * f))), "uni", None, None)
        g["D3"] = (n_graded(X3 - XP2, 0.2 * f, 2.0 * f), "one", 0.2 * f, "lo")
    else:
        g["D1"] = (n_graded(XD1 - L_O, h0, 1.0 * f), "one", h0, "lo")
        g["D2"] = (int(round((XP2 - XD1) / (1.0 * f))), "uni", None, None)
        g["D3"] = (n_graded(X3 - XP2, 1.0 * f, 2.0 * f), "one", 1.0 * f, "lo")
    g["CORE"] = (n_graded(H, h0, 0.05 * f), "one", h0, "hi")
    if edge == "round":
        g["ANN1"] = (n_two_sided(HC - H, h0, 0.05 * f, q), "two", h0, None)
        g["ANN2"] = (n_two_sided(RB - HC, h0, 0.05 * f, q), "two", h0, None)
    elif edge == "borda":
        g["LIP"] = (n_two_sided(RT - RO, h0, 0.05 * f, q), "two", h0, None)
        g["PK"] = (n_two_sided(RB - RT, h0, 0.05 * f, q), "two", h0, None)
    else:
        g["ANN"] = (n_two_sided(RB - H, h0, 0.05 * f, q), "two", h0, None)
    g["CH1"] = (n_graded(RU - RB, 0.02 * f, 0.5 * f), "one", 0.02 * f, "lo")
    g["CH2"] = (int(round((RC - RU) / (0.5 * f))), "uni", None, None)
    g["DA"] = (n_two_sided(RB - RO, h0, 0.05 * f, q), "two", h0, None)
    g["DT"] = (max(1, int(round(T / h0))), "uni", None, None)
    g["DC1"] = (n_graded(RD - RB - T, h0, 0.5 * f), "one", h0, "lo")
    g["DC2"] = (int(round((RC - RD) / (0.5 * f))), "uni", None, None)
    return g


def group_of(p, q, edge):
    """Group name of the edge with end points p, q (mm)."""
    H, XM = edge_heights(edge)
    xe = 0.0 if edge == "sharp" else LP if edge == "borda" else E
    (x1, y1), (x2, y2) = p, q
    xa, xb, ya, yb = min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2)

    def near(a, b):
        return abs(a - b) < TOL

    if near(x1, x2):                                            # radial edge -> row
        rows = [("CORE", 0.0, H), ("CORE", 0.0, RO), ("CH1", RB, RU), ("CH2", RU, RC), ("DA", RO, RB),
                ("DT", RB, RB + T), ("DC1", RB + T, RD), ("DC2", RD, RC)]
        if edge == "round":
            rows += [("ANN1", H, HC), ("ANN2", HC, RB)]
        elif edge == "borda":
            rows += [("LIP", RO, RT), ("PK", RT, RB)]
        else:
            rows += [("ANN", H, RB)]
        for name, a, b in rows:
            if near(ya, a) and near(yb, b):
                return name
        return None
    if near(y1, y2):                                            # axial edge -> column
        cols = [("U1", X0, XP1), ("U2", XP1, XB), ("B1", XB, XB1), ("B2", XB1, XB2), ("B3", XB2, -T),
                ("HOLE", xe, L_O), ("D2", XD1, XP2), ("D3", XP2, X3)]
        cols += [("DS", L_O, L_O + T), ("D1", L_O + T, XD1)] if DOWN == "pipe" else [("D1", L_O, XD1)]
        if edge == "borda":
            cols.append(("ENT", 0.0, LP))
        elif edge != "sharp":
            cols.append(("ENT", 0.0 if edge == "chamfer" else XM, E))
        for name, a, b in cols:
            if near(xa, a) and near(xb, b):
                return name
        if near(xa, -T) and xb <= max(XM, 0.0) + TOL:
            return "S"
        return None
    ends = sorted([(round(x1, 3), round(y1, 3)), (round(x2, 3), round(y2, 3))])
    if edge == "round" and ends == sorted([(0.0, round(HC, 3)), (round(XM, 3), round(H, 3))]):
        return "ANN1"                                           # arc from the front face down to M
    return "ENT"                                                # chamfer line, or the arc from M to the orifice bore


def q_for(L, n, h0):
    lo, hi = 1.0 + 1e-12, 3.0
    for _ in range(200):
        r = 0.5 * (lo + hi)
        if h0 * (r ** n - 1) / (r - 1) < L:
            lo = r
        else:
            hi = r
    return 0.5 * (lo + hi)


def bias_of(L, n, mode, h0):
    """Workbench bias factor (largest / smallest cell) for an edge of length L."""
    if mode == "one":
        return q_for(L, n, h0) ** (n - 1)
    if mode == "two":
        return q_for(L / 2.0, n // 2, h0) ** (n // 2 - 1)
    return 1.0


try:
    ExtAPI                                                      # noqa: F821  (defined only in Mechanical)
    IN_MECH = True
except NameError:
    IN_MECH = False

if IN_MECH:
    import os
    LOGF = open(os.path.join(CASE, "wb_mesh.log"), "w")        # noqa: F821

    def log(m):
        LOGF.write(str(m) + "\n")
        LOGF.flush()

    try:
        G = plan(EDGE, LEVEL)                                   # noqa: F821
        model = ExtAPI.DataModel.Project.Model                  # noqa: F821
        mesh = model.Mesh
        body = ExtAPI.DataModel.GeoData.Assemblies[0].Parts[0].Bodies[0]  # noqa: F821
        mesh.PhysicsPreference = MeshPhysicsPreferenceType.CFD  # noqa: F821
        mesh.SolverPreference = MeshSolverPreferenceType.Fluent  # noqa: F821
        mesh.ElementOrder = ElementOrder.Linear                 # noqa: F821

        def sel(ids):
            s = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)  # noqa: F821
            s.Ids = ids
            return s

        fm = mesh.AddFaceMeshing()
        fm.Location = sel([fc.Id for fc in body.Faces])
        fm.Name = "Face Meshing - mapped quads (%d faces)" % len(list(body.Faces))
        log("faces %d edges %d" % (len(list(body.Faces)), len(list(body.Edges))))
        sets, missing = {}, []
        for e in body.Edges:
            a, b = e.StartVertex, e.EndVertex
            p, q = (a.X * 1000.0, a.Y * 1000.0), (b.X * 1000.0, b.Y * 1000.0)
            name = group_of(p, q, EDGE)                         # noqa: F821
            if name is None:
                missing.append((p, q))
                continue
            n, mode, h, fine = G[name]
            L = e.Length * 1000.0
            if mode == "uni":
                bias, btype = 1.0, "NoBias"
            elif mode == "two":
                bias, btype = bias_of(L, n, mode, h), "o_ooo_ooooo_ooo_o"
            else:
                # fine end at the low or high coordinate (x for columns, r for rows); compare with the start vertex
                k = 1 if name in ("CORE", "CH1", "DC1") else 0
                lo_start = p[k] < q[k]
                fine_start = lo_start if fine == "lo" else not lo_start
                bias = bias_of(L, n, mode, h)
                btype = "o_o_ooo_ooooo" if fine_start else "ooooo_ooo_o_o"
            key = (name, n, btype, round(bias, 3))
            sets.setdefault(key, []).append(e.Id)
        if missing:
            log("ERROR edges without a group: %s" % missing)
        for (name, n, btype, bias), ids in sorted(sets.items()):
            s = mesh.AddSizing()
            s.Location = sel(ids)
            s.Type = SizingType.NumberOfDivisions               # noqa: F821
            s.NumberOfDivisions = n
            s.Behavior = SizingBehavior.Hard                    # noqa: F821
            if btype != "NoBias":
                s.BiasType = getattr(BiasType, btype)           # noqa: F821
                s.BiasFactor = bias
            s.Name = "%s: %d div%s" % (name, n, "" if btype == "NoBias" else ", bias %.2f" % bias)
            log("sizing %-5s n=%4d %-18s bias=%8.3f edges=%d" % (name, n, btype, bias, len(ids)))

        mesh.GenerateMesh()
        info = {"edge": EDGE, "downstream": DOWN, "level": LEVEL, "nodes": mesh.Nodes, "cells": mesh.Elements}  # noqa: F821
        names = [n_ for n_ in dir(MeshMetricType) if not n_.startswith("_")]  # noqa: F821
        for metric in names:
            if metric.lower().replace("_", "") in ("orthogonalquality", "aspectratio", "skewness", "elementquality"):
                try:
                    mesh.MeshMetric = getattr(MeshMetricType, metric)  # noqa: F821
                    info[metric] = {"min": mesh.Minimum, "max": mesh.Maximum, "avg": mesh.Average}
                except Exception as ex:
                    log("metric %s failed: %s" % (metric, ex))
        log("mesh %s" % info)
        out = open(os.path.join(CASE, "mesh_info.json"), "w")  # noqa: F821
        out.write(repr(info).replace("'", '"').replace("True", "true").replace("False", "false") + "\n")
        out.close()

        if SHOTS:                                               # noqa: F821
            img = os.path.join(CASE, "img")                     # noqa: F821
            if not os.path.exists(img):
                os.makedirs(img)
            cam = ExtAPI.Graphics.Camera                        # noqa: F821
            st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()  # noqa: F821
            st.Resolution = GraphicsResolutionType.EnhancedResolution  # noqa: F821
            st.Background = GraphicsBackgroundType.White        # noqa: F821
            st.Width, st.Height = 1800, 900
            st.CurrentGraphicsDisplay = False

            def shot(name, cx, cy, height):
                cam.SetSpecificViewOrientation(ViewOrientationType.Front)  # noqa: F821
                if cx is None:
                    cam.SetFit()
                else:
                    cam.FocalPoint = Point([cx, cy, 0.0], "m")  # noqa: F821
                    cam.SceneHeight = Quantity(height, "m")     # noqa: F821
                ExtAPI.Graphics.ExportImage(os.path.join(img, name + ".png"), GraphicsImageExportFormat.PNG, st)  # noqa: F821
                log("image %s" % name)

            try:
                mesh.Activate()
                shot("mesh_full", None, None, None)
                shot("mesh_orifice", 0.001, 0.0012, 0.005)
                shot("mesh_edge", 0.0002, 0.0012, 0.001)
                shot("mesh_tap_dn", 0.002, 0.002, 0.0004)
                shot("mesh_step", -0.12, 0.002, 0.006)
            except Exception as ex:
                log("image export failed: %s" % ex)
    except Exception as ex:
        import traceback
        log("ERROR %s\n%s" % (ex, traceback.format_exc()))
    LOGF.close()

elif __name__ == "__main__":
    # Mac check: every face gets one column group on its axial sides and one row group on its radial sides,
    # opposite sides have the same division count, and the cell total.
    import importlib.util
    import os
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("geo", os.path.join(here, "sc_wp1_geometry.py"))
    geo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(geo)
    for k in ("RC", "RB", "RO", "L_O", "E", "T", "X0", "XP1", "XB", "XB1", "XB2", "XD1", "XP2", "X3", "RU", "RD", "LP", "RT"):
        assert abs(getattr(geo, k) - globals()[k]) < 1e-12, k
    level = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    for edge, ang, down in (("sharp", 45.0, "chamber"), ("chamfer", 45.0, "chamber"), ("chamfer", 60.0, "chamber"),
                            ("chamfer", 30.0, "chamber"), ("chamfer", 20.0, "chamber"), ("chamfer", 10.0, "chamber"),
                            ("chamfer", 7.5, "chamber"), ("chamfer", 5.0, "chamber"), ("round", 45.0, "chamber"),
                            ("borda", 45.0, "chamber"), ("sharp", 45.0, "pipe")):
        ANG = geo.ANG = ang
        DOWN = geo.DOWN = down
        G = plan(edge, level)
        cells = 0
        for fc in geo.faces(edge):
            names = [group_of(s[-2], s[-1], edge) for s in fc]
            assert None not in names, (edge, fc, names)
            n = [G[x][0] for x in names]
            assert n[0] == n[2] and n[1] == n[3], (edge, names, n)
            cells += n[0] * n[1]
        print("%-7s %4.1f deg %-7s cells %6d  " % (edge, ang, down, cells) + "  ".join("%s %d" % (k, v[0]) for k, v in G.items()))
