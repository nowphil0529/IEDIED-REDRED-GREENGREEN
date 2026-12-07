"""WP1 CFD geometry spec figure: domain + the three inlet edges (sharp / chamfer 45 deg / round), with the block
decomposition used for a mapped quad mesh. Golijanek scale (mm); shock-absorber scale = /12.5."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

plt.rcParams["font.family"] = "Apple SD Gothic Neo"
plt.rcParams["axes.unicode_minus"] = False
D, d, L = 50.0, 25.0, 25.0
R, r = D / 2, d / 2
e = 0.2 * d                      # chamfer depth / round radius = 5 mm
TU, TD = -0.5, L + 0.5
C = dict(inlet="#2471a3", outlet="#c0392b", axis="#1e8449", wall="k", ori="#e67e22", tu="#8e44ad", td="#e84393")

fig = plt.figure(figsize=(16, 9.6))
gs = fig.add_gridspec(3, 3, height_ratios=[0.5, 1, 0.1], hspace=0.12, wspace=0.08)

# ---------------- (a) whole domain, not to scale ----------------
ax = fig.add_subplot(gs[0, :])
ax.set_title("(a) 전체 계산 영역 (2D 축대칭, 위쪽 절반, 축척 아님)  —  세 형상 모두 같음", loc="left", fontsize=12)
xs = dict(i=0, p0=6, p1=7, o=12)                 # drawing coordinates
ax.add_patch(Rectangle((0, 0), 6, 2, fc="#d6eaf8", ec="none"))
ax.add_patch(Rectangle((6, 0), 1, 1, fc="#f5b7b1", ec="none"))
ax.add_patch(Rectangle((7, 0), 5, 2, fc="#d6eaf8", ec="none"))
ax.add_patch(Rectangle((6, 1), 1, 1, fc="#d5d8dc", ec="k", hatch="//"))
ax.plot([0, 6], [2, 2], C["wall"], lw=3); ax.plot([7, 12], [2, 2], C["wall"], lw=3)
ax.plot([6, 6, 7, 7], [2, 1, 1, 2], color=C["ori"], lw=3)
ax.plot([0, 0], [0, 2], color=C["inlet"], lw=5); ax.plot([12, 12], [0, 2], color=C["outlet"], lw=5)
ax.plot([0, 12], [0, 0], color=C["axis"], lw=5)
def hdim(x1, x2, y, t):
    ax.annotate("", xy=(x1, y), xytext=(x2, y), arrowprops=dict(arrowstyle="<->"))
    ax.text((x1 + x2) / 2, y + 0.08, t, ha="center", va="bottom", fontsize=10)
hdim(0, 6, 2.25, "상류 30D = 1,500 mm  (x = -1,500 → 0)")
hdim(6, 7, 2.25, "L = 25")
hdim(7, 12, 2.25, "하류 50D = 2,500 mm  (x = 25 → 2,525)")
ax.text(-0.15, 1.0, "inlet\n포물선 u = 2U(1-(r/R)²)", ha="right", va="center", color=C["inlet"], fontsize=10)
ax.text(12.15, 1.0, "outlet\n게이지 0 Pa", ha="left", va="center", color=C["outlet"], fontsize=10)
ax.text(3, -0.3, "axis (r = 0)", ha="center", color=C["axis"], fontsize=10)
ax.text(3, 1.75, "wall (r = 25)", ha="center", fontsize=10)
ax.text(6.5, 1.5, "판\n(영역 밖)", ha="center", va="center", fontsize=9)
ax.text(6.5, 0.5, "bore\nd 25", ha="center", va="center", fontsize=9)
ax.annotate("확대 → (b)(c)(d)", xy=(6.5, 2.0), xytext=(8.4, 1.35), fontsize=10, arrowprops=dict(arrowstyle="->"))
ax.set_xlim(-2.6, 14.6); ax.set_ylim(-0.6, 2.7); ax.axis("off")

# ---------------- (b)(c)(d) zoom near the orifice ----------------
def edge_curve(kind, n=40):
    """inlet edge from the front face (0, r_top) to the bore wall (x_end, r). Returns points front -> bore."""
    if kind == "sharp":
        return np.array([[0, r]]), 0.0, r
    if kind == "chamfer":
        return np.array([[0, r + e], [e, r]]), e, r + e
    t = np.linspace(np.pi, 1.5 * np.pi, n)              # quarter circle, centre (e, r + e)
    return np.c_[e + e * np.cos(t), r + e + e * np.sin(t)], e, r + e

titles = dict(sharp="(b) 샤프 (V0와 같음)", chamfer="(c) 챔퍼 45°, 깊이 0.2d = 5 mm", round="(d) 라운드, 반경 0.2d = 5 mm")
for k, kind in enumerate(("sharp", "chamfer", "round")):
    ax = fig.add_subplot(gs[1, k])
    ax.set_title(titles[kind], loc="left", fontsize=12)
    pts, xe, rt = edge_curve(kind)
    X0, X1 = -12, 38
    # fluid region polygon (upper half): upstream, edge, bore, downstream
    poly = [(X0, 0), (X1, 0), (X1, R), (L, R), (L, r), (xe, r)] + [tuple(p) for p in pts[::-1]] + [(0, R), (X0, R)]
    ax.add_patch(Polygon(poly, closed=True, fc="#d6eaf8", ec="none"))
    plate = [(0, R), (L, R), (L, r), (xe, r)] + [tuple(p) for p in pts[::-1]]
    ax.add_patch(Polygon(plate, closed=True, fc="#d5d8dc", ec="none", hatch="//"))
    # block (face) split lines for the mapped mesh
    blk = dict(color="0.45", lw=0.9, ls="--")
    ax.plot([X0, 0], [rt, rt], **blk)                               # upstream core | annulus at r_top
    ax.plot([L, X1], [r, r], **blk)                                 # downstream core | annulus
    ax.plot([0, 0], [0, rt], **blk); ax.plot([L, L], [0, r], **blk)
    ax.plot([TU, TU], [0, R], **blk); ax.plot([TD, TD], [0, R], **blk)
    if xe > 0:
        ax.plot([xe, xe], [0, r], **blk)                            # end of the entrance block
        ax.add_patch(Polygon([(0, 0), (xe, 0), (xe, r)] + [tuple(p) for p in pts[::-1]], closed=True,
                             fc="#fad7a0", ec="none", alpha=0.8))
        ax.text(xe / 2, 4, "입구\n블록", ha="center", fontsize=8.5)
    ax.text((xe + L) / 2, 6, "bore", ha="center", fontsize=9)
    # boundaries
    ax.plot([X0, TU], [R, R], C["wall"], lw=3); ax.plot([TD, X1], [R, R], C["wall"], lw=3)
    ax.plot([TU, 0], [R, R], color=C["tu"], lw=7); ax.plot([L, TD], [R, R], color=C["td"], lw=7)
    ori = np.vstack([[[0, R]], pts, [[xe, r], [L, r], [L, R]]])
    ax.plot(ori[:, 0], ori[:, 1], color=C["ori"], lw=3)
    if xe > 0:
        ax.plot(pts[:, 0], pts[:, 1], color="#c0392b", lw=4)
    else:
        ax.plot(0, r, "o", ms=10, mfc="none", mec="#c0392b", mew=2.5)
    ax.plot([X0, X1], [0, 0], color=C["axis"], lw=4)
    # dimensions
    if kind == "sharp":
        ax.annotate("모서리 반경 0 (날카로움)", xy=(0, r), xytext=(4, 20.5), color="#c0392b", fontsize=9.5, bbox=dict(fc="w", ec="none"),
                    arrowprops=dict(arrowstyle="->", color="#c0392b"))
    else:
        ax.annotate("", xy=(0, r - 1.2), xytext=(e, r - 1.2), arrowprops=dict(arrowstyle="<->", color="#c0392b"))
        ax.text(e / 2, r - 2.8, "5", ha="center", color="#c0392b", fontsize=10)
        ax.annotate("", xy=(-1.2, r), xytext=(-1.2, r + e), arrowprops=dict(arrowstyle="<->", color="#c0392b"))
        ax.text(-2.0, r + e / 2, "5", ha="right", va="center", color="#c0392b", fontsize=10)
        lab = "45° 챔퍼면 (7.07 mm)" if kind == "chamfer" else "R5 원호 (중심 x 5, r 17.5)"
        ax.annotate(lab, xy=tuple(pts[len(pts) // 2]), xytext=(6, 20.5), color="#c0392b", fontsize=9.5, bbox=dict(fc="w", ec="none"),
                    arrowprops=dict(arrowstyle="->", color="#c0392b"))
    ax.annotate("", xy=(0, -2.2), xytext=(L, -2.2), arrowprops=dict(arrowstyle="<->"))
    ax.text(L / 2, -4.0, "L = 25 (전체 길이 유지)", ha="center", fontsize=9.5)
    ax.annotate("", xy=(34, 0), xytext=(34, r), arrowprops=dict(arrowstyle="<->"))
    ax.text(34.6, r / 2, "d/2\n12.5", fontsize=9, va="center")
    ax.annotate("", xy=(37, 0), xytext=(37, R), arrowprops=dict(arrowstyle="<->"))
    ax.text(37.4, R * 0.75, "D/2\n25", fontsize=9, va="center")
    ax.text(-6, R + 1.0, "tap-up", color=C["tu"], fontsize=9.5, ha="center")
    ax.text(31, R + 1.0, "tap-dn", color=C["td"], fontsize=9.5, ha="center")
    ax.text(-6, rt / 2, "상류 core\n(r 0~%g)" % rt, ha="center", fontsize=8.5)
    ax.text(-6, (rt + R) / 2 + (1.5 if rt < 15 else 0), "상류 annulus", ha="center", va="center", fontsize=8.5)
    ax.text(30.5, r / 2, "하류 core", ha="center", fontsize=8.5)
    ax.text(30.5, (r + R) / 2 - 1, "하류 annulus\n(재순환)", ha="center", fontsize=8.5)
    ax.set_xlim(-13, 41); ax.set_ylim(-5.5, 28); ax.set_aspect("equal")
    ax.set_xticks([-10, 0, 5, 10, 20, 25, 30]); ax.set_yticks([0, r, 17.5, R])
    ax.tick_params(labelsize=8); ax.set_xlabel("x [mm] (판 앞면 = 0)", fontsize=9)
    if k == 0:
        ax.set_ylabel("r [mm]")

ax = fig.add_subplot(gs[2, :]); ax.axis("off")
items = [("wall", C["wall"]), ("wall-orifice (판 앞면·입구 모서리·구멍면·뒷면)", C["ori"]), ("tap-up / tap-dn (판 앞뒤 0.5 mm 벽)", C["tu"]),
         ("inlet", C["inlet"]), ("outlet", C["outlet"]), ("axis", C["axis"]), ("바꾸는 부분 (입구 모서리)", "#c0392b"), ("점선 = 메시 블록 경계", "0.45")]
for i, (t, c) in enumerate(items):
    x = 0.01 + (i % 4) * 0.25; y = 0.75 - (i // 4) * 0.55
    ax.plot([x, x + 0.025], [y, y], color=c, lw=4 if i < 7 else 1.2, ls="-" if i < 7 else "--", transform=ax.transAxes)
    ax.text(x + 0.032, y, t, va="center", fontsize=10, transform=ax.transAxes)
fig.suptitle("WP1 CFD 형상 사양: β = 0.5, L/d = 1, 입구 모서리 3종 (Golijanek 크기, mm). 쇼바 크기는 모든 치수 ÷ 12.5", fontsize=14, y=0.97)
fig.savefig("geometry_spec.png", dpi=130, bbox_inches="tight")
