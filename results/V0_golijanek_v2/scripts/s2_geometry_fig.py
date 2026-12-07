"""Step 2 figures: (a) paper Fig. 1a next to our domain, (b) named selections + 9 faces + dimensions,
(c) the whole domain to scale (shows why it looks like a thin line)."""
import os
import sys

import matplotlib.image as mpimg
from matplotlib.patches import Rectangle, FancyArrowPatch

sys.path.insert(0, os.path.dirname(__file__))
import style  # noqa: E402,F401
import matplotlib.pyplot as plt  # noqa: E402

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(W, "02_geometry")
RO, R, TU, TD = 12.5, 25.0, -0.5, 25.5
FACE = {"bore": "#e74c3c", "tap": "#f39c12", "core": "#85c1e9", "ann": "#2471a3"}
NS = {"inlet": "#1f77b4", "outlet": "#d62728", "axis": "#2ca02c", "wall": "#111111",
      "wall-orifice": "#ff7f0e", "tap-up": "#9b59b6", "tap-dn": "#e84393"}


def faces(ax, xi, xo, alpha=0.35):
    for x0, x1, y0, y1, k in ((xi, TU, 0, RO, "core"), (xi, TU, RO, R, "ann"), (TU, 0, 0, RO, "tap"), (TU, 0, RO, R, "tap"),
                              (0, 25, 0, RO, "bore"), (25, TD, 0, RO, "tap"), (25, TD, RO, R, "tap"),
                              (TD, xo, 0, RO, "core"), (TD, xo, RO, R, "ann")):
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=FACE[k], ec="k", lw=0.6, alpha=alpha))
    ax.add_patch(Rectangle((0, RO), 25, R - RO, fc="white", ec="none", hatch="///", lw=0))


# ---------- (b) named selections, zoom ----------
fig, ax = plt.subplots(figsize=(11, 5.2))
faces(ax, -30, 55)
lw = 4
ax.plot([-30, -30], [0, R], color=NS["inlet"], lw=lw)
ax.plot([55, 55], [0, R], color=NS["outlet"], lw=lw)
ax.plot([-30, 55], [0, 0], color=NS["axis"], lw=lw)
ax.plot([-30, TU], [R, R], color=NS["wall"], lw=lw)
ax.plot([TD, 55], [R, R], color=NS["wall"], lw=lw)
ax.plot([TU, 0], [R, R], color=NS["tap-up"], lw=lw + 2)
ax.plot([25, TD], [R, R], color=NS["tap-dn"], lw=lw + 2)
ax.plot([0, 0, 25, 25], [R, RO, RO, R], color=NS["wall-orifice"], lw=lw)
ax.text(-31.5, 12.5, "inlet\n(실제는 x = −1500)", ha="right", va="center", color=NS["inlet"], fontsize=9)
ax.text(56.5, 12.5, "outlet\n(실제는 x = 1025)", ha="left", va="center", color=NS["outlet"], fontsize=9)
ax.text(-20, -2.6, "axis (중심축, r = 0)", color=NS["axis"], fontsize=9)
ax.text(-20, 26.0, "wall (배관 벽)", fontsize=9)
ax.text(12.5, 19, "오리피스 판\n(계산 영역 밖)", ha="center", va="center", fontsize=9)
ax.text(12.5, 13.3, "wall-orifice (앞면·구멍면·뒷면)", ha="center", color=NS["wall-orifice"], fontsize=9)
ax.annotate("tap-up\n(판 앞 0.5 mm 벽 → +p)", (-0.25, R), xytext=(-14, 31), color=NS["tap-up"], fontsize=9,
            ha="center", arrowprops=dict(arrowstyle="->", color=NS["tap-up"]))
ax.annotate("tap-dn\n(판 뒤 0.5 mm 벽 → −p)", (25.25, R), xytext=(40, 31), color=NS["tap-dn"], fontsize=9,
            ha="center", arrowprops=dict(arrowstyle="->", color=NS["tap-dn"]))
for x, lab in ((-15, "상류 core"), (40, "하류 core")):
    ax.text(x, 6, lab, ha="center", fontsize=8)
for x, lab in ((-15, "상류 annulus"), (40, "하류 annulus")):
    ax.text(x, 18.5, lab, ha="center", fontsize=8, color="white")
