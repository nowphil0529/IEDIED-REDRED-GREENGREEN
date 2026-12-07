"""Step 6: result figures and tables from 05_solve/summary.jsonl, hist_*.out and 06_results/csv/*.csv."""
import csv
import json
import os
import sys

import numpy as np
from scipy.interpolate import griddata

sys.path.insert(0, os.path.dirname(__file__))
import style  # noqa: E402,F401
import matplotlib.pyplot as plt  # noqa: E402
import cases as K  # noqa: E402

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOL = os.path.join(W, "05_solve")
CSV = os.path.join(W, "06_results", "csv")
OUT = os.path.join(W, "06_results")


def load_summary():
    """Main cases (12 + 2 uniform) with the reported dp from dpstat.dp_value (one rule for all runs)."""
    import dpstat
    rows = {}
    for l in open(os.path.join(SOL, "summary.jsonl")):
        if l.strip():
            r = json.loads(l)
            base = r["id"].replace("_uniform", "")
            if base not in CS0:
                continue                       # grid / outlet-length runs are handled in s8_verify.py
            st = dpstat.dp_value(r["id"], r.get("iters", 12000))
            c = CS0[base]
            r.update(state=st["state"], converged=st["state"] == "converged", dp_final=r["dp"], dp=st["dp"],
                     dp_min=st["lo"], dp_max=st["hi"], dp_std=st["std"], p_up=st["p_up"], p_dn=st["p_dn"],
                     C=K.discharge_coeff(c["q"], st["dp"], c["rho"]))
            rows[r["id"]] = r
    return rows


def read_csv(path):
    with open(path) as f:
        rd = csv.reader(f)
        head = [h.strip() for h in next(rd)]
        data = np.array([[float(v) for v in row] for row in rd if row])
    return {h: data[:, i] for i, h in enumerate(head)}


CS0 = {c["id"]: c for c in K.cfd_cases()}
S = load_summary()
CS = CS0
main = [cid for cid in CS if cid in S]

# ---------------- table ----------------
with open(os.path.join(OUT, "results.csv"), "w", newline="", encoding="utf-8-sig") as f:
    wr = csv.writer(f)
    wr.writerow(["case", "inlet", "Re", "dp_exp_Pa", "dp_cfd_Pa", "dp_err_pct", "C_exp", "C_cfd", "C_err_pct",
                 "state", "dp_std_pct", "iterations", "minutes"])
    for cid, r in sorted(S.items(), key=lambda kv: kv[1]["Re"]):
        base = CS[cid.replace("_uniform", "")]
        band = "" if r["state"] != "oscillating" else round(r["dp_std"] / r["dp"] * 100, 3)
        wr.writerow([cid, "parabolic" if r["profile"] else "uniform", round(r["Re"], 1), round(base["dp"], 1), round(r["dp"], 2),
                     round((r["dp"] / base["dp"] - 1) * 100, 2), base["C"], round(r["C"], 4),
                     round((r["C"] / base["C"] - 1) * 100, 2), r["state"], band, r["iterations"], r["minutes"]])

# ---------------- C vs Re: experiment (36) + CFD ----------------
fig, ax = plt.subplots(figsize=(9, 5.2))
ax.axhspan(K.C_PAPER * 0.98, K.C_PAPER * 1.02, color="#999", alpha=0.12, label="논문 결론 C = 0.8036 ± 2 %")
for s_, v in K.SERIES.items():
    re = [x[2] for x in v["pts"]]
    c = [x[3] for x in v["pts"]]
    ax.errorbar(re, c, yerr=[ci * 0.02 for ci in c], fmt="o", ms=4, capsize=2, color=K.COLORS[s_], alpha=0.55,
                label=f"실험 {s_} ({v['T']} °C)")
par = sorted([S[c] for c in main], key=lambda r: r["Re"])
ax.plot([r["Re"] for r in par], [r["C"] for r in par], "k-", lw=1.2, zorder=4)
for r in par:
    ax.plot(r["Re"], r["C"], "D", ms=8, mfc=K.COLORS[r["id"][:2]], mec="k", zorder=5)
ax.plot([], [], "kD-", ms=7, label="CFD (포물선 입구, 12점)")
for cid in ("S3_4_uniform", "S1_9_uniform"):
    if cid in S:
        ax.plot(S[cid]["Re"], S[cid]["C"], "x", ms=10, mew=2.5, color="k", zorder=6)
