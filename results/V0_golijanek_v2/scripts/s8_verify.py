"""Step 7 verification numbers + figures -> 06_results/verify.json, fig7_*.png"""
import csv
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import style  # noqa: E402,F401
import matplotlib.pyplot as plt  # noqa: E402
import cases as K  # noqa: E402

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOL, OUT, CSV = os.path.join(W, "05_solve"), os.path.join(W, "06_results"), os.path.join(W, "06_results", "csv")
CS = {c["id"]: c for c in K.cfd_cases()}
summ = {}
for l in open(os.path.join(SOL, "summary.jsonl")):
    if l.strip():
        r = json.loads(l)
        summ[r["id"]] = r


import dpstat  # noqa: E402


def dp_stats(cid):
    st = dpstat.dp_value(cid, summ.get(cid, {}).get("iters", 12000))
    st["converged"] = st["state"] == "converged"
    return st


V = {}
# ---- 1. grid
grid = {}
for base in ("S3_4", "S1_9"):
    row = {}
    for tag, cid in (("coarse", f"{base}_coarse"), ("medium", base), ("fine", f"{base}_fine")):
        if os.path.exists(os.path.join(SOL, f"hist_{cid}.out")) and (cid in summ):
            st = dp_stats(cid)
            st["C"] = K.discharge_coeff(CS[base]["q"], st["dp"], CS[base]["rho"])
            row[tag] = st
    grid[base] = row
V["grid"] = grid
unc = []
for base, row in grid.items():
    if len(row) == 3:
        vals = [row[t]["dp"] for t in ("coarse", "medium", "fine")]
        unc.append((max(vals) - min(vals)) / 2 / row["medium"]["dp"] * 100)
        row["halfrange_pct"] = unc[-1]
        row["fine_vs_medium_pct"] = (row["fine"]["dp"] / row["medium"]["dp"] - 1) * 100
V["grid_unc_pct"] = max(unc) if unc else None

# ---- 2. outlet length
if "S1_9_medium_long50D" in summ:
    a, b = dp_stats("S1_9"), dp_stats("S1_9_medium_long50D")
    V["outlet"] = dict(dp20=a["dp"], dp50=b["dp"], diff_pct=(b["dp"] / a["dp"] - 1) * 100)

# ---- 3. inlet profile
V["inlet"] = {}
for base in ("S3_4", "S1_9"):
    if f"{base}_uniform" in summ:
        a, b = dp_stats(base), dp_stats(f"{base}_uniform")
        V["inlet"][base] = dict(par=a["dp"], uni=b["dp"], diff_pct=(b["dp"] / a["dp"] - 1) * 100)

