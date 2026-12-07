"""Step 1: hand calculations for the 12 CFD cases (Lecture 04 p.53-54, p.81-86 style).
Outputs in 01_handcalc/: handcalc.csv, fig1_entrance.png, fig1_inlet_profile.png, fig1_orifice_idea.png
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

OUT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "01_handcalc")
CS = K.cfd_cases()

rows = []
for c in CS:
    U, nu, mu, rho = c["U"], c["nu"], c["mu"], c["rho"]
    Re = U * K.D / nu
    Le = 0.05 * Re * K.D                       # laminar hydrodynamic entry length (Lecture 04 p.81)
    dpdx = 32 * mu * U / K.D ** 2              # Hagen-Poiseuille pressure gradient [Pa/m] (p.86)
    rows.append(dict(id=c["id"], T_C=c["T"], rho=rho, nu_cSt=round(nu * 1e6, 2), mu=round(mu, 6),
                     Q_Ls=round(c["q"] * 1e3, 4), U_ms=round(U, 6), Umax_ms=round(2 * U, 6),
                     U_bore_ms=round(U / K.BETA ** 2, 4), Re_D=round(Re, 1), Re_d=round(Re / K.BETA, 1),
                     Le_over_D=round(Le / K.D, 1), Le_m=round(Le, 3), Le_ok_30D=Le <= K.L_UP,
                     dpdx_HP_Pa_m=round(dpdx, 3), dp_pipe_30D_Pa=round(dpdx * K.L_UP, 2),
                     dp_exp_Pa=c["dp"], C_exp=c["C"]))
with open(os.path.join(OUT, "handcalc.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

# ---------- entrance length vs available upstream length ----------
fig, ax = plt.subplots(figsize=(9, 4.2))
ids = [r["id"] for r in rows]
le = [r["Le_over_D"] for r in rows]
cols = [K.COLORS[i[:2]] for i in ids]
bars = ax.bar(ids, le, color=cols, alpha=0.85)
ax.axhline(30, color="k", ls="--", lw=1.2)
ax.text(11.4, 31, "모델 상류 길이 30D", ha="right", va="bottom", fontsize=9)
for b, v in zip(bars, le):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.6, f"{v:.0f}D", ha="center", fontsize=8,
            color="#b03a2e" if v > 30 else "k", fontweight="bold" if v > 30 else "normal")
ax.set_ylabel("층류 입구길이 L_h / D = 0.05·Re")
ax.set_title("유동이 포물선으로 완전히 발달하는 데 필요한 길이 (Lecture 04 p.81)\n30D 를 넘는 점은 균일 입구로는 오리피스 앞에서 덜 발달함")
ax.grid(axis="x", visible=False)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig1_entrance.png"))
plt.close(fig)

# ---------- inlet profile: uniform vs fully developed ----------
r = np.linspace(0, 1, 100)
fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw=dict(width_ratios=[1, 1.3]))
axs[0].plot(np.ones_like(r), r, lw=2.5, color="#7f8c8d", label="균일 입구 u = U")
axs[0].plot(2 * (1 - r ** 2), r, lw=2.5, color="#2471a3", label="포물선 입구 u = 2U(1 − r²/R²)")
axs[0].fill_betweenx(r, 0, 2 * (1 - r ** 2), color="#2471a3", alpha=0.08)
axs[0].set_xlabel("u / U")
axs[0].set_ylabel("r / R  (0 = 중심축, 1 = 벽)")
axs[0].set_xlim(0, 2.2)
axs[0].set_title("두 입구 조건 (유량은 같음)")
axs[0].legend(fontsize=8, loc="lower left")
# development sketch: centreline velocity rising from U to 2U along x (empirical shape, illustration only)
xD = np.linspace(0, 50, 300)
for c, ls in ((rows[2], "-"), (rows[7], "--"), (rows[9], ":")):
    Lh = c["Le_over_D"]
    uc = 1 + (1 - np.exp(-3 * xD / Lh))           # illustrative approach to 2U within ~L_h
    axs[1].plot(xD, uc, ls, lw=2, color=K.COLORS[c["id"][:2]], label=f"{c['id']} (Re {c['Re_D']:.0f}, L_h ≈ {Lh:.0f}D)")
axs[1].axvline(30, color="k", ls="--", lw=1)
axs[1].text(30.5, 1.05, "오리피스 위치\n(상류 30D)", fontsize=8)
axs[1].axhline(2, color="#999", lw=0.8)
axs[1].set_xlabel("입구에서 거리 x / D")
axs[1].set_ylabel("중심 속도 u_c / U")
axs[1].set_ylim(0.95, 2.1)
axs[1].set_title("균일 입구일 때 중심 속도 발달 (개념도)")
axs[1].legend(fontsize=8, loc="lower right")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig1_inlet_profile.png"))
plt.close(fig)

for r_ in rows:
    print(r_["id"], r_["Re_D"], r_["Re_d"], r_["Le_over_D"], r_["Le_ok_30D"], r_["dp_pipe_30D_Pa"], r_["U_bore_ms"])