ax.plot([], [], "kx", ms=9, mew=2, label="CFD 균일 입구 (비교)")
ax.set_xlabel("Re (배관 기준)")
ax.set_ylabel("유량계수 C")
ax.set_title("실험(논문 Table 1) vs CFD: 유량계수 C 와 Re")
ax.legend(fontsize=8, loc="lower right", ncol=2)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig6_C_Re.png"))
plt.close(fig)

# ---------------- error per case ----------------
fig, ax = plt.subplots(figsize=(9, 4))
ids = [r["id"] for r in par]
err = [(r["C"] / CS[r["id"]]["C"] - 1) * 100 for r in par]
ax.bar(range(len(ids)), err, color=[K.COLORS[i[:2]] for i in ids])
ax.axhspan(-2, 2, color="#2ecc71", alpha=0.1)
ax.axhline(2, color="k", ls="--", lw=0.8)
ax.axhline(-2, color="k", ls="--", lw=0.8)
for i, (e, r) in enumerate(zip(err, par)):
    ax.text(i, e + (0.08 if e >= 0 else -0.25), f"{e:+.2f}", ha="center", fontsize=8)
ax.set_xticks(range(len(ids)))
ax.set_xticklabels([f"{i}\nRe {r['Re']:.0f}" for i, r in zip(ids, par)], fontsize=8)
ax.set_ylabel("C 오차 (CFD/실험 − 1) [%]")
ax.set_title("점별 C 오차 (점선 = 논문 허용범위 ±2 %), Re 순서")
ax.grid(axis="x", visible=False)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig6_C_error.png"))
plt.close(fig)

# ---------------- convergence history ----------------
fig, axs = plt.subplots(1, 2, figsize=(11, 4))
for cid in [c for c in ("S4_1", "S3_4", "S1_9") if c in S]:
    h = np.loadtxt(os.path.join(SOL, f"hist_{cid}.out"), skiprows=3)
    it, dp = h[:, 0], h[:, 1] - h[:, 2]
    axs[0].plot(it, dp, color=K.COLORS[cid[:2]], label=f"{cid} (Re {S[cid]['Re']:.0f})")
    rel = np.abs(np.diff(dp)) / np.abs(dp[1:])
    axs[1].semilogy(it[1:], rel + 1e-16, color=K.COLORS[cid[:2]], label=cid)
