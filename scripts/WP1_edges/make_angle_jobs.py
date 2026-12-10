"""Write the chamfer-angle sweep job files: chamfer half angle 5, 7.5, 10, 20, 30, 60 deg (depth 0.4 mm fixed) x oil temperatures.

Usage: python make_angle_jobs.py [--out DIR] [--temps 0,20,40] [--check-temp 40 [--check-levels 0.7,1.4]] [--only-check] [--pin 5=NAME,7.5=NAME,10=NAME] [--angles 20]
  -> jobs_src/WP1_chamfer_angle/E<NN>_chamfer<deg>deg_T<TT>.json   (mesh level 1.0, same as WP1)
  -> only with --check-temp: E<NN>_chamfer<deg>deg_T<TT>_L07.json / _L14.json (mesh levels 0.7 coarser, 1.4 finer: grid check).
     Rule: use the coarsest level whose F differs from the next finer level by 1 % or less. --only-check writes just these.
Same oil, flow rate, mesh level and ANSYS version rule as make_jobs.py (one F(T) curve = one ANSYS version).
--pin puts "workers": [NAME] into needs (the worker only claims jobs that list it; needs system/worker.ps1 support).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_jobs as mj

ANGLES = {5.0: ("E05", "5"), 7.5: ("E07", "7p5"), 10.0: ("E10", "10"), 20.0: ("E20", "20"),
          30.0: ("E30", "30"), 60.0: ("E60", "60")}   # 70, 80 deg: HC = RO + E*tan > RB (2 mm), the geometry does not fit
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "jobs_src", "WP1_chamfer_angle")


def angle_job(deg, T, pin=None, level=1.0):
    j = mj.job("chamfer", T)
    grp, tag = ANGLES[deg]
    rho, mu, nu = mj.oil(T)
    j["id"] = "%s_chamfer%sdeg_T%02d%s" % (grp, tag, T, "" if level == 1.0 else "_L%02d" % round(level * 10))
    j["params"]["level"] = level
    if level != 1.0:
        j["needs"]["est_minutes"] = 60
        j["needs"]["timeout_minutes"] = 240
        j["priority"] = 3
    j["group"] = grp if level == 1.0 else j["id"]      # grid check jobs: own group, so their failures never pause the angle
    j["params"]["chamfer_deg"] = deg
    j["params"]["note"] = "챔퍼 한쪽 %g°(깊이 0.4 mm), %d °C (ν %.2f mm²/s), 유량 39.1 mL/s 고정" % (deg, T, nu)
    if pin:
        j["needs"]["workers"] = [pin]
    return j


if __name__ == "__main__":
    a = sys.argv[1:]
    temps = [int(x) for x in a[a.index("--temps") + 1].split(",")] if "--temps" in a else [0, 20, 40]
    check_temp = int(a[a.index("--check-temp") + 1]) if "--check-temp" in a else None
    check_levels = [float(x) for x in a[a.index("--check-levels") + 1].split(",")] if "--check-levels" in a else [0.7, 1.4]
    if "--out" in a:
        OUT = a[a.index("--out") + 1]
    pins = {}
    if "--pin" in a:
        for kv in a[a.index("--pin") + 1].split(","):
            k, v = kv.split("=")
            pins[float(k)] = v
    os.makedirs(OUT, exist_ok=True)
    only = [float(x) for x in a[a.index("--angles") + 1].split(",")] if "--angles" in a else list(ANGLES)
    for deg in [d for d in ANGLES if d in only]:
        for T in ([] if "--only-check" in a else temps):
            j = angle_job(deg, T, pins.get(deg))
            with open(os.path.join(OUT, j["id"] + ".json"), "w", encoding="utf-8") as fh:
                json.dump(j, fh, ensure_ascii=False, indent=4)
            print(j["id"], j["params"]["rho"], j["params"]["mu"], j["params"]["chamfer_deg"], j["needs"].get("workers", "-"))
        if check_temp is None:
            continue
        for lv in check_levels:
            j = angle_job(deg, check_temp, pins.get(deg), lv)
            with open(os.path.join(OUT, j["id"] + ".json"), "w", encoding="utf-8") as fh:
                json.dump(j, fh, ensure_ascii=False, indent=4)
            print(j["id"], "level", j["params"]["level"], j["needs"].get("workers", "-"))
