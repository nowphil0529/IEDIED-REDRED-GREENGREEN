# Python Script, API Version = V261
# Probe SpaceClaim view API names (log only).
LOG = r"C:\cfdwork\ied_v2\logs\sc_probe.log"
f = open(LOG, "w")
for name, obj in (("ViewHelper", ViewHelper), ("Window", Window)):
    f.write("%s: %s\n" % (name, [m for m in dir(obj) if not m.startswith("_")]))
try:
    w = Window.ActiveWindow
    f.write("ActiveWindow: %s\n" % [m for m in dir(w) if not m.startswith("_")])
    f.write("Projection: %s\n" % w.Projection)
except Exception as ex:
    f.write("aw err %s\n" % ex)
for nm in ("Graphics", "ColorHelper", "SetColor", "Layers", "Frame", "Matrix"):
    try:
        f.write("%s: %s\n" % (nm, [m for m in dir(eval(nm)) if not m.startswith("_")][:80]))
    except Exception as ex:
        f.write("%s err %s\n" % (nm, ex))
f.write("done\n")
f.close()
