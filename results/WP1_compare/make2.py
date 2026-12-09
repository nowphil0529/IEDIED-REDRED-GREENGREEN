import json, glob, os, csv, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

REPO = sys.argv[1]
OUT = os.path.dirname(os.path.abspath(__file__))
font_manager.fontManager.addfont("C:/Windows/Fonts/malgun.ttf")
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False
U_O = 39.1e-6 / 3.14159265e-6

EDGES = ["sharp", "chamfer", "round"]
KO = {"sharp": "샤프", "chamfer": "챔퍼 45°", "round": "라운드 R0.4"}
COL = {"sharp": "#2b6cb0", "chamfer": "#c05621", "round": "#2f855a"}
MK = {"sharp": "o", "chamfer": "s", "round": "^"}

rows = []
for d in sorted(glob.glob(os.path.join(REPO, "results", "D[0-9][0-9]_*_T*"))):
    name = os.path.basename(d)
    f = os.path.join(d, "result.json"); prov = False
    if not os.path.exists(f):
        cands = sorted(glob.glob(os.path.join(d, "failed_attempt_*", "result.json")))
        f = cands[0]; prov = True
    base = os.path.dirname(f)
    r = json.load(open(f, encoding="utf-8-sig"))
    p = json.load(open(os.path.join(REPO, "jobs_src", "WP1_edges", name + ".json"), encoding="utf-8-sig"))["params"]
    ax = list(csv.reader(open(os.path.join(base, "axis.csv"))))
    h = [c.strip() for c in ax[0]]; ix, iu = h.index("x-coordinate"), h.index("axial-velocity")
    pts = sorted((float(a[ix]), float(a[iu])) for a in ax[1:])
    xm, um = max(pts, key=lambda t: t[1])
    rows.append(dict(id=name[:3], name=name, edge=p["edge"], T=p["T_C"], rho=p["rho"], Reo=r["Re_ori"], ReD=r["Re_D"],
                     dp=r["dp_tap_Pa"], Cd=r["Cd"], F=r["F_N"], state=r["state"], iters=r["iterations"],
                     spread=r.get("dp_spread_last500_pct", 0), uout=r["u_out_min"], mass=r["mass_imbalance_pct"],
                     back=(r["dp_back_Pa"] / r["dp_tap_Pa"] - 1) * 100, ansys=r["ansys"], cells=r["cells"],
                     umax=um / U_O, xmax=xm * 1e3, prov=prov))
json.dump(rows, open(os.path.join(OUT, "rows.json"), "w"), indent=1, ensure_ascii=False)

def S(e): return sorted([x for x in rows if x["edge"] == e], key=lambda x: x["T"])
def get(e, T): return [x for x in rows if x["edge"] == e and x["T"] == T][0]

def plot_edge(axh, e, xs, ys, label=True):
    sr = S(e)
    axh.plot(xs, ys, "-", color=COL[e], lw=1.5, label=KO[e] if label else None)
    for x, y, rr in zip(xs, ys, sr):
        axh.plot(x, y, MK[e], ms=6, color=COL[e], mfc="white" if rr["prov"] else COL[e], mew=1.4, zorder=3)

# Fig 1: Cd(T), F(T)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.8))
for e in EDGES:
    sr = S(e); T = [x["T"] for x in sr]
    plot_edge(a1, e, T, [x["Cd"] for x in sr]); plot_edge(a2, e, T, [x["F"] for x in sr])
a1.set_xlabel("오일 온도 T (°C)"); a1.set_ylabel("Cd"); a1.set_title("(a) 유량계수 Cd(T)"); a1.grid(alpha=.3); a1.legend(fontsize=8)
a2.set_xlabel("오일 온도 T (°C)"); a2.set_ylabel("감쇠력 F (N)"); a2.set_title("(b) 감쇠력 F(T), 유량 39.1 mL/s 고정"); a2.grid(alpha=.3); a2.legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig1.png"), dpi=200); plt.close(fig)

