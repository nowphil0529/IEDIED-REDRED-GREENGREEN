# Ansys Meshing (Mechanical Python): export mesh pictures at several zoom levels. Journal prepends TAG.
W = r"C:\cfdwork\ied_v2"
f = open(W + r"\logs\wb_mesh_shots_%s.log" % TAG, "w")
try:
    mesh = ExtAPI.DataModel.Project.Model.Mesh
    mesh.Activate()
    cam = ExtAPI.Graphics.Camera
    st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
    st.Resolution = GraphicsResolutionType.EnhancedResolution
    st.Background = GraphicsBackgroundType.White
    st.Width = 1800
    st.Height = 900
    st.CurrentGraphicsDisplay = False
    f.write("camera members: %s\n" % [m for m in dir(cam) if not m.startswith("_")])
    VIEWS = [  # name, focal x, focal y, scene width [m]
        ("full", -0.2375, 0.0125, 2.6),
        ("orifice", 0.0125, 0.0125, 0.11),
        ("orifice_close", 0.0125, 0.0125, 0.05),
        ("edge", 0.0, 0.0125, 0.006),
        ("tap", 0.0, 0.0235, 0.006),
        ("upstream_far", -1.45, 0.0125, 0.11),
        ("downstream", 0.20, 0.0125, 0.40),
    ]
    for name, cx, cy, wd in VIEWS:
        cam.SetSpecificViewOrientation(ViewOrientationType.Front)
        cam.FocalPoint = Point([cx, cy, 0.0], "m")
        cam.SceneWidth = Quantity(wd, "m")
        cam.SceneHeight = Quantity(wd / 2.0, "m")
        ExtAPI.Graphics.ExportImage(W + "\\03_mesh\\%s_%s.png" % (TAG, name), GraphicsImageExportFormat.PNG, st)
        f.write("image %s width %s height %s\n" % (name, cam.SceneWidth, cam.SceneHeight))
except Exception as ex:
    f.write("ERROR %s\n" % ex)
f.close()
