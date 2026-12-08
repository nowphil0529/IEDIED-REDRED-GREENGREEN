"""Write the WP1 job files: 3 edge shapes x 9 oil temperatures (0..40 C, 5 C steps), flow rate fixed.

Usage: python make_jobs.py            -> jobs_src/WP1_edges/D<NN>_<edge>_T<TT>.json (27 files)
Job ids follow docs/해석계획/ANSYS_해석계획.md: D01-D09 sharp, D10-D18 chamfer, D19-D27 round (0, 5, ..., 40 C).
Route: Workbench (run_wp1_job.ps1 -> wp1_wb.wbjn). Mesh pictures are kept for the 40 C job of each shape.
Oil (MIDTERM_SUMMARY 2.2, Castrol Fork Oil 10W):
  density   ASTM D1250 form, rho15 = 880 kg/m3, alpha15 = 7.1e-4 /C: rho = rho15 exp(-a dT (1 + 0.8 a dT))
  viscosity Walther (ASTM D341) through 40 C 15 mm2/s and 100 C 3.8 mm2/s: loglog(nu + 0.7) = A - B log T[K]
Flow rate: Q = 39.1 mL/s (piston 0.0344 m/s x annulus 1,135.9 mm2), the same for every case.
"""
import json
import math
import os

A_W, B_W = 8.688, 3.450
RHO15, ALPHA = 880.0, 7.1e-4
Q = 39.1e-6
D_BORE = 0.004
EDGES = ("sharp", "chamfer", "round")
TEMPS = range(0, 41, 5)
# one F(T) curve = one ANSYS version (docs/해석계획/ANSYS_해석계획.md 4절): all three shapes -> 2026 R1 (round moved from 2025 R2 on 12/8)
VERSION = {"sharp": "2026 R1", "chamfer": "2026 R1", "round": "2026 R1"}
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "jobs_src", "WP1_edges")


def oil(T):
    nu = 10 ** (10 ** (A_W - B_W * math.log10(T + 273.15))) - 0.7          # mm2/s
    dT = T - 15.0
    rho = RHO15 * math.exp(-ALPHA * dT * (1 + 0.8 * ALPHA * dT))
    return rho, nu * 1e-6 * rho, nu


def work_id(edge, T):
    return "D%02d" % (EDGES.index(edge) * 9 + T // 5 + 1)


def job(edge, T):
    rho, mu, nu = oil(T)
    re = (Q / (math.pi * D_BORE ** 2 / 4)) * D_BORE / (nu * 1e-6)
    return {
        "id": "%s_%s_T%02d" % (work_id(edge, T), edge, T),
        "group": work_id(edge, T),
        "priority": 2,
        "script": "scripts/WP1_edges/run_wp1_job.ps1",
        "params": {
            "edge": edge, "T_C": T, "rho": round(rho, 3), "mu": round(mu, 7), "Q": Q, "level": 1.0,
            "processors": 2, "max_iterations": 5000, "keep_images": T == 40,
            "note": "WP1 %s 입구, %d °C (ν %.2f mm²/s, Re_D %.0f), 유량 39.1 mL/s 고정" % (edge, T, nu, re)
        },
        "needs": {"ansys": True, "ansys_versions": [VERSION[edge]], "ram_gb": 6, "est_minutes": 30,
                  "timeout_minutes": 150},
        "outputs": ["result.json", "summary.csv", "notes.md", "iterations.csv", "residuals.csv", "axis.csv", "walls.csv"],
        "checks": [
            {"key": "status", "equals": "Done"},
            {"key": "mass_imbalance_pct", "min": -0.1, "max": 0.1},
            {"key": "dp_tap_Pa", "min": 1000},
            {"key": "Cd", "min": 0.3, "max": 1.2}
        ],
        "summary_keys": ["edge", "T_C", "Cd", "F_N", "Re_D", "minutes"],
        "max_retries": 2
    }


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for e in EDGES:
        for T in TEMPS:
            j = job(e, T)
            with open(os.path.join(OUT, j["id"] + ".json"), "w", encoding="utf-8") as fh:
                json.dump(j, fh, ensure_ascii=False, indent=4)
            print(j["id"], j["params"]["rho"], j["params"]["mu"], j["params"]["note"])
