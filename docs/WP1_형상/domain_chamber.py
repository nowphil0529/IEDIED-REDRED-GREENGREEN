# Chamber - bore - orifice - chamber domain (damper scale, mm) and three inlet edges.
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

plt.rcParams["font.family"] = "Apple SD Gothic Neo"
OIL1, OIL2, MET = "#f6e3c8", "#dceaf6", "#9aa3ad"
RED, BLUE, PUR = "#c0392b", "#2471a3", "#8e44ad"

# dimensions (damper scale, mm)
RC, RB, RO = 20.0, 2.0, 1.0        # chamber, bore, orifice radius
LUP, LB, LO, LDN = 40.0, 120.0, 2.0, 200.0
E = 0.4                            # chamfer depth / round radius = 0.2 d

x0 = -(LUP + LB)                   # upstream chamber inlet
xb = -LB                           # chamber -> bore step
x2 = LO                            # orifice exit
x3 = LO + LDN                      # outlet


def dim(ax, p, q, txt, off=(0, 0), c=RED, fs=10, **kw):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="<->", color=c, lw=1.2))
    ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], txt, color=c,
            fontsize=fs, ha="center", va="center", **kw)


fig = plt.figure(figsize=(15, 11))
gs = fig.add_gridspec(2, 3, height_ratios=[0.75, 1.0], hspace=0.12, wspace=0.12)

# ================= (a) full domain =================
ax = fig.add_subplot(gs[0, :])
ax.set_title("(a) 전체 계산 영역 (쇼바 크기, mm, 축척 그대로). 2D 축대칭: 위 절반만 계산, 아래는 거울상",
             loc="left", fontsize=13)
for s in (1, -1):
    ax.add_patch(Rectangle((x0, 0), LUP, s * RC, fc=OIL1, ec="none"))
    ax.add_patch(Rectangle((xb, 0), LB, s * RB, fc=OIL1, ec="none"))
    ax.add_patch(Rectangle((0, 0), LO, s * RO, fc=OIL1, ec="none"))
    ax.add_patch(Rectangle((x2, 0), LDN, s * RC, fc=OIL2, ec="none"))
    ax.add_patch(Rectangle((xb, s * RB), LB, s * (RC - RB), fc=MET, ec="none"))
    ax.add_patch(Rectangle((0, s * RO), LO, s * (RC - RO), fc=MET, ec="none"))
    ax.plot([x0, xb, xb, 0, 0, x2, x2, x3], [s * RC, s * RC, s * RB, s * RB, s * RO, s * RO, s * RC, s * RC],
            "k", lw=1.8)
ax.plot([x0, x3], [0, 0], "k-.", lw=0.7)
ax.plot([x0, x0], [-RC, RC], color=PUR, lw=3); ax.plot([x3, x3], [-RC, RC], color=BLUE, lw=3)
ax.text(x0 - 3, 0, "inlet\n균일 속도", ha="right", va="center", fontsize=10, color=PUR)
ax.text(x3 + 3, 0, "outlet\n0 Pa", ha="left", va="center", fontsize=10, color=BLUE)
ax.text(-60, 9, "로드 (금속)", ha="center", fontsize=11)
ax.text(x0 + LUP / 2, 12, "상류 챔버", ha="center", fontsize=10.5)
ax.text(100, 12, "하류 챔버", ha="center", fontsize=10.5)
ax.annotate("오리피스 d 2, L 2 (입구 모서리 3종 → 아래 b·c·d)", xy=(1, -1.2), xytext=(-40, -30),
            fontsize=10.5, color=RED, ha="left", arrowprops=dict(arrowstyle="->", color=RED))