# ---- 4. transient
tf = os.path.join(SOL, "trans_S1_9.out")
if os.path.exists(tf):
    rows = []
    for l in open(tf):
        p = l.split()
        if len(p) >= 3 and p[0][0].isdigit():
            try:
                rows.append([float(x) for x in p[:3]])
            except ValueError:
                pass
    h = np.array(rows)
    if len(h) > 50:
        dt = json.load(open(os.path.join(SOL, "transient.json")))["dt"]
        n = len(h)
        t = np.arange(1, n + 1) * dt
        dp = h[:, 1] - h[:, 2]
        half = dp[n // 2:]
        st = dp_stats("S1_9")
        V["transient"] = dict(steps=n, dt=dt, t_end=float(t[-1]), mean_2nd_half=float(half.mean()), lo=float(half.min()),
                              hi=float(half.max()), std=float(half.std()), steady_mean=st["dp"],
                              diff_pct=(half.mean() / st["dp"] - 1) * 100)
        fig, ax = plt.subplots(figsize=(10, 3.8))
        ax.plot(t, dp, color="#1b5f8c", lw=1)
        ax.axhline(st["dp"], color="#a65f12", ls="--", lw=1.4, label=f"정상 계산 평균 {st['dp']:.2f} Pa")
        ax.axhline(half.mean(), color="k", ls=":", lw=1.4, label=f"비정상 후반부 평균 {half.mean():.2f} Pa")
        ax.axvspan(t[n // 2], t[-1], color="#999", alpha=0.12)
        ax.set_xlabel("시간 t [s]")
        ax.set_ylabel("탭 차압 Δp [Pa]")
        ax.set_title("S1_9 (Re 921) 비정상 층류 계산: 시간에 따른 Δp (회색 구간 평균을 사용)")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(OUT, "fig7_transient.png"))
        plt.close(fig)

# ---- 5. hand-calc checks on S3_4: centreline velocity at x = -1D and upstream pressure gradient
def read_csv(path):
    with open(path) as f:
        rd = csv.reader(f)
        head = [x.strip() for x in next(rd)]
        data = np.array([[float(v) for v in row] for row in rd if row])
    return {h: data[:, i] for i, h in enumerate(head)}


hc = {}
for cid in ("S3_4", "S1_9", "S1_9_uniform", "S4_1"):
    base = cid.replace("_uniform", "")
    a = read_csv(os.path.join(CSV, f"{cid}_axis.csv"))
    o = np.argsort(a["x-coordinate"])
    xa, ua = a["x-coordinate"][o], a["axial-velocity"][o]
    u_m1D = float(np.interp(-K.D, xa, ua))
    wl = read_csv(os.path.join(CSV, f"{cid}_wall.csv"))
    on = np.abs(wl["y-coordinate"] - K.R) < 1e-6
    xw, pw = wl["x-coordinate"][on], wl["pressure"][on]
    sel = (xw > -1.2) & (xw < -0.3)
    slope = -np.polyfit(xw[sel], pw[sel], 1)[0]
    hp = 32 * CS[base]["mu"] * CS[base]["U"] / K.D ** 2
    hc[cid] = dict(uc_over_2U=u_m1D / (2 * CS[base]["U"]), dpdx_cfd=float(slope), dpdx_hp=hp,
                   dpdx_ratio=float(slope / hp))
V["handcheck"] = hc

# ---- recirculation length in the 50D domain (snapshot of the last iteration)
lf = os.path.join(CSV, "S1_9_medium_long50D_field.csv")
if os.path.exists(lf) and os.path.getsize(lf) > 2e6:
    d = read_csv(lf)
    near = (d["y-coordinate"] > K.R - 0.0004) & (d["x-coordinate"] > 0.0255)
    xs, us = d["x-coordinate"][near], d["axial-velocity"][near]
    o = np.argsort(xs)
    xs, us = xs[o], us[o]
    # first reattachment: first x after the orifice where the near-wall velocity turns positive and stays positive for 2D
    neg = us < 0
    L = None
    for i in range(1, len(xs)):
        if neg[i - 1] and not neg[i]:
            ahead = (xs > xs[i]) & (xs < xs[i] + 2 * K.D)
            if np.all(us[ahead] >= 0):
                L = (xs[i] - 0.025) / K.D
                break
    V["recirc_long"] = L

# ---- grid figure
if all(all(k in grid[b] for k in ("coarse", "medium", "fine")) for b in grid):
    fig, ax = plt.subplots(figsize=(7.5, 4))
    h0 = {"coarse": 0.2, "medium": 0.1, "fine": 0.05}
    for base, col in (("S3_4", "#1e8449"), ("S1_9", "#c0392b")):
        xs = [h0[t] for t in ("coarse", "medium", "fine")]
        ys = [(grid[base][t]["dp"] / grid[base]["medium"]["dp"] - 1) * 100 for t in ("coarse", "medium", "fine")]
        ax.plot(xs, ys, "o-", color=col, label=f"{base} (Re {CS[base]['Re_calc']:.0f})")
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xscale("log")
    from matplotlib.ticker import NullLocator
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xticks([0.05, 0.1, 0.2])
    ax.set_xticklabels(["fine\n0.05 mm", "medium\n0.1 mm", "coarse\n0.2 mm"])
    ax.set_ylabel("Δp 의 medium 대비 차이 [%]")
    ax.set_title("격자 독립성: Re 372 는 거의 그대로, Re 921 은 칸이 작을수록 Δp 가 계속 낮아짐")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig7_grid.png"))
    plt.close(fig)

json.dump(V, open(os.path.join(OUT, "verify.json"), "w"), indent=1)
print(json.dumps(V, indent=1)[:3000])
