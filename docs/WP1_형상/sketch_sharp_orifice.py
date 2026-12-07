"""WP1 sketch: shock-absorber bleed orifice (Skackauskas 2017, needle orifice d = 2 mm) modelled as a sharp
cylindrical orifice, beta = 0.5, L/d = 1, i.e. the Golijanek (2023) orifice scaled by 1/12.5."""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Polygon

plt.rcParams["font.family"] = "Apple SD Gothic Neo"
plt.rcParams["axes.unicode_minus"] = False
D, d, L = 4.0, 2.0, 2.0
R, r = D / 2, d / 2
fig = plt.figure(figsize=(16, 10))
gs = fig.add_gridspec(2, 2, height_ratios=[1, 0.8], width_ratios=[1.15, 1], hspace=0.12, wspace=0.08)

# ---------- (a) where the orifice sits in the damper ----------
ax = fig.add_subplot(gs[0, 0])
ax.set_title("(a) 쇼바 안의 위치 (Skackauskas 2017 Fig. 1 단순화)", fontsize=12, loc="left")
ax.add_patch(Rectangle((0, -6), 60, 12, fc="#fdf2d0", ec="k", lw=1.5))            # cylinder with oil
ax.add_patch(Rectangle((24, -6), 6, 12, fc="#b0b0b0", ec="k"))                     # piston
ax.add_patch(Rectangle((-15, -1.2), 39, 2.4, fc="#d0d0d0", ec="k"))                # shaft
ax.add_patch(Rectangle((22, -0.35), 10, 0.7, fc="#fdf2d0", ec="#c0392b", lw=1.5))  # bleed passage
ax.add_patch(Polygon([[16, -0.35], [22, 0], [16, 0.35]], fc="#7f8c8d", ec="k"))   # needle
ax.annotate("니들 (클릭 수로 열림 조절)", xy=(18, -0.2), xytext=(-14, -4.5), fontsize=9, arrowprops=dict(arrowstyle="->"))
ax.text(-14, 1.6, "피스톤 로드", fontsize=9)
for y in (-4.2, 3.0):
    ax.add_patch(Rectangle((24, y), 6, 1.2, fc="#fdf2d0", ec="k", lw=0.8))         # main piston ports
    ax.plot([30.3, 30.3], [y - 0.2, y + 1.4], color="#2471a3", lw=3)               # shim stack
ax.text(12, 6.6, "리바운드 챔버 (p1)", fontsize=10, ha="center")
ax.text(45, 6.6, "압축 챔버 (p2)", fontsize=10, ha="center")
ax.text(27, 6.6, "피스톤", fontsize=10, ha="center")
ax.annotate("심 밸브 (이번 범위 밖)", xy=(30.4, -3.8), xytext=(36, -4.5), fontsize=9, color="#2471a3", arrowprops=dict(arrowstyle="->", color="#2471a3"))
ax.annotate("블리드(니들) 오리피스 d_b = 2 mm\n← 이번에 모델링할 부분", xy=(28, 0.3), xytext=(35, 1.6),
            fontsize=9.5, color="#c0392b", arrowprops=dict(arrowstyle="->", color="#c0392b"))
ax.text(30, -8.3, "Q = Cd·A·√(2Δp/ρ),  감쇠력 F ≈ Δp × 피스톤 면적  →  Cd(Re)가 감쇠력을 정한다", ha="center", fontsize=9.5)
ax.set_xlim(-16, 62); ax.set_ylim(-9.5, 8); ax.set_aspect("equal"); ax.axis("off")

# ---------- (b) the orifice itself ----------
ax = fig.add_subplot(gs[0, 1])
ax.set_title("(b) 샤프 원통 오리피스 (β = 0.5, L/d = 1)", fontsize=12, loc="left")
up, dn = 4.0, 6.0
ax.add_patch(Rectangle((-up, -R), up, D, fc="#d6eaf8", ec="none"))
ax.add_patch(Rectangle((0, -r), L, d, fc="#f5b7b1", ec="none"))
ax.add_patch(Rectangle((L, -R), dn, D, fc="#d6eaf8", ec="none"))
for s in (1, -1):
    ax.add_patch(Rectangle((0, s * r if s > 0 else -R), L, R - r, fc="#aab7b8", ec="k", hatch="//"))
    ax.plot([-up, 0], [s * R] * 2, "k", lw=2); ax.plot([L, L + dn], [s * R] * 2, "k", lw=2)
ax.plot([-up - 0.3, L + dn + 0.3], [0, 0], "k-.", lw=0.8)
ax.annotate("", xy=(-1.2, 0.5), xytext=(-3.6, 0.5), arrowprops=dict(arrowstyle="-|>", lw=2))
ax.text(-2.4, 0.75, "흐름", ha="center")
for x0, lab in ((0, "입구 모서리: 날카로움\n(반경 0, 챔퍼 없음)"), (L, "출구 모서리: 날카로움")):
    ax.plot(x0, r, "o", ms=9, mfc="none", mec="#c0392b", mew=2)
ax.annotate("입구 모서리: 날카로움 (반경 0, 챔퍼 0)\n← WP1에서 챔퍼·라운드와 비교", xy=(0, r), xytext=(-3.9, -3.6),
            fontsize=9, color="#c0392b", arrowprops=dict(arrowstyle="->", color="#c0392b"))
def dim(x1, x2, y, t):
    ax.annotate("", xy=(x1, y), xytext=(x2, y), arrowprops=dict(arrowstyle="<->"))
    ax.text((x1 + x2) / 2, y + 0.15, t, ha="center", fontsize=10)