# Fig 2: F/F20 and Cd/Cd20
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.8))
for e in EDGES:
    sr = S(e); T = [x["T"] for x in sr]; f20 = get(e, 20)["F"]; c20 = get(e, 20)["Cd"]
    plot_edge(a1, e, T, [(x["F"] / f20 - 1) * 100 for x in sr])
    plot_edge(a2, e, T, [(x["Cd"] / c20 - 1) * 100 for x in sr])
for a in (a1, a2):
    a.axhline(0, color="#718096", lw=.8); a.grid(alpha=.3); a.legend(fontsize=8); a.set_xlabel("오일 온도 T (°C)")
a1.set_ylabel("F / F(20 °C) - 1 (%)"); a1.set_title("(a) 자기 20 °C 대비 감쇠력 변화 → S_F")
a2.set_ylabel("Cd / Cd(20 °C) - 1 (%)"); a2.set_title("(b) 자기 20 °C 대비 Cd 변화")
for e, dy in zip(EDGES, (-10, 0, 10)):
    v = (get(e, 0)["F"] / get(e, 20)["F"] - 1) * 100
    a1.annotate(f"{v:.1f} %", (0, v), (10, dy - 4), textcoords="offset points", fontsize=8, color=COL[e])
a1.set_ylim(-14, 29)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig2.png"), dpi=200); plt.close(fig)

# Fig 3: Cd vs Re_d, and Cd ratio to sharp
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.6))
for e in EDGES:
    sr = S(e); plot_edge(a1, e, [x["Reo"] for x in sr], [x["Cd"] for x in sr])
a1.set_xscale("log"); a1.set_xlabel("오리피스 레이놀즈 수 Re_d"); a1.set_ylabel("Cd"); a1.grid(alpha=.3, which="both"); a1.legend(fontsize=8)
a1.set_title("(a) Cd - Re_d")
sh = {x["T"]: x["Cd"] for x in S("sharp")}
for e in ("chamfer", "round"):
    sr = S(e); T = [x["T"] for x in sr]
    plot_edge(a2, e, T, [(x["Cd"] / sh[x["T"]] - 1) * 100 for x in sr])
a2.set_xlabel("오일 온도 T (°C)"); a2.set_ylabel("Cd / Cd_샤프 - 1 (%)"); a2.grid(alpha=.3); a2.legend(fontsize=8)
a2.set_title("(b) 샤프 대비 Cd 증가분: 고온일수록 커짐")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig3.png"), dpi=200); plt.close(fig)

# Fig 4: axis max velocity
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.4))
for e in EDGES:
    sr = S(e); T = [x["T"] for x in sr]
    plot_edge(a1, e, T, [x["umax"] for x in sr]); plot_edge(a2, e, T, [x["xmax"] for x in sr])
a1.set_ylabel("u_max / U_o"); a1.set_title("(a) 축 위 최대 속도 / 오리피스 평균속도")
a2.set_ylabel("x (mm), 구멍 0~2 mm"); a2.set_title("(b) 축 최대 속도 위치")
for a in (a1, a2): a.set_xlabel("오일 온도 T (°C)"); a.grid(alpha=.3); a.legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig4.png"), dpi=200); plt.close(fig)

# version check: residual from cubic fit in Re (log) per edge
res = {}
for e in EDGES:
    sr = [x for x in S(e) if not x["prov"]]
    X = np.log([x["Reo"] for x in sr]); Y = np.array([x["Cd"] for x in sr])
    c = np.polyfit(X, Y, 3); rr = (Y - np.polyval(c, X)) / Y * 100
    res[e] = [(x["id"], x["ansys"], round(float(v), 3)) for x, v in zip(sr, rr)]
json.dump(res, open(os.path.join(OUT, "fitres.json"), "w"), indent=1)
for e in EDGES: print(e, res[e])
