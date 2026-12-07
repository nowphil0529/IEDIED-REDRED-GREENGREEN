# Python Script, API Version = V261
# SpaceClaim GUI session: open the 2D geometry, build a 3D revolved copy, export pictures of both.
# Run in GUI mode (not headless) so the graphics window can be exported.
import os
W = r"C:\cfdwork\ied_v2"
LOG = W + r"\logs\sc_views.log"
G = W + r"\02_geometry"


def log(m):
    f = open(LOG, "a")
    f.write(str(m) + "\n")
    f.close()


def export(name):
    try:
        Window.ActiveWindow.Export(WindowExportFormat.Png, G + "\\" + name)
        log("exported " + name)
    except Exception as ex:
        log("export failed %s: %s" % (name, ex))


if os.path.exists(LOG):
    os.remove(LOG)
try:
    DocumentOpen.Execute(G + r"\orifice_2d.scdocx")
    log("opened 2D")
    ViewHelper.SetViewMode(InteractionMode.Solid, None)
    Selection.Clear()
    try:
        View.SetProjection(Frame.Create(Point.Origin, Direction.DirX, Direction.DirY), None)
    except Exception as ex:
        log("projection: %s" % ex)
    ViewHelper.ZoomToEntity()
    export("sc_2d_full.png")
    log("done")
except Exception as ex:
    log("ERROR: %s" % ex)