ax.text(12.5, 6, "bore (구멍)", ha="center", fontsize=8)
# dimensions
ax.annotate("", (0, -4.5), (25, -4.5), arrowprops=dict(arrowstyle="<->"))
ax.text(12.5, -6.5, "L = 25 mm", ha="center", fontsize=9)
ax.annotate("", (74, 0), (74, R), arrowprops=dict(arrowstyle="<->"))
ax.text(75, 18, "R = 25 mm\n(D = 50)", fontsize=9)
ax.annotate("", (70, 0), (70, RO), arrowprops=dict(arrowstyle="<->"))
ax.text(63.5, 5, "r = 12.5\n(d = 25)", fontsize=8)
ax.set_xlim(-48, 86)
ax.set_ylim(-8, 36)
ax.set_aspect("equal")
ax.set_xlabel("x [mm]  (흐름 방향 →, 판 앞면 = 0)")
ax.set_ylabel("r [mm]")
ax.set_title("면 9개(색)와 경계 이름 7개(굵은 선). 이 이름이 그대로 Fluent 경계조건 이름이 된다")
ax.grid(False)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig2_named_selections.png"))
plt.close(fig)

# ---------- (c) whole domain to scale ----------
fig, axs = plt.subplots(2, 1, figsize=(11, 3.6), gridspec_kw=dict(height_ratios=[1, 2.2]))
faces(axs[0], -1500, 1025, alpha=0.6)
axs[0].set_xlim(-1550, 1075)
axs[0].set_ylim(-60, 85)
axs[0].set_aspect("equal")
axs[0].set_yticks([])
axs[0].set_title("실제 비율 그대로 그린 전체 영역 (2525 mm × 25 mm, 길이가 반지름의 100배)")
axs[0].annotate("오리피스", (12, 25), xytext=(250, 70), arrowprops=dict(arrowstyle="->"), fontsize=9)
axs[0].grid(False)
faces(axs[1], -1500, 1025, alpha=0.6)
axs[1].set_xlim(-1550, 1075)
axs[1].set_ylim(-5, 30)
axs[1].set_title("세로만 40배 늘려 본 모습: 상류 30D(1.5 m) + 오리피스 + 하류 20D(1.0 m)")
for x, t in ((-750, "상류 30D = 1500 mm (유동이 포물선으로 발달)"), (520, "하류 20D = 1000 mm (제트, 재순환, 압력 회복)")):
    axs[1].text(x, 12.5, t, ha="center", va="center", fontsize=9, color="white")
axs[1].set_xlabel("x [mm]")
axs[1].set_ylabel("r [mm]")
axs[1].grid(False)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig2_domain_scale.png"))
plt.close(fig)

# ---------- (a) paper vs ours ----------
pap = mpimg.imread(os.path.join(W, "00_paper", "fig1a_zoom.png"))
fig, axs = plt.subplots(1, 2, figsize=(12, 5), gridspec_kw=dict(width_ratios=[1, 1.25]))
axs[0].imshow(pap)
axs[0].axis("off")
axs[0].set_title("논문 Fig. 1a (실물 도면)")
ax = axs[1]
faces(ax, -30, 55)
for sgn in (1, -1):
    ax.add_patch(Rectangle((0, sgn * RO if sgn > 0 else -R), 25, R - RO, fc="#ccc", ec="k", hatch="///"))
ax.plot([-30, 55], [0, 0], "k-.", lw=0.8)
ax.add_patch(Rectangle((-30, -R), 85, R, fc="#eee", ec="#999", ls="--", alpha=0.5))
ax.text(12.5, -RO / 2 - 3, "아래 절반은 계산하지 않음\n(축대칭이라 위 절반과 같음)", ha="center", fontsize=8, color="#555")
ax.set_xlim(-32, 57)
ax.set_ylim(-28, 28)
ax.set_aspect("equal")
ax.set_xlabel("x [mm]")
ax.set_ylabel("r [mm]")
ax.set_title("우리 계산 영역: 유체가 있는 곳의 위쪽 절반")
ax.grid(False)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig2_paper_vs_model.png"))
plt.close(fig)
print("ok")
