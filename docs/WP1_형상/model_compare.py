"""Real damper bleed path vs current simplified model vs proposed model (schematic, not to scale)."""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyArrowPatch, Circle

plt.rcParams["font.family"] = "Apple SD Gothic Neo"
plt.rcParams["axes.unicode_minus"] = False
OIL1, OIL2, MET = "#f6e3c9", "#dbe8f5", "#6b7682"
fig, axs = plt.subplots(3, 1, figsize=(15, 15.5), gridspec_kw=dict(height_ratios=[1.15, 0.8, 1.05], hspace=0.22))

def num(ax, x, y, n, c="#c0392b"):
    ax.add_patch(Circle((x, y), 0.42, fc=c, ec="none", zorder=10))
    ax.text(x, y, n, color="w", ha="center", va="center", fontsize=11, fontweight="bold", zorder=11)

def flow(ax, pts, c="#d35400"):
    for (x1, y1), (x2, y2) in zip(pts[:-1], pts[1:]):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=16, color=c, lw=2.2, zorder=8))

# ================= (a) real damper =================
ax = axs[0]
ax.set_title("(a) 실제 쇼바의 니들 오리피스 유로 (리바운드, 피스톤 ←) — 개략도", loc="left", fontsize=13)
ax.add_patch(Rectangle((0, -6), 16, 12, fc=OIL1, ec="none")); ax.add_patch(Rectangle((19, -6), 13, 12, fc=OIL2, ec="none"))
ax.plot([0, 32], [6, 6], "k", lw=4); ax.plot([0, 32], [-6, -6], "k", lw=4)
ax.add_patch(Rectangle((16, -6), 3, 12, fc=MET, ec="k"))                       # piston
ax.add_patch(Rectangle((-3, -1.6), 22.5, 3.2, fc=MET, ec="k"))                  # hollow rod (to rod end x 19.5)
ax.add_patch(Rectangle((9, -0.7), 10.5, 1.4, fc=OIL1, ec="none"))                # rod bore (D)
ax.add_patch(Rectangle((9, 0.7), 1.0, 0.9, fc=OIL1, ec="none"))                  # radial hole up
ax.add_patch(Rectangle((9, -1.6), 1.0, 0.9, fc=OIL1, ec="none"))                 # radial hole down
ax.add_patch(Rectangle((15.2, -0.7), 1.0, 0.35, fc=MET, ec="none")); ax.add_patch(Rectangle((15.2, 0.35), 1.0, 0.35, fc=MET, ec="none"))  # seat (d)
ax.add_patch(Rectangle((16.2, -0.7), 3.3, 1.4, fc=OIL2, ec="none"))              # bore after seat
ax.add_patch(Polygon([[-3, -0.45], [12.5, -0.45], [14.8, 0], [12.5, 0.45], [-3, 0.45]], fc="#95a5a6", ec="k"))  # needle
ax.text(1.5, 0, "니들", ha="center", va="center", fontsize=10)
ax.text(5, 4.3, "리바운드 챔버  p₁ (높음)", ha="center", fontsize=12); ax.text(26, 4.3, "압축 챔버  p₂ (낮음)", ha="center", fontsize=12)
ax.text(17.5, 3.6, "피스톤\n(심 밸브\n닫힘)", ha="center", fontsize=9, color="w")
flow(ax, [(7.5, 3.3), (9.5, 2.0), (9.5, 0.3), (14.0, 0.25)]); flow(ax, [(16.4, 0.0), (19.4, 0.0), (23.5, 0.0)])
ax.text(21.3, 0.55, "분출 (jet)", fontsize=10, color="#d35400")
num(ax, 8.0, 2.2, "1"); num(ax, 15.7, 2.3, "2"); num(ax, 22.0, -1.6, "3"); num(ax, 9.5, -2.3, "5")
ax.annotate("", xy=(15.7, 0.36), xytext=(15.7, 1.9), arrowprops=dict(arrowstyle="->", color="#c0392b"))
ax.text(0.2, -4.6, "① 넓은 챔버 → 옆구멍으로 들어와 90° 꺾임\n⑤ 옆구멍 (몇 개, 3D)", fontsize=10)
ax.text(10.0, -5.3, "② 좁은 곳 = 니들 시트 d 2 mm\n   (니들 끝이 일부 막음)", fontsize=10)
ax.text(22.6, -3.0, "③ 넓은 챔버로 바로 분출\n    → 압력 회복 거의 없음", fontsize=10)
ax.text(16, 7.0, "④ 감쇠력을 만드는 압력차 = p₁ - p₂ (챔버 사이 전체 손실)", ha="center", fontsize=11.5, color="#c0392b")
ax.text(11.0, -2.3, "로드 속 통로 D (가정 4 mm)", fontsize=9)
ax.set_xlim(-3.5, 32.5); ax.set_ylim(-6.8, 7.8); ax.set_aspect("equal"); ax.axis("off")

