"""Write an unrolled CFD-Post session file (no Perl calls) for one case: python make_post3d.py S3_4"""
import sys
cid = sys.argv[1]
CASE = f"C:/cfdwork/ied_v2/05_solve/{cid}.cas.h5"
OUT = "C:/cfdwork/ied_v2/06_results/post3d"
OBJ = ["CONTOUR:P mid", "CONTOUR:V mid", "CONTOUR:P orifice wall", "PLANE:Mesh mid", "CONTOUR:V slices"]
front = "    Pivot Point = 0.03, 0.0, 0.0\n    Scale = 9\n    Pan = 0, 0\n    Rotation Quaternion = 0, 0, 0, 1\n"
iso = "    Pivot Point = 0.05, 0.0, 0.0\n    Scale = 5\n    Pan = 0, 0\n    Rotation Quaternion = -0.2, 0.35, 0.08, 0.91\n"
SHOTS = [("p_mid", ["CONTOUR:P mid"], front), ("v_mid", ["CONTOUR:V mid"], front), ("mesh_mid", ["PLANE:Mesh mid"], front),
         ("iso_slices", ["CONTOUR:V slices", "CONTOUR:P mid"], iso), ("iso_wall", ["CONTOUR:P orifice wall", "CONTOUR:V mid"], iso)]
s = f"""COMMAND FILE:
  CFX Post Version = 26.1
END
> load filename={CASE}

PLANE: Mid plane
  Domain List = /DOMAIN GROUP:All Domains
  Option = XY Plane
  Z = 0 [m]
  Visibility = Off
END
CONTOUR: P mid
  Domain List = /DOMAIN GROUP:All Domains
  Location List = /PLANE:Mid plane
  Colour Variable = Pressure
  Number of Contours = 41
  Visibility = Off
END
CONTOUR: V mid
  Domain List = /DOMAIN GROUP:All Domains
  Location List = /PLANE:Mid plane
  Colour Variable = Velocity
  Number of Contours = 41
  Visibility = Off
END
CONTOUR: P orifice wall
  Domain List = /DOMAIN GROUP:All Domains
  Location List = wall-orifice
  Colour Variable = Pressure
  Number of Contours = 41
  Visibility = Off
END
PLANE: Mesh mid
  Domain List = /DOMAIN GROUP:All Domains
  Option = XY Plane
  Z = 0 [m]
  Draw Faces = Off
  Draw Lines = On
  Visibility = Off
END
"""
for i, x in enumerate((-0.05, 0.0125, 0.075, 0.2)):
    s += f"PLANE: Slice {i}\n  Domain List = /DOMAIN GROUP:All Domains\n  Option = YZ Plane\n  X = {x} [m]\n  Visibility = Off\nEND\n"
s += ("CONTOUR: V slices\n  Domain List = /DOMAIN GROUP:All Domains\n"
      "  Location List = /PLANE:Slice 0,/PLANE:Slice 1,/PLANE:Slice 2,/PLANE:Slice 3\n"
      "  Colour Variable = Velocity\n  Number of Contours = 41\n  Visibility = Off\nEND\n")
for name, on, cam in SHOTS:
    for o in OBJ:
        s += f"{o}\n  Visibility = {'On' if o in on else 'Off'}\nEND\n"
    s += f"VIEW:View 1\n  CAMERA:\n    Option = Pivot Point and Quaternion\n{cam}  END\nEND\n"
    s += (f"HARDCOPY:\n  Hardcopy Filename = {OUT}/{cid}_{name}.png\n  Hardcopy Format = png\n  Image Width = 1800\n"
          f"  Image Height = 1000\n  White Background = On\n  Antialiasing = On\n  Use Screen Size = Off\nEND\n>print\n")
pr = {"S3_4": (-120, 200), "S1_9": (-300, 450), "S4_1": (-60, 130)}.get(cid, (-300, 450))
s = s.replace("PMIN", str(pr[0])).replace("PMAX", str(pr[1]))
open(f"C:/cfdwork/ied_v2/scripts/post3d_{cid}.cse", "w", encoding="ascii").write(s)
print("written", cid)
