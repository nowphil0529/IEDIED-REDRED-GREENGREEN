"""Step 0: independent review of the paper's Table 1 / Table 2 (no CFD).
Outputs in 00_paper/: review_table.csv, fig0_C_Re.png, fig0_Q_dp.png, fig0_uncertainty.png, fig0_collapse.png
"""
import csv
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import style  # noqa: E402,F401
import matplotlib.pyplot as plt  # noqa: E402
import cases as K  # noqa: E402
OUT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "00_paper")
P = K.all_points()

# ---------- 1. recompute every point ----------
rows = []
for p in P:
    c = K.discharge_coeff(p["q"], p["dp"], p["rho"])
    re_mean = 4 * p["q"] / (math.pi * K.D * K.SERIES[p["series"]]["nu"] * 1e-6)
    # limiting-error budget (relative): q 0.25 %, dp 0.15 % of 1.2 kPa, d 0.01 mm, D 0.5 mm (DN50 nominal), rho 0.5 %
    e_q = 0.0025
    e_dp = 0.0015 * 1200 / p["dp"] / 2          # C ~ dp^-1/2
    e_d = (2 + 2 * K.BETA ** 4 / (1 - K.BETA ** 4)) * 0.01 / 25
    e_D = (2 * K.BETA ** 4 / (1 - K.BETA ** 4)) * 0.5 / 50
    e_rho = 0.005 / 2
    u = math.sqrt(e_q ** 2 + e_dp ** 2 + e_d ** 2 + e_D ** 2 + e_rho ** 2)
    rows.append(dict(series=p["series"], T=p["T"], q_m3s=p["q"], dp_Pa=p["dp"], Re_paper=p["Re"],
                     Re_from_mean_nu=round(re_mean, 1), Re_err_pct=round((re_mean / p["Re"] - 1) * 100, 2),
                     nu_implied_cSt=round(p["nu"] * 1e6 if p["series"] == "S4" else 4 * p["q"] / (math.pi * K.D * p["Re"]) * 1e6, 2),
                     C_paper=p["C"], C_recalc=round(c, 4), C_err_pct=round((c / p["C"] - 1) * 100, 2),
                     u_C_pct=round(u * 100, 2), dev_from_08036_pct=round((p["C"] / K.C_PAPER - 1) * 100, 2)))