# ================= (b) current model =================
ax = axs[1]
ax.set_title("(b) 지금 모델 (Golijanek 검증과 같은 형상): 관 → 구멍 → 관", loc="left", fontsize=13)
ax.add_patch(Rectangle((0, -2), 12, 4, fc=OIL1, ec="none")); ax.add_patch(Rectangle((12, -1), 2, 2, fc=OIL1, ec="none"))
ax.add_patch(Rectangle((14, -2), 14, 4, fc=OIL2, ec="none"))
ax.add_patch(Rectangle((12, 1), 2, 1, fc=MET, ec="k")); ax.add_patch(Rectangle((12, -2), 2, 1, fc=MET, ec="k"))
ax.plot([0, 28], [2, 2], "k", lw=3); ax.plot([0, 28], [-2, -2], "k", lw=3)
ax.plot([0, 28], [0, 0], "k-.", lw=0.7)
flow(ax, [(1, 0.9), (11.0, 0.9)]); flow(ax, [(14.2, 0.3), (18.5, 0.3)])
ax.plot([18.5, 21, 24], [0.6, 1.5, 1.95], color="#d35400", lw=2, ls="--")
ax.text(22.5, 0.6, "분출이 관 벽에 다시 붙음\n→ 압력이 일부 회복", fontsize=10, color="#d35400")
ax.add_patch(Rectangle((11.75, 1.85), 0.25, 0.3, fc="#8e44ad")); ax.add_patch(Rectangle((14, 1.85), 0.25, 0.3, fc="#e84393"))
ax.text(10.4, 2.45, "tap-up", color="#8e44ad", fontsize=10); ax.text(14.2, 2.45, "tap-dn", color="#e84393", fontsize=10)
ax.text(6, -1.2, "완전발달 포물선 입구, D", ha="center", fontsize=10)
ax.text(13, -2.7, "d, L", ha="center", fontsize=10)
num(ax, 22.8, -1.1, "3"); ax.text(23.4, -1.1, "하류가 같은 지름의 관 (실제와 다름)", va="center", fontsize=10)
num(ax, 2.0, 3.0, "4"); ax.text(2.6, 3.0, "Δp = 코너 탭 차압 (판 바로 앞뒤)", va="center", fontsize=10)
ax.set_xlim(-0.5, 32.5); ax.set_ylim(-3.2, 3.6); ax.set_aspect("equal"); ax.axis("off")

