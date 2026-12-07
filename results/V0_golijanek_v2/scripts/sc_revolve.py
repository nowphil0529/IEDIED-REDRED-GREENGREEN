# Python Script, API Version = V261
# Build a 270-degree revolved (cut-away) 3D picture model of the fluid domain from the 2D surface.
# Only for pictures; the CFD itself uses the 2D axisymmetric surface.
import os
W = r"C:\cfdwork\ied_v2"
LOG = W + r"\logs\sc_revolve.log"
G = W + r"\02_geometry"


def log(m):
    f = open(LOG, "a")
    f.write(str(m) + "\n")
    f.close()


if os.path.exists(LOG):
    os.remove(LOG)
try:
    DocumentOpen.Execute(G + r"\orifice_2d.scdocx")
    body = GetRootPart().Bodies[0]
    faces = list(body.Faces)
    axis = Line.Create(Point.Origin, Direction.DirX)
    opts = RevolveFaceOptions()
    try:
        opts.ExtrudeType = ExtrudeType.ForceIndependent
    except Exception as ex:
        log("opts: %s" % ex)
    res = RevolveFaces.Execute(Selection.Create(faces), axis, DEG(270), opts)
    log("revolve ok: %s" % res.Success)
    log("bodies now %d" % GetRootPart().Bodies.Count)
    DocumentSave.Execute(G + r"\orifice_3d_cut.scdocx")
    log("saved")
except Exception as ex:
    log("ERROR: %s" % ex)
