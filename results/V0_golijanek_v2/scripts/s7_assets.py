"""Collect report images into 07_report/img (resized PNG/JPEG so the page stays small)."""
import glob
import os
import shutil

from PIL import Image

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(W, "07_report", "img")
os.makedirs(IMG, exist_ok=True)


def put(src, name, width=1600, crop=None, quality=85):
    if not os.path.exists(src):
        print("missing", src)
        return
    im = Image.open(src).convert("RGB")
    if crop:
        im = im.crop(crop)
    if im.width > width:
        im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    out = os.path.join(IMG, name)
    if name.endswith(".jpg"):
        im.save(out, quality=quality, optimize=True)
    else:
        im.save(out, optimize=True)
    print("ok", name, im.size, os.path.getsize(out) // 1024, "KB")


SH = os.path.join(W, "shots")
GA = (380, 262, 2565, 1265)          # SpaceClaim graphics area in a 2584x1380 window capture
put(os.path.join(SH, "sc_geo_2d_full.png"), "sc_window_2d.jpg", 1400)
put(os.path.join(SH, "sc_geo_2d_zoom.png"), "sc_2d_zoom.jpg", 1400, GA)
put(os.path.join(SH, "sc_geo_3d_full.png"), "sc_3d_full.jpg", 1400, GA)
put(os.path.join(SH, "sc_geo_3d_zoom.png"), "sc_3d_zoom.jpg", 1400, GA)
for f in ("fig2_named_selections.png", "fig2_domain_scale.png", "fig2_paper_vs_model.png"):
    put(os.path.join(W, "02_geometry", f), f, 1500)
for f in ("fig0_C_Re.png", "fig0_Q_dp.png", "fig0_uncertainty.png", "fig0_collapse.png"):
    put(os.path.join(W, "00_paper", f), f, 1400)
for f in ("fig1_entrance.png", "fig1_inlet_profile.png"):
    put(os.path.join(W, "01_handcalc", f), f, 1400)
for tag in ("coarse", "medium", "fine"):
    for v in ("full", "orifice", "orifice_close", "edge", "tap", "upstream_far", "downstream"):
        put(os.path.join(W, "03_mesh", f"{tag}_{v}.png"), f"mesh_{tag}_{v}.jpg", 1200, (0, 100, 1800, 900) if v != "full" else None)
for f in glob.glob(os.path.join(W, "06_results", "fig6_*.png")):
    put(f, os.path.basename(f), 1500)
WB = (0, 0, 1296, 690)                # Workbench / Meshing are not DPI-aware: content sits in the top-left
put(os.path.join(SH, "wb_project.png"), "wb_project.jpg", 1296, (0, 0, 800, 480))
put(os.path.join(SH, "wbm_mesh_sizing_bore.png"), "wbm_mesh_sizing_bore.jpg", 1296, WB)
put(os.path.join(SH, "wbm_mesh_overview.png"), "wbm_mesh_overview.jpg", 1296, WB)
put(os.path.join(SH, "wbm_mesh_named_selection.png"), "wbm_mesh_named_selection.jpg", 1296, WB)
put(os.path.join(SH, "run", "run_024.png"), "fluent_gui.jpg", 1400)
for f in glob.glob(os.path.join(W, "06_results", "fig7_*.png")) + glob.glob(os.path.join(W, "06_results", "fig9_*.png")):
    put(f, os.path.basename(f), 1500)
for f in glob.glob(os.path.join(W, "06_results", "post3d", "*.png")):
    put(f, "post_" + os.path.basename(f).replace(".png", ".jpg"), 1400)