# pressure planes
ax.plot([x0 + 10] * 2, [-RC, RC], color=PUR, lw=1.3, ls="--")
ax.text(x0 + 10, -RC - 4, "p₁ 단면 평균 (참고용)", ha="center", fontsize=9.5, color=PUR)
ax.plot([102] * 2, [-RC, RC], color=BLUE, lw=1.3, ls="--")
ax.text(102, -RC - 4, "p₂ 단면 평균 (참고용)", ha="center", fontsize=9.5, color=BLUE)
# dimensions
y = 25
dim(ax, (x0, y), (xb, y), "40", off=(0, 2))
dim(ax, (xb, y), (0, y), "120 (= 30D, V0와 같음)", off=(0, 2))
dim(ax, (x2, y), (x3, y), "200 (= 50D, V0 하류와 같음)", off=(0, 2))
dim(ax, (x0 - 38, -RC), (x0 - 38, RC), "Ø40", off=(-8, 0))
ax.annotate("Ø4 통로 (D)", xy=(-80, -1.0), xytext=(-80, -12), ha="center", fontsize=10.5, color=RED,
            arrowprops=dict(arrowstyle="->", color=RED))
dim(ax, (x3 + 32, -RC), (x3 + 32, RC), "Ø40", off=(8, 0))
ax.text(x0, -40, "Cd는 코너 탭 Δp (tap-up - tap-dn, 아래 확대 그림)로 구한다.  p₁ - p₂는 가정한 통로 마찰·진입 손실이 섞여서 참고용만.  계산은 Golijanek 크기(× 12.5)로 해도 같다.",
        fontsize=10.5)
ax.set_xlim(x0 - 55, x3 + 50); ax.set_ylim(-43, 30); ax.set_aspect("equal"); ax.axis("off")


# ================= (b)(c)(d) inlet edge zooms =================
def metal_upper(edge):
    """upper metal outline around the orifice (zoom, x -2.5..4.5, r up to 4)."""
    top = 4.2
    left = [(-2.6, top), (-2.6, RB), (0, RB)]
    if edge == "sharp":
        corner = [(0, RO)]
    elif edge == "chamfer":
        corner = [(0, RO + E), (E, RO)]
    else:  # round, centre (E, RO+E), from (0, RO+E) to (E, RO)
        t = np.linspace(np.pi, 1.5 * np.pi, 30)
        corner = list(zip(E + E * np.cos(t), RO + E + E * np.sin(t)))
    right = [(x2, RO), (x2, top)]
    return left + corner + right