axs[0].set_ylim(0, 800)
axs[0].set_xlabel("반복 횟수")
axs[0].set_ylabel("탭 차압 Δp [Pa]")
axs[0].set_title("반복하면서 Δp 가 한 값으로 수렴")
axs[0].legend(fontsize=8)
axs[1].set_xlabel("반복 횟수")
axs[1].set_ylabel("반복당 Δp 상대 변화")
axs[1].set_title("Δp 변화량이 10⁻¹⁰ 아래로 줄어듦")
axs[1].legend(fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig6_convergence.png"))
plt.close(fig)

# ---------------- wall pressure and centreline velocity (orifice principle, real data) ----------------
def wall_profile(cid):
    d = read_csv(os.path.join(CSV, f"{cid}_wall.csv"))
    on_pipe = np.abs(d["y-coordinate"] - K.R) < 1e-6
    x, p = d["x-coordinate"][on_pipe], d["pressure"][on_pipe]
    o = np.argsort(x)
    return x[o], p[o]


def axis_profile(cid):
    d = read_csv(os.path.join(CSV, f"{cid}_axis.csv"))
    o = np.argsort(d["x-coordinate"])
    return d["x-coordinate"][o], d["axial-velocity"][o], d["pressure"][o]


if "S3_4" in S:
    cid = "S3_4"
    U = CS[cid]["U"]
    xw, pw = wall_profile(cid)
    xa, ua, pa = axis_profile(cid)
    fig, axs = plt.subplots(2, 1, figsize=(10, 6.4), sharex=True)
    axs[0].plot(xa * 1000, ua / U, color="#2471a3", lw=2)
    axs[0].axhline(2, color="#999", ls=":", lw=1)
    axs[0].text(-145, 2.08, "완전발달 층류 중심속도 2U", fontsize=8, color="#555")
    axs[0].set_ylabel("중심축 속도 u / U")
    axs[0].set_title(f"{cid} (Re {S[cid]['Re']:.0f}): 구멍에서 빨라지고(제트) 하류에서 천천히 퍼짐")
    axs[1].plot(xw * 1000, pw, color="#c0392b", lw=2, label="배관 벽 압력")
    axs[1].plot(xa * 1000, pa, color="#c0392b", lw=1, ls="--", label="중심축 압력")
    axs[1].axvspan(-0.5, 0, color="#9b59b6", alpha=0.4)
    axs[1].axvspan(25, 25.5, color="#e84393", alpha=0.4)
    axs[1].annotate(f"Δp = {S[cid]['dp']:.1f} Pa\n(tap-up − tap-dn)", xy=(12.5, (S[cid]['p_up'] + S[cid]['p_dn']) / 2),
                    xytext=(60, 120), fontsize=9, arrowprops=dict(arrowstyle="->"))
    axs[1].annotate("", xy=(12.5, S[cid]["p_dn"]), xytext=(12.5, S[cid]["p_up"]), arrowprops=dict(arrowstyle="<->", lw=1.5))
    axs[1].set_ylabel("정압 [Pa] (출구 = 0)")
    axs[1].set_xlabel("x [mm] (판 앞면 = 0, 흐름 →)")
    axs[1].legend(fontsize=8, loc="lower right")
    for a in axs:
        a.axvspan(0, 25, color="#bbb", alpha=0.35)
    axs[1].set_xlim(-150, 400)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig6_principle_S3_4.png"))
    plt.close(fig)

# wall pressure, all main cases, normalised by the bore dynamic pressure
fig, ax = plt.subplots(figsize=(10, 4.6))
for r in par:
    cid = r["id"]
    xw, pw = wall_profile(cid)
    qd = 0.5 * CS[cid]["rho"] * (CS[cid]["U"] / K.BETA ** 2) ** 2
    ax.plot(xw / K.D, (pw - r["p_dn"]) / qd, color=K.COLORS[cid[:2]], lw=1, alpha=0.85,
            label=f"{cid} Re {r['Re']:.0f}")
ax.axvspan(0, 0.5, color="#bbb", alpha=0.4)
ax.set_xlim(-3, 12)
ax.set_xlabel("x / D")
ax.set_ylabel("(p − p_tap,dn) / (½ρu_d²)")
ax.set_title("벽 압력 분포 (구멍 속 평균속도 u_d 의 동압으로 나눔): Re 가 클수록 압력 회복이 늦게까지 이어짐")
ax.legend(fontsize=7, ncol=3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig6_wall_pressure_all.png"))
plt.close(fig)

# centreline velocity, all main cases
fig, ax = plt.subplots(figsize=(10, 4.4))
for r in par:
    xa, ua, _ = axis_profile(r["id"])
    ax.plot(xa / K.D, ua / CS[r["id"]]["U"], color=K.COLORS[r["id"][:2]], lw=1, label=f"{r['id']} Re {r['Re']:.0f}")
for cid in ("S1_9_uniform",):
    if cid in S:
        xa, ua, _ = axis_profile(cid)
        ax.plot(xa / K.D, ua / CS["S1_9"]["U"], "k--", lw=1.2, label="S1_9 균일 입구")
ax.axhline(2, color="#999", ls=":")
ax.set_xlim(-31, 21)
ax.set_xlabel("x / D (입구 = −30, 판 = 0)")
ax.set_ylabel("중심축 속도 u / U")
ax.set_title("중심축 속도: 포물선 입구는 처음부터 2U, 균일 입구는 상류에서 서서히 2U 로 발달")
ax.legend(fontsize=7, ncol=3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig6_axis_velocity_all.png"))
plt.close(fig)


# ---------------- contours + streamlines from the field export ----------------
def contours(cid, xlim=(-40, 120), name=None):
    d = read_csv(os.path.join(CSV, f"{cid}_field.csv"))
    x, y = d["x-coordinate"] * 1000, d["y-coordinate"] * 1000
    keep = (x > xlim[0] - 5) & (x < xlim[1] + 5)
    x, y = x[keep], y[keep]
    U = CS[cid.replace("_uniform", "")]["U"]
    fields = {"p": d["pressure"][keep], "v": d["velocity-magnitude"][keep] / U,
              "u": d["axial-velocity"][keep], "w": d["radial-velocity"][keep]}
    gx, gy = np.meshgrid(np.linspace(xlim[0], xlim[1], 700), np.linspace(0, 25, 160))
    solid = (gx > 0) & (gx < 25) & (gy > 12.5)
    G = {k: griddata((x, y), v, (gx, gy), method="linear") for k, v in fields.items()}
    for k in G:
        G[k][solid] = np.nan
    fig, axs = plt.subplots(2, 1, figsize=(11, 6.6))
    for a, key, cmap, lab in ((axs[0], "p", "RdYlBu_r", "정압 [Pa]"), (axs[1], "v", "viridis", "속도 크기 / U")):
        vals = G[key][np.isfinite(G[key])]
        lo, hi = np.percentile(vals, 1), np.percentile(vals, 99)
        lev = np.linspace(lo, hi, 41)
        for sgn in (1, -1):                                   # mirror about the axis for a full-pipe view
            cf = a.contourf(gx, sgn * gy, np.clip(G[key], lo, hi), levels=lev, cmap=cmap, extend="both")
        for sgn in (1, -1):
            a.fill_between([0, 25], sgn * 12.5, sgn * 25, color="#666", zorder=3)
        a.set_aspect("equal")
        a.set_ylim(-25, 25)
        a.set_xlim(*xlim)
        plt.colorbar(cf, ax=a, shrink=0.85, label=lab)
        a.axhline(0, color="w", lw=0.6, ls="-.")
        a.grid(False)
    with np.errstate(invalid="ignore"):
        axs[1].streamplot(gx, gy, np.nan_to_num(G["u"]), np.nan_to_num(G["w"]), color=(1, 1, 1, 0.75),
                          linewidth=0.5, density=1.1, arrowsize=0.5)
        axs[1].contour(gx, gy, G["u"], levels=[0.0], colors="#ff4d4d", linewidths=1.4, linestyles="--")
    axs[1].plot([], [], "--", color="#ff4d4d", label="u = 0 (재순환 경계)")
    axs[1].legend(loc="lower right", fontsize=8, framealpha=0.8)
    axs[0].set_title(f"{cid} (Re {S[cid]['Re']:.0f}) 정압: 판 앞에서 높고 구멍을 지나며 급격히 낮아짐")
    axs[1].set_title("속도 크기, 위 절반에 유선: 구멍에서 제트, 판 뒤 벽 쪽 빨간 점선 안이 거꾸로 도는 재순환 영역")
    axs[1].set_xlabel("x [mm]")
    for a in axs:
        a.set_ylabel("r [mm]")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, f"fig6_contour_{name or cid}.png"))
    plt.close(fig)


def recirculation_length(cid):
    """Downstream reattachment: last x where axial velocity next to the wall is negative."""
    d = read_csv(os.path.join(CSV, f"{cid}_field.csv"))
    x, y, u = d["x-coordinate"], d["y-coordinate"], d["axial-velocity"]
    near = (y > K.R - 0.0004) & (x > 0.0255)
    xs, us = x[near], u[near]
    neg = xs[us < 0]
    return (neg.max() - 0.025) / K.D if neg.size else 0.0


have_field = [cid for cid in S if os.path.exists(os.path.join(CSV, f"{cid}_field.csv"))
              and os.path.getsize(os.path.join(CSV, f"{cid}_field.csv")) > 2e6]
for cid in ("S3_4", "S4_1", "S1_9"):
    if cid in have_field:
        contours(cid)
rl = []
for cid in sorted([c for c in have_field if "uniform" not in c], key=lambda c: S[c]["Re"]):
    rl.append((cid, S[cid]["Re"], recirculation_length(cid)))
if rl:
    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.plot([r[1] for r in rl], [r[2] for r in rl], "ko-")
    for cid, re, L in rl:
        ax.annotate(cid, (re, L), xytext=(4, -10), textcoords="offset points", fontsize=7)
    ax.set_xlabel("Re")
    ax.set_ylabel("재순환 길이 L_r / D (판 뒷면부터)")
    ax.set_title("판 뒤 재순환 영역 길이는 Re 에 거의 비례해서 길어짐")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig6_recirculation.png"))
    plt.close(fig)
    json.dump(rl, open(os.path.join(OUT, "recirculation.json"), "w"))
print("cases:", len(S), "field:", have_field)