with open(os.path.join(OUT, "review_table.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

# ---------- 2. C vs Re (paper Fig. 4 reproduced) ----------
fig, ax = plt.subplots(figsize=(8, 4.8))
ax.axhspan(K.C_PAPER * (1 - K.TOL), K.C_PAPER * (1 + K.TOL), xmin=0, xmax=1, color="#999", alpha=0.12,
           label="C = 0.8036 ± 2 % (논문 결론)")
ax.axhline(K.C_PAPER, color="#555", lw=1, ls="--")
ax.axvspan(450, 950, color="#f5d76e", alpha=0.15, label="논문이 'C 일정'이라고 한 구간 Re 450–950")
for s, v in K.SERIES.items():
    re = [x[2] for x in v["pts"]]
    c = [x[3] for x in v["pts"]]
    ax.errorbar(re, c, yerr=[ci * K.TOL for ci in c], fmt="o-", ms=4, lw=1, capsize=2, color=K.COLORS[s],
                label=f"{s}  {v['T']} °C, ν = {v['nu']} cSt")
out_band = [r for r in rows if 450 <= r["Re_paper"] <= 950 and abs(r["dev_from_08036_pct"]) > 2]
if out_band:
    r0 = out_band[0]
    ax.annotate("Re 452, 453 의 두 점은\n0.8036 ± 2 % 밖 (−2.3 %)", (r0["Re_paper"], r0["C_paper"]),
                xytext=(560, 0.735), fontsize=8, ha="center",
                arrowprops=dict(arrowstyle="->", color="k", lw=0.8))
ax.set_xlabel("레이놀즈 수 Re (배관 기준)")
ax.set_ylabel("유량계수 C")
ax.set_title("논문 Table 1 의 C–Re (Fig. 4 재현), 막대는 논문의 ±2 %")
ax.legend(fontsize=8, loc="lower right")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig0_C_Re.png"))
plt.close(fig)

# ---------- 3. Q vs dp with Table 2 power laws ----------
fig, ax = plt.subplots(figsize=(7, 4.6))
for s, v in K.SERIES.items():
    dp = np.array([x[1] for x in v["pts"]])
    q = np.array([x[0] for x in v["pts"]])
    xx = np.linspace(0.07, 0.68, 100)
    ax.plot(xx, v["alpha"] * xx ** v["gamma"], color=K.COLORS[s], lw=1)
    ax.plot(dp, q, "o", color=K.COLORS[s], ms=4, label=f"{s}: q = {v['alpha']}·Δp^{v['gamma']}")
ax.plot(xx, 0.626 * xx ** 0.5, "k--", lw=1, label="이론형 q = 0.626·Δp^0.5 → C = 0.8036")
ax.set_xlabel("차압 Δp [kPa]")
ax.set_ylabel("유량 q [dm³/s]")
ax.set_title("유량 특성 (논문 Fig. 3, Table 2). 지수 γ > 0.5 이면 C 가 Re 에 따라 변함")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig0_Q_dp.png"))
plt.close(fig)

# ---------- 4. uncertainty per point vs paper's 2 % ----------
fig, ax = plt.subplots(figsize=(7, 4.2))
for s in K.SERIES:
    rr = [r for r in rows if r["series"] == s]
    ax.plot([r["dp_Pa"] for r in rr], [r["u_C_pct"] for r in rr], "o-", color=K.COLORS[s], ms=4, label=s)
ax.axhline(2, color="k", ls="--", lw=1, label="논문이 쓴 허용범위 2 %")
ax.set_xlabel("측정 차압 Δp [Pa]")
ax.set_ylabel("C 의 추정 불확도 [%]")
ax.set_ylim(0, 2.4)
ax.set_title("계측기 오차로 추정한 C 불확도: Δp 가 작을수록 커짐")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig0_uncertainty.png"))
plt.close(fig)

# ---------- 5. collapse test: same geometry -> C must depend on Re only ----------
# Interpolate each series on a common Re grid (only inside its own measured range) and compare
# every series with the mean of the series available at that Re.
grid = np.arange(290, 600, 5.0)
interp = {}
for s, v in K.SERIES.items():
    re = np.array([x[2] for x in v["pts"]])
    c = np.array([x[3] for x in v["pts"]])
    interp[s] = np.where((grid >= re.min()) & (grid <= re.max()), np.interp(grid, re, c), np.nan)
stack = np.vstack([interp[s] for s in K.SERIES])
n_avail = np.sum(~np.isnan(stack), axis=0)
mean = np.nanmean(stack, axis=0)
spread = (np.nanmax(stack, axis=0) - np.nanmin(stack, axis=0)) / mean * 100
fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
for s in K.SERIES:
    ok = n_avail >= 2
    axs[0].plot(grid[ok], (interp[s][ok] / mean[ok] - 1) * 100, "-", lw=2, color=K.COLORS[s],
                label=f"{s} (ν {K.SERIES[s]['nu']} cSt)")
axs[0].axhline(0, color="k", lw=0.8)
axs[0].set_xlabel("Re")
axs[0].set_ylabel("같은 Re 의 다른 계열 평균 대비 [%]")
axs[0].set_title("① 같은 Re 인데 점도가 높은 계열일수록 C 가 높음")
axs[0].legend(fontsize=8)
ok = n_avail >= 2
axs[1].plot(grid[ok], spread[ok], "k-", lw=2)
axs[1].axhline(2, color="#999", ls="--", lw=1, label="논문 허용범위 2 %")
axs[1].set_xlabel("Re")
axs[1].set_ylabel("계열 간 최대 차이 [%]")
axs[1].set_ylim(0, 2.5)
axs[1].set_title("② 차이는 저Re 에서 크고 Re ≈ 500 부터 작아짐")
axs[1].legend(fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig0_collapse.png"))
plt.close(fig)
lo = grid[(grid <= 450) & ok]
hi = grid[(grid >= 500) & ok]
print(f"series spread: Re<=450 max {np.nanmax(spread[(grid <= 450) & ok]):.2f} %, Re>=500 max {np.nanmax(spread[(grid >= 500) & ok]):.2f} %")

# ---------- summary ----------
print("max |C recalc - paper| % :", max(abs(r["C_err_pct"]) for r in rows))
print("S1-S3 max |Re err| % :", max(abs(r["Re_err_pct"]) for r in rows if r["series"] != "S4"))
print("S4 implied nu cSt:", [r["nu_implied_cSt"] for r in rows if r["series"] == "S4"])
print("points in Re 450-950:", sum(450 <= r["Re_paper"] <= 950 for r in rows), " outside +-2 %:",
      [(r["series"], r["Re_paper"], r["dev_from_08036_pct"]) for r in out_band])
print("first Re where all later points within 2 %:",
      min(r["Re_paper"] for r in rows if r["Re_paper"] >= 450 and abs(r["dev_from_08036_pct"]) <= 2))
print("u(C) range %:", min(r["u_C_pct"] for r in rows), max(r["u_C_pct"] for r in rows))