# ================= (c) proposed model =================
ax = axs[2]
ax.set_title("(c) 제안 모델 (여전히 2D 축대칭): 로드 속 통로 → 시트 → 넓은 챔버", loc="left", fontsize=13)
ax.add_patch(Rectangle((0, -1), 12, 2, fc=OIL1, ec="none")); ax.add_patch(Rectangle((12, -0.5), 1, 1, fc=OIL1, ec="none"))
ax.add_patch(Rectangle((13, -5), 15, 10, fc=OIL2, ec="none"))
ax.add_patch(Rectangle((12, 0.5), 1, 0.5, fc=MET, ec="k")); ax.add_patch(Rectangle((12, -1), 1, 0.5, fc=MET, ec="k"))
ax.add_patch(Rectangle((0, 1), 13, 4, fc=MET, ec="none", alpha=0.35)); ax.add_patch(Rectangle((0, -5), 13, 4, fc=MET, ec="none", alpha=0.35))
ax.plot([0, 13, 13], [1, 1, 5], "k", lw=2.5); ax.plot([0, 13, 13], [-1, -1, -5], "k", lw=2.5)
ax.plot([13, 28], [5, 5], "k", lw=2.5); ax.plot([13, 28], [-5, -5], "k", lw=2.5)
ax.plot([0, 28], [0, 0], "k-.", lw=0.7)
ax.text(6.5, 3, "로드 (금속)", ha="center", fontsize=10)
flow(ax, [(1, 0.5), (11.5, 0.5)]); flow(ax, [(13.2, 0.2), (19, 0.2)])
ax.plot([19, 24], [0.25, 0.9], color="#d35400", lw=2, ls="--"); ax.plot([19, 24], [-0.15, -0.8], color="#d35400", lw=2, ls="--")
ax.text(20.5, 2.6, "챔버로 자유 분출\n(회복 거의 없음)", fontsize=10, color="#d35400")
ax.text(6.5, -1.65, "상류 통로 D (가정 4 mm)\n입구: 포물선 / 균일 둘 다 확인", ha="center", fontsize=9.5, va="top")
ax.text(12.5, -1.25, "d, L", ha="center", fontsize=9.5, va="top")
ax.text(27.6, -4.4, "넓은 챔버 (피스톤 지름급, Ø40 ≈ 10D)\n출구 0 Pa", ha="right", fontsize=9.5)
ax.annotate("바꾸는 입구 모서리\n(샤프 / 챔퍼 / 라운드)", xy=(12, 0.5), xytext=(14.6, 6.0), fontsize=10, color="#c0392b",
            arrowprops=dict(arrowstyle="->", color="#c0392b"))
ax.add_patch(Polygon([[4, -0.18], [10.8, -0.18], [11.8, 0], [10.8, 0.18], [4, 0.18]], fc="none", ec="#7f8c8d", ls="--", lw=1.3))
# pressure planes
ax.plot([3, 3], [-1, 1], color="#8e44ad", lw=3); ax.text(3, 1.25, "p_up\n(상류 단면 평균)", ha="center", fontsize=9.5, color="#8e44ad")
ax.plot([26, 26], [-5, 5], color="#2471a3", lw=3); ax.text(26, 5.3, "p_ch (챔버 압력)", ha="center", fontsize=9.5, color="#2471a3")
ax.add_patch(Rectangle((11.75, 0.85), 0.25, 0.3, fc="#8e44ad")); ax.add_patch(Rectangle((13, 1.0), 0.3, 0.25, fc="#e84393"))
num(ax, 1.0, 7.8, "4")
ax.text(1.6, 7.8, "Δp 두 가지 기록:  ⓐ 코너 탭 (Golijanek과 비교용)   ⓑ p_up - p_ch = 챔버 사이 손실 → 감쇠력 계산에 사용", va="center", fontsize=10.5)
num(ax, 14.2, -2.6, "3"); ax.text(14.8, -2.6, "하류를 넓은 챔버로", va="center", fontsize=10)
num(ax, 0.6, -3.9, "2", c="#7f8c8d"); ax.text(1.2, -3.9, "니들 (선택, 점선): 축 중심 → 2D 축대칭 가능", va="center", fontsize=9.5)
ax.text(0, -6.3, "남는 단순화 (한계에 명시): ① 옆구멍 진입·90° 꺾임  ⑤ 옆구멍 3D 손실  ⑥ L·D·시트 위치 가정 (논문에 없음)",
        fontsize=10.5, color="#555")
ax.set_xlim(-0.5, 32.5); ax.set_ylim(-6.8, 8.5); ax.set_aspect("equal"); ax.axis("off")

fig.suptitle("실제 쇼바 유로 vs 지금 모델 vs 제안 모델 (개략도, 축척 아님)", fontsize=15, y=0.92)
fig.savefig("model_compare.png", dpi=120, bbox_inches="tight")