titles = {"sharp": "(b) 샤프", "chamfer": "(c) 챔퍼 45°, 0.4 × 0.4", "round": "(d) 라운드 R0.4"}
for i, edge in enumerate(["sharp", "chamfer", "round"]):
    ax = fig.add_subplot(gs[1, i])
    ax.set_title(titles[edge] + "  (오리피스 확대)", loc="left", fontsize=12.5)
    ax.add_patch(Rectangle((-2.6, -RB), 2.6, 2 * RB, fc=OIL1, ec="none"))
    ax.add_patch(Rectangle((0, -RO), x2, 2 * RO, fc=OIL1, ec="none"))
    ax.add_patch(Rectangle((x2, -4.2), 2.6, 8.4, fc=OIL2, ec="none"))
    for s in (1, -1):
        pts = [(x, s * r) for x, r in metal_upper(edge)]
        ax.add_patch(Polygon(pts, closed=True, fc=MET, ec="none"))
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "k", lw=1.8)
    # filled corner (fluid gained) highlight
    if edge != "sharp":
        for s in (1, -1):
            hl = [(x, s * r) for x, r in metal_upper(edge)[2:-2]]
            ax.add_patch(Polygon([(0, s * RO)] + hl, closed=True, fc="#f9e79f", ec="none", zorder=0.5))
    ax.plot([-2.6, 4.6], [0, 0], "k-.", lw=0.7)
    ax.text(-1.3, 3.1, "로드", ha="center", fontsize=10)
    ax.text(3.6, 2.0, "하류 챔버", ha="center", fontsize=10)
    # pressure taps (lower half, drawn exaggerated)
    ax.plot([x2 + 0.07] * 2, [-RO, -4.2], color="#2471a3", lw=2.5, alpha=0.5)
    ax.plot([-0.3, 0], [-RB, -RB], color="#8e44ad", lw=6, solid_capstyle="butt")
    ax.plot([x2, x2], [-RB, -RB - 0.3], color="#e84393", lw=6, solid_capstyle="butt")
    ax.text(-0.15, -2.45, "tap-up", ha="center", fontsize=10, color="#8e44ad", fontweight="bold")
    ax.text(-0.15, -2.85, "r 2, x -0.04~0", ha="center", fontsize=8.5, color="#8e44ad")
    ax.text(2.25, -2.0, "tap-dn", ha="left", fontsize=10, color="#e84393", fontweight="bold")
    ax.text(2.25, -2.4, "뒷면, r 2.0~2.04", ha="left", fontsize=8.5, color="#e84393")
    ax.text(2.25, -3.3, "뒷면 전체 평균\n(r 1~20, 확인용)", ha="left", fontsize=8.5, color="#2471a3")
    ax.text(-1.3, 0.35, "Ø4 통로", ha="center", fontsize=9.5)
    ax.annotate("", xy=(4.3, 0.5), xytext=(x2 + 0.1, 0.5),
                arrowprops=dict(arrowstyle="->", color="#d35400", lw=2))
    dim(ax, (-2.2, -RB), (-2.2, RB), "", c=RED); ax.text(-2.1, -1.2, "D 4", color=RED, fontsize=10)
    dim(ax, (1.0, -RO), (1.0, RO), "", c=RED); ax.text(1.12, -0.45, "d 2", color=RED, fontsize=10)
    dim(ax, (0, -1.6), (x2, -1.6), "L 2", off=(0, -0.3))
    if edge == "chamfer":
        dim(ax, (0, 2.3), (E, 2.3), "0.4", off=(0.0, 0.3), fs=9)
        ax.plot([E, E], [RO, 2.3], color=RED, lw=0.6, ls=":")
        ax.annotate("45° 빗면", xy=(E / 2, RO + E / 2), xytext=(0.6, 3.5), fontsize=10, color=RED,
                    arrowprops=dict(arrowstyle="->", color=RED))
    if edge == "round":
        ax.plot([E, E / 2 + E / 2 * 0.0 + E - E * np.cos(np.pi / 4)], [RO + E, RO + E - E * np.sin(np.pi / 4)],
                color=RED, lw=1)
        ax.plot(E, RO + E, "o", color=RED, ms=3)
        ax.annotate("R 0.4 (원호 중심 x 0.4, r 1.4)", xy=(E - 0.28, RO + E - 0.28), xytext=(0.3, 3.5),
                    fontsize=10, color=RED, arrowprops=dict(arrowstyle="->", color=RED))
    if edge == "sharp":
        ax.annotate("90° 모서리 (V0와 같음)", xy=(0, RO), xytext=(0.6, 3.5), fontsize=10, color=RED,
                    arrowprops=dict(arrowstyle="->", color=RED))
    ax.set_xlim(-2.7, 4.7); ax.set_ylim(-4.3, 4.3); ax.set_aspect("equal"); ax.axis("off")

fig.text(0.125, 0.045,
         "노란 부분 = 샤프에서 깎아 낸 곳. 바뀌는 것은 오리피스 입구 모서리 하나뿐이고, 출구 모서리·길이 L 2·나머지 영역은 세 형상 모두 같다.\n"
         "모서리 크기 0.4 mm = 0.2d. 계단 높이(4 → 2)가 1 mm이므로 들어간다. Golijanek 크기로는 5 mm.\n"
         "탭(아래 절반에 과장해서 표시): tap-up = Ø4 통로 벽, 앞면 바로 앞 0.04 mm (V0와 같음).  tap-dn = 오리피스 뒷면의 r = D/2 띠 0.04 mm (V0 하류 모서리와 같은 반경).\n"
         "Golijanek 크기로는 탭 길이 0.5 mm, tap-up r 25 / x -0.5~0, tap-dn x 25 / r 25~25.5. 축대칭이라 실제로는 위 절반만 계산하며, 탭도 위쪽 벽에 둔다.",
         fontsize=11)
fig.suptitle("챔버 - 통로 - 오리피스 - 챔버 계산 영역과 입구 모서리 3종", fontsize=15, y=0.93)
fig.savefig("domain_chamber.png", dpi=120, bbox_inches="tight")
print("saved domain_chamber.png")
