# Python Script, API Version = V261
# SpaceClaim GUI view setter for screenshots. Request "<doc>|<view>|<groups>" read from logs\sc_view_req.txt
#   doc   : scdocx base name in 02_geometry (e.g. pic_zoom_2d)
#   view  : front | iso
#   groups: optional comma list of named selections to highlight (selected = highlighted)
import os
W = r"C:\cfdwork\ied_v2"
LOG = W + r"\logs\sc_shot.log"
G = W + r"\02_geometry"
doc, view, grp = (open(W + r"\logs\sc_view_req.txt").read().strip().split("|") + ["", ""])[:3]


def log(m):
    f = open(LOG, "a")
    f.write(str(m) + "\n")
    f.close()


log("---- %s %s %s" % (doc, view, grp))
try:
    DocumentOpen.Execute(G + "\\" + doc + ".scdocx")
    ViewHelper.SetViewMode(InteractionMode.Solid, None)
    names = list(ViewHelper.ViewNames)    # Korean UI: [iso, trimetric, top, bottom, left, right, front, back]
    ViewHelper.ActivateNamedView(names[0] if view == "iso" else names[6])
    Window.ActiveWindow.ZoomExtents()
    if grp:
        ents = []
        for g in Window.ActiveWindow.Groups:
            if g.Name in grp.split(","):
                ents += list(g.Members)
        Selection.Create(ents).SetActive()
        log("highlighted %d" % len(ents))
    log("ready")
except Exception as ex:
    log("ERROR: %s" % ex)
