"""V5 job files: WP1 sharp edge with the downstream chamber replaced by a D4 pipe (pipe - orifice - pipe, like
Golijanek / V0), oil 0..40 C in 5 C steps, flow rate 39.1 mL/s fixed. Plan: docs/해석계획/V5_하류관_계획.md.

Usage: python make_v5_jobs.py [--temps 0,20,40]  -> jobs_src/V5_pipe/V5_sharp_pipe_T<TT>.json
Same oil, flow rate, mesh level 1.0 and ANSYS version (2026 R1) as the sharp chamber cases D01-D09, so each V5 case
pairs with the D case of the same temperature (only the downstream differs). 0, 20, 40 C run first (priority 1).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_jobs as mj

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "jobs_src", "V5_pipe")


def v5_job(T):
    j = mj.job("sharp", T)
    rho, mu, nu = mj.oil(T)
    j["id"] = "V5_sharp_pipe_T%02d" % T
    j["group"] = "V5"
    j["priority"] = 1 if T in (0, 20, 40) else 2     # F0/F40 and the middle point first, the rest fill the curve
    j["params"]["downstream"] = "pipe"
    j["params"]["note"] = "V5 샤프, 하류 Ø4 관(관-판-관), %d °C (ν %.2f mm²/s), 유량 39.1 mL/s 고정. 짝: %s" % (
        T, nu, mj.work_id("sharp", T))
    j["summary_keys"] = ["edge", "downstream", "T_C", "Cd", "C", "F_N", "Re_D", "minutes"]
    return j


if __name__ == "__main__":
    a = sys.argv[1:]
    temps = [int(x) for x in a[a.index("--temps") + 1].split(",")] if "--temps" in a else list(mj.TEMPS)
    os.makedirs(OUT, exist_ok=True)
    for T in temps:
        j = v5_job(T)
        with open(os.path.join(OUT, j["id"] + ".json"), "w", encoding="utf-8") as fh:
            json.dump(j, fh, ensure_ascii=False, indent=4)
        print(j["id"], j["params"]["rho"], j["params"]["mu"], j["needs"]["ansys_versions"])