dim(0, L, R + 0.4, "L = 2 mm")
ax.annotate("", xy=(L + dn - 0.6, -R), xytext=(L + dn - 0.6, R), arrowprops=dict(arrowstyle="<->"))
ax.text(L + dn - 0.45, 0.9, "D = 4 mm\n(통로)", fontsize=10)
ax.annotate("", xy=(L / 2, -r), xytext=(L / 2, r), arrowprops=dict(arrowstyle="<->"))
ax.text(L / 2 + 0.1, -0.5, "d = 2 mm", fontsize=10)
ax.text(L + 0.4, -3.55, "β = d/D = 0.5,  L/d = 1\n= Golijanek (D 50, d 25, L 25 mm)의 1/12.5 축소", fontsize=9.5)
ax.set_xlim(-4.5, 8.5); ax.set_ylim(-4.2, 3.0); ax.set_aspect("equal"); ax.axis("off")

# ---------- (c) CFD model ----------
ax = fig.add_subplot(gs[1, :])
ax.set_title("(c) CFD 모델: 2D 축대칭 (위쪽 절반), 경계 이름은 V0 검증과 같게 → 스크립트 재사용", fontsize=12, loc="left")
X0, X1 = -9.0, 11.0          # drawn window (mm); real domain is longer
ax.add_patch(Rectangle((X0, r), -X0, R - r, fc="#aed6f1", ec="0.6", lw=0.5))
ax.add_patch(Rectangle((X0, 0), -X0, r, fc="#d6eaf8", ec="0.6", lw=0.5))
ax.add_patch(Rectangle((0, 0), L, r, fc="#f5b7b1", ec="0.6", lw=0.5))
ax.add_patch(Rectangle((L, r), X1 - L, R - r, fc="#aed6f1", ec="0.6", lw=0.5))
ax.add_patch(Rectangle((L, 0), X1 - L, r, fc="#d6eaf8", ec="0.6", lw=0.5))
ax.add_patch(Rectangle((0, r), L, R - r, fc="#e5e7e9", ec="none", hatch="//"))
ax.text(L / 2, 1.5, "판\n(영역 밖)", ha="center", va="center", fontsize=9)
ax.plot([X0, 0], [R, R], "k", lw=3); ax.plot([L, X1], [R, R], "k", lw=3)
ax.plot([0, 0, L, L], [R, r, r, R], color="#e67e22", lw=3.5)
ax.plot([X0, X0], [0, R], color="#2471a3", lw=4); ax.plot([X1, X1], [0, R], color="#c0392b", lw=4)
ax.plot([X0, X1], [0, 0], color="#1e8449", lw=4)
tw = 0.04 * 1  # corner-tap strip, scaled 0.5 mm / 12.5
ax.plot([-tw, 0], [R, R], color="#8e44ad", lw=7); ax.plot([L, L + tw], [R, R], color="#e84393", lw=7)
ax.text(X0 - 0.2, 1.0, "inlet\n완전발달 포물선\n(실제 x = -30D = -120 mm)", ha="right", va="center", color="#2471a3", fontsize=9)
ax.text(X1 + 0.2, 1.0, "outlet\n0 Pa\n(실제 x = L + 20D = 82 mm)", ha="left", va="center", color="#c0392b", fontsize=9)
ax.text(-4.5, R + 0.15, "wall", ha="center"); ax.text(6.5, R + 0.15, "wall", ha="center")
ax.text(L + 0.2, r + 0.2, "wall-orifice", color="#e67e22", fontsize=9.5)
ax.text(-4.5, -0.35, "axis (r = 0)", color="#1e8449", ha="center")
ax.annotate("tap-up: 판 앞 0.04 mm 벽\n(V0의 0.5 mm를 1/12.5)", xy=(-0.02, R), xytext=(-6.3, 2.75),
            color="#8e44ad", fontsize=9, arrowprops=dict(arrowstyle="->", color="#8e44ad"))
ax.annotate("tap-dn: 판 뒤 0.04 mm 벽", xy=(L + 0.02, R), xytext=(3.4, 2.75),
            color="#e84393", fontsize=9, arrowprops=dict(arrowstyle="->", color="#e84393"))
ax.text(-4.5, 0.5, "상류 core", ha="center", fontsize=9); ax.text(-4.5, 1.5, "상류 annulus", ha="center", fontsize=9)
ax.text(1.0, 0.5, "bore", ha="center", fontsize=9)
ax.text(6.5, 0.5, "하류 core", ha="center", fontsize=9); ax.text(6.5, 1.5, "하류 annulus (재순환)", ha="center", fontsize=9)
ax.text(0.5 * (X0 + X1), -1.05,
        "치수가 1/12.5이고 β·L/d가 같으므로, 같은 Re_D면 C_d도 같다 → V0 메시·설정을 그대로 축소하거나 Golijanek 크기로 계산해도 된다.\n"
        "메시: mapped 사각형, 모서리·벽 첫 칸 0.1 mm × (1/12.5) = 8 um.  Δp = AreaAve(tap-up) - AreaAve(tap-dn),  C = Q√(1-β^4) / (A_d√(2Δp/ρ))",
        ha="center", fontsize=9.5)
ax.set_xlim(-14.5, 16.5); ax.set_ylim(-1.6, 3.4); ax.set_aspect("equal"); ax.set_xlabel("x [mm] (판 앞면 = 0, 그림은 영역 일부만)")
ax.set_yticks([0, r, R]); ax.set_ylabel("r [mm]")
fig.suptitle("WP1 형상 초안: 쇼바 블리드 오리피스를 샤프 원통 오리피스(β 0.5)로 모델링", fontsize=14, y=0.98)
fig.savefig("sketch_sharp_orifice.png", dpi=130, bbox_inches="tight")
