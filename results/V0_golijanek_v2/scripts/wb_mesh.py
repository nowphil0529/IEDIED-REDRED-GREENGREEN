# Ansys Meshing 2026 R1 (Mechanical Python), sent from Workbench. The journal prepends
#   LEVEL = <0.5 | 1.0 | 2.0>   and   TAG = "<name>"   and   SHOTS = True/False
# 2D axisymmetric orifice on 9 rectangular faces: mapped quads + biased edge sizings.
# LEVEL 1.0 = "medium": first cell 0.1 mm at the orifice faces, the sharp edges and the pipe wall.
import math
W = r"C:\cfdwork\ied_v2"
f = open(W + r"\logs\wb_mesh_%s.log" % TAG, "w")
XI, TU, XF1, XF2, TD, RO, R = -1.5, -0.0005, 0.0, 0.025, 0.0255, 0.0125, 0.025
try:
    XO = XO_M                     # optional, prepended by the journal (outlet x [m])
except NameError:
    XO = 1.025
N_DN = int(round(500 * (XO - 0.0255) / 0.9995))   # keep the same downstream cell growth for a longer domain
H0 = 1.0e-4 / LEVEL                 # first cell size [m]
N_STRIP = {0.5: 3, 1.0: 5, 2.0: 10}[LEVEL]
TOL = 1e-7


def q_for(L, n, h0):
    lo, hi = 1.0 + 1e-12, 2.0
    for _ in range(200):
        q = 0.5 * (lo + hi)
        if h0 * (q ** n - 1) / (q - 1) < L:
            lo = q
        else:
            hi = q
    return 0.5 * (lo + hi)


def one_sided(L, n):
    return q_for(L, n, H0) ** (n - 1)            # bias factor = largest / smallest cell


def two_sided(L, n):
    return q_for(L / 2.0, n // 2, H0) ** (n // 2 - 1)


def n_(base):
    return int(round(base * LEVEL))


try:
    model = ExtAPI.DataModel.Project.Model
    mesh = model.Mesh
    body = ExtAPI.DataModel.GeoData.Assemblies[0].Parts[0].Bodies[0]
    mesh.PhysicsPreference = MeshPhysicsPreferenceType.CFD
    mesh.SolverPreference = MeshSolverPreferenceType.Fluent
    mesh.ElementOrder = ElementOrder.Linear

    def sel(ids):
        s = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
        s.Ids = ids
        return s

    fm = mesh.AddFaceMeshing()
    fm.Location = sel([fc.Id for fc in body.Faces])
    fm.Name = "Face Meshing - mapped quads (9 faces)"
    groups = {}

    def add(label, e, n, bias, factor):
        groups.setdefault((label, n, bias, round(factor, 4)), []).append(e.Id)

    for e in body.Edges:
        a, b = e.StartVertex, e.EndVertex
        x1, y1, x2, y2 = a.X, a.Y, b.X, b.Y
        xm, ym = 0.5 * (x1 + x2), 0.5 * (y1 + y2)
        if abs(x1 - x2) < TOL:                                    # radial edge
            if ym < RO:                                           # core: fine toward r = RO (orifice edge height)
                fine_start = abs(y1 - RO) < TOL
                add("radial core 0-12.5 mm", e, n_(40), "o_o_ooo_ooooo" if fine_start else "ooooo_ooo_o_o", one_sided(RO, n_(40)))
            else:                                                 # annulus: fine at both ends (edge + pipe wall)
                add("radial annulus 12.5-25 mm", e, n_(40), "o_ooo_ooooo_ooo_o", two_sided(R - RO, n_(40)))
        else:                                                     # axial edge
            if xm < TU:                                           # upstream: fine toward the tap strip
                fine_start = abs(x1 - TU) < TOL
                add("upstream axial 1499.5 mm", e, n_(300), "o_o_ooo_ooooo" if fine_start else "ooooo_ooo_o_o", one_sided(TU - XI, n_(300)))
            elif xm < XF1:
                add("tap strip up 0.5 mm", e, N_STRIP, "NoBias", 1.0)
            elif xm < XF2:
                add("bore axial 25 mm", e, n_(50), "o_ooo_ooooo_ooo_o", two_sided(XF2 - XF1, n_(50)))
            elif xm < TD:
                add("tap strip down 0.5 mm", e, N_STRIP, "NoBias", 1.0)
            else:
                fine_start = abs(x1 - TD) < TOL
                add("downstream axial", e, n_(N_DN), "o_o_ooo_ooooo" if fine_start else "ooooo_ooo_o_o", one_sided(XO - TD, n_(N_DN)))

    for (label, n, bias, factor), ids in sorted(groups.items()):
        s = mesh.AddSizing()
        s.Location = sel(ids)
        s.Type = SizingType.NumberOfDivisions
        s.NumberOfDivisions = n
        s.Behavior = SizingBehavior.Hard
        if bias != "NoBias":
            s.BiasType = getattr(BiasType, bias)
            s.BiasFactor = factor
        s.Name = "%s: %d div" % (label, n) + ("" if bias == "NoBias" else ", bias %.1f" % factor)
        f.write("sizing %-28s n=%4d bias=%-18s factor=%9.3f edges=%d\n" % (label, n, bias, factor, len(ids)))

    mesh.GenerateMesh()
    f.write("nodes %s elements %s\n" % (mesh.Nodes, mesh.Elements))
    names = [n for n in dir(MeshMetricType) if not n.startswith("_")]
    f.write("metric names: %s\n" % names)
    for metric in [n for n in names if n.lower().replace("_", "") in ("orthogonalquality", "aspectratio", "skewness", "elementquality")]:
        try:
            mesh.MeshMetric = getattr(MeshMetricType, metric)
            f.write("%s min %s max %s avg %s\n" % (metric, mesh.Minimum, mesh.Maximum, mesh.Average))
        except Exception as ex:
            f.write("%s failed: %s\n" % (metric, ex))

    if SHOTS:
        cam = ExtAPI.Graphics.Camera
        st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
        st.Resolution = GraphicsResolutionType.EnhancedResolution
        st.Background = GraphicsBackgroundType.White
        st.Width = 1800
        st.Height = 900
        st.CurrentGraphicsDisplay = False

        def shot(name, cx, cy, height):
            cam.SetSpecificViewOrientation(ViewOrientationType.Front)
            cam.FocalPoint = Point([cx, cy, 0.0], "m")
            cam.SceneHeight = Quantity(height, "m")
            ExtAPI.Graphics.ExportImage(W + "\\03_mesh\\" + name + ".png", GraphicsImageExportFormat.PNG, st)
            f.write("image %s\n" % name)

        mesh.Activate()
        try:
            cam.SetFit()
            ExtAPI.Graphics.ExportImage(W + r"\03_mesh\mesh_full.png", GraphicsImageExportFormat.PNG, st)
            f.write("image mesh_full\n")
            shot("mesh_orifice", 0.0125, 0.0125, 0.045)
            shot("mesh_edge", 0.0, 0.0125, 0.004)
            shot("mesh_tap", 0.0, 0.0245, 0.003)
            shot("mesh_upstream", -0.75, 0.0125, 0.04)
        except Exception as ex:
            f.write("image export failed: %s\n" % ex)
except Exception as ex:
    f.write("ERROR %s\n" % ex)
f.close()

