import json, os, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether

HERE = os.path.dirname(os.path.abspath(__file__))
REPO, OUTPDF, STAMP = sys.argv[1], sys.argv[2], sys.argv[3]
pdfmetrics.registerFont(TTFont("Malgun", "C:/Windows/Fonts/malgun.ttf"))
pdfmetrics.registerFont(TTFont("MalgunB", "C:/Windows/Fonts/malgunbd.ttf"))
registerFontFamily("Malgun", normal="Malgun", bold="MalgunB", italic="Malgun", boldItalic="MalgunB")

rows = json.load(open(os.path.join(HERE, "rows.json"), encoding="utf-8"))
EDGES = ["sharp", "chamfer", "round"]
KO = {"sharp": "샤프", "chamfer": "챔퍼 45°", "round": "라운드 R0.4"}
def get(e, T): return [x for x in rows if x["edge"] == e and x["T"] == T][0]
def S(e): return sorted([x for x in rows if x["edge"] == e], key=lambda x: x["T"])

sf = {}
for e in EDGES:
    f0, f20, f40 = get(e, 0)["F"], get(e, 20)["F"], get(e, 40)["F"]
    c0, c20, c40 = get(e, 0)["Cd"], get(e, 20)["Cd"], get(e, 40)["Cd"]
    sf[e] = dict(f0=f0, f20=f20, f40=f40, up=(f0 / f20 - 1) * 100, dn=(f40 / f20 - 1) * 100,
                 SF=max(abs(f0 / f20 - 1), abs(f40 / f20 - 1)) * 100, rng=(f0 - f40) / f20 * 100,
                 c0=c0, c20=c20, c40=c40, cl=(c20 / c0 - 1) * 100, ch=(c40 / c20 - 1) * 100)

BLUE = colors.HexColor("#2b6cb0"); LIGHT = colors.HexColor("#ebf4ff"); GREY = colors.HexColor("#4a5568")
base = ParagraphStyle("b", fontName="Malgun", fontSize=9.5, leading=15, spaceAfter=4)
small = ParagraphStyle("s", parent=base, fontSize=8, leading=11, textColor=GREY)
cell = ParagraphStyle("c", parent=base, fontSize=8, leading=10.5, spaceAfter=0)
cellc = ParagraphStyle("cc", parent=cell, alignment=1)
h1 = ParagraphStyle("h1", fontName="MalgunB", fontSize=17, leading=23, spaceAfter=4, textColor=colors.HexColor("#1a365d"))
h2 = ParagraphStyle("h2", fontName="MalgunB", fontSize=12, leading=17, spaceBefore=10, spaceAfter=5, textColor=BLUE)
box = ParagraphStyle("box", parent=base, backColor=colors.HexColor("#fffaf0"), borderColor=colors.HexColor("#dd6b20"),
                     borderWidth=0.8, borderPadding=6, spaceBefore=4, spaceAfter=10)
bul = ParagraphStyle("bul", parent=base, leftIndent=12, bulletIndent=2)
def P(t, s=base): return Paragraph(t, s)
def B(t): return Paragraph(t, bul, bulletText="•")
def tbl(data, widths, center=True):
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("FONTNAME", (0, 0), (-1, -1), "Malgun"), ("FONTSIZE", (0, 0), (-1, -1), 8),
          ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e0")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
          ("BACKGROUND", (0, 0), (-1, 0), LIGHT), ("FONTNAME", (0, 0), (-1, 0), "MalgunB")]
    if center: st.append(("ALIGN", (1, 0), (-1, -1), "CENTER"))
    t.setStyle(TableStyle(st)); return t
def img(name, w=170): return Image(os.path.join(HERE, name), width=w * mm, height=w * mm * 0.38)

s, c, r = sf["sharp"], sf["chamfer"], sf["round"]
story = [P("입구 형상 3종의 온도 민감도 비교 (WP1 CFD, 0~40 °C)", h1),
         P(f"IED 팀 6 · 쇼바 오리피스 입구 형상의 온도 민감도 · {STAMP} GitHub main 기준 (27케이스 계산 완료, D06은 세 번 모두 진동) · 정리: Claude", small),
         Spacer(1, 4)]

story += [P("1. 요약", h2),
          P(f"<b>결론(잠정): 입구 모서리를 챔퍼나 라운드로 바꿔도 감쇠력의 온도 민감도는 줄지 않았다.</b> "
            f"S<sub>F</sub>는 샤프 {s['SF']:.1f} %, 챔퍼 {c['SF']:.1f} %, 라운드 {r['SF']:.1f} %로, 오히려 샤프가 가장 작다. "
            f"가설(\"모서리를 다듬으면 S<sub>F</sub>가 준다\")과 반대 방향이며, 보고서는 <b>② 문서(기대와 다른 결과)</b>를 따른다.", box),
          B(f"<b>저온 쪽(0 °C)은 세 형상이 거의 같다.</b> 자기 20 °C 대비 +{s['up']:.1f} / +{c['up']:.1f} / +{r['up']:.1f} %. 차이는 1.4 %p 이내다."),
          B(f"<b>고온 쪽(40 °C)은 분명히 다르다.</b> 샤프 {s['dn']:.1f} %, 챔퍼 {c['dn']:.1f} %, 라운드 {r['dn']:.1f} %. 샤프는 30 °C부터 Cd가 거의 오르지 않지만, 챔퍼·라운드는 40 °C까지 계속 오른다."),
          B(f"0~40 °C 전체 폭 (F<sub>0</sub> - F<sub>40</sub>) / F<sub>20</sub>로 봐도 순서가 같다: 샤프 {s['rng']:.1f} %, 챔퍼 {c['rng']:.1f} %, 라운드 {r['rng']:.1f} %."),
          B("챔퍼와 라운드는 모든 온도에서 Cd가 샤프보다 3.0~6.2 % 높다. 같은 유량에서 감쇠력이 6~11 % 낮다(20 °C: 116.5 → 108.2 / 108.6 N). 둘끼리는 거의 같다."),
          B("원인(유동장): 샤프는 고온에서 모서리 박리로 구멍 안에 수축이 생기고, 이 수축이 Cd 상한을 만든다. 챔퍼·라운드는 박리 수축이 없어서 Cd가 벽 점성층 두께만 따라가며, 점도가 줄수록 계속 커진다(5절)."),
          B("판정 보류: 0 °C 쪽 S<sub>F</sub> 차이(0.5~1.4 %p)가 수치 불확도보다 큰지는 GCI 전이라 모른다. 40 °C 쪽 차이(약 4 %p)는 더 크고 9개 온도에서 매끄럽게 나타나 실제 경향일 가능성이 높다.")]

story += [P("2. 계산 조건", h2)]
cond = [["항목", "값"],
        ["형상", "챔버 Ø40 → 통로 Ø4 (30D) → 오리피스 d 2 mm, L 2 mm → 챔버 Ø40 (50D), 2D 축대칭. β = 0.5, L/d = 1"],
        ["입구 모서리", "샤프 90° / 챔퍼 45° 0.4 × 0.4 mm / 라운드 R0.4 mm (모두 0.2d). 출구 모서리와 나머지는 같음"],
        ["유량·물성", "Q = 39.1 mL/s 고정, 온도별 오일 밀도·점도 (0 °C 0.0727 Pa·s → 40 °C 0.0130 Pa·s)"],
        ["풀이", "Fluent Student, 정상, 층류, Coupled, 2차, pseudo-time 자동. 격자 샤프 102,156 / 챔퍼 113,372 / 라운드 116,209셀"],
        ["버전", "2026 R1 21점, 2025 R2 6점(D12·D15·D17·D20·D22·D25). 0·20·40 °C 9점은 모두 2026 R1 (6절 확인)"],
        ["지표", "S<sub>F</sub> = max |F(T) - F<sub>ref</sub>| / F<sub>ref</sub>, F<sub>ref</sub> = 형상마다 자기 20 °C 감쇠력. F = Δp_tap × A_ann"]]
story += [tbl([[P(a, cell), P(b, cell)] for a, b in cond], [24 * mm, 146 * mm], center=False)]

story += [P("3. S<sub>F</sub> 결과", h2)]
d = [["형상", "F(0 °C)", "F(20 °C)\n= F_ref", "F(40 °C)", "0 °C 쪽", "40 °C 쪽", "S_F", "전체 폭"]]
for e in EDGES:
    x = sf[e]
    d.append([KO[e], f"{x['f0']:.1f} N", f"{x['f20']:.1f} N", f"{x['f40']:.1f} N", f"+{x['up']:.1f} %", f"{x['dn']:.1f} %",
              f"{x['SF']:.1f} %", f"{x['rng']:.1f} %"])
t = tbl(d, [24 * mm, 20 * mm, 22 * mm, 20 * mm, 20 * mm, 20 * mm, 20 * mm, 22 * mm])
t.setStyle(TableStyle([("FONTNAME", (6, 1), (6, -1), "MalgunB")]))
story += [t, P("전체 폭 = (F(0 °C) - F(40 °C)) / F(20 °C). 정의를 바꿔도 형상 순서는 같다.", small),
          img("fig2.png"),
          P("그림 1. (a) 자기 20 °C 대비 감쇠력 변화, (b) 같은 기준의 Cd 변화. 20 °C 아래에서는 세 곡선이 거의 겹치고, 25 °C 위에서 샤프만 갈라진다.", small)]

story += [P("4. Cd와 감쇠력 절대값", h2), img("fig1.png"),
          P("그림 2. (a) Cd(T), (b) F(T). 빈 원 = D06(세 번 모두 진동, 1차 시도 평균).", small)]
d = [["T (°C)"] + [f"Cd {KO[e]}" for e in EDGES] + [f"F {KO[e]} (N)" for e in EDGES]]
for T in range(0, 41, 5):
    d.append([str(T)] + [f"{get(e, T)['Cd']:.4f}" + ("*" if get(e, T)["prov"] else "") for e in EDGES] + [f"{get(e, T)['F']:.1f}" for e in EDGES])
story += [tbl(d, [14 * mm] + [26 * mm] * 3 + [26 * mm] * 3),
          P("* D06(샤프 25 °C): 같은 설정으로 세 번 계산했고 세 번 모두 5,000회 진동으로 끝났다. 그러나 평균 Cd가 0.8261 / 0.8262 / 0.8260으로 0.03 % 안에서 재현되어 평균값을 쓸 수 있다. 0·20·40 °C가 아니라 S<sub>F</sub>에는 영향 없음.", small),
          img("fig3.png"),
          P("그림 3. (a) Cd와 오리피스 레이놀즈 수, (b) 샤프 대비 Cd 증가분. 저온에서 +3.0~3.5 %, 40 °C에서 +6.0~6.2 %.", small)]

story += [PageBreak(), P("5. 유동장: 왜 샤프가 고온에서 덜 변하나", h2), img("fig4.png", 165),
          P("그림 4. (a) 축 위 최대 속도를 오리피스 평균속도(12.45 m/s)로 나눈 값, (b) 그 위치. 구멍 입구 x = 0, 출구 x = 2 mm.", small)]
w = 72 * mm; hgt = w * 900 / 1600
grid = [[P("0 °C (Re_d 약 305)", cellc), P("40 °C (Re_d 약 1,660)", cellc)]]
for e, a, b in (("sharp", "D01_sharp_T00", "D09_sharp_T40"), ("chamfer", "D10_chamfer_T00", "D18_chamfer_T40"),
                ("round", "D19_round_T00", "D27_round_T40")):
    grid.append([Image(os.path.join(REPO, "results", a, "img", "velocity_orifice.png"), width=w, height=hgt),
                 Image(os.path.join(REPO, "results", b, "img", "velocity_orifice.png"), width=w, height=hgt)])
gt = Table(grid, colWidths=[w + 3 * mm] * 2)
lab = Table([[P(KO.get(e, ""), cellc)] for e in [""] + EDGES], rowHeights=[12] + [hgt + 4] * 3, colWidths=[18 * mm])
story += [Table([[lab, gt]], colWidths=[19 * mm, 2 * w + 7 * mm]),
          P("그림 5. 오리피스 주변 속도 크기(0~26 m/s, 같은 색 범위).", small),
          B("<b>샤프:</b> 고온(30~40 °C)에서 축 최대 속도가 구멍 안쪽 x 약 1 mm(0.5d)로 옮겨 가고, 그 값이 다시 커진다. 모서리에서 떨어진 흐름이 구멍 안에서 좁아지는 수축(vena contracta)이다. "
            "이 수축은 점성이 아니라 관성으로 정해지므로 Re가 커져도 크게 변하지 않고, Cd를 0.84 근처에 묶어 둔다."),
          B("<b>챔퍼·라운드:</b> 모든 온도에서 최대 속도가 구멍 뒤(x 2.6~3.1 mm)에 있고, 최대/평균 비가 온도에 따라 꾸준히 줄어든다(1.39 → 1.22). 구멍 안 수축이 없고, "
            "Cd를 정하는 것은 벽 점성층(경계층) 두께뿐이다. 점도가 줄면 이 층이 계속 얇아져서 Cd가 40 °C까지 계속 오른다."),
          B("<b>저온(0~15 °C):</b> 세 형상 모두 점성층이 두꺼워 같은 방식으로 Cd가 낮다. 그래서 0 °C 쪽 변화율(약 -10 %)이 거의 같고, S<sub>F</sub>를 정하는 0 °C 값도 비슷하다."),
          P("즉 샤프 모서리의 박리는 Cd 절대값은 낮추지만, 고온에서 Cd가 Re(점도)에 덜 의존하게 만든다. 날카로운 오리피스가 점도 변화에 둔하다는 일반적인 유압 설계 경향과도 맞는 방향이다. "
            "가설은 \"박리 영역이 점도에 민감하다\"였지만, 이 Re 범위(Re_d 300~1,660)에서는 박리보다 벽 점성층이 온도 민감도를 정한다.", base),
          P("※ 해석은 축 위 속도와 속도 분포 그림에서 읽었다. 박리 길이를 벽 전단응력으로 직접 재지는 않았다.", small)]

story += [P("6. 결과를 얼마나 믿을 수 있나", h2)]
chk = [["확인 항목", "결과", "판단"],
       ["탭 Δp vs 뒷면 평균 Δp", f"차이 {min(x['back'] for x in rows):.3f} ~ {max(x['back'] for x in rows):.3f} %", "탭 위치 영향 없음"],
       ["질량 불균형", f"최대 {max(abs(x['mass']) for x in rows):.3f} %", "기준 0.1 % 이내"],
       ["수렴", "수렴 24점. 진동·느린 수렴 3점(D09 0.065 %, D17 0.021 %, D06 0.6~1.3 %). 반복 수 300~5,000회", "D06은 3회 평균이 0.03 % 안에서 일치 → 평균값 사용"],
       ["ANSYS 버전 혼용", "2025 R2 6점을 포함해 형상별 Cd-ln(Re) 3차 맞춤의 잔차가 모두 0.011 % 이하. 2025 R2 점만 튀지 않음", "버전 영향 없음"],
       ["추세", "세 형상 모두 Cd(T) 단조 증가, 꺾임 없음", "점별 큰 오류 없음"],
       ["출구 역류", f"전 케이스 u_out_min < 0 ({min(x['uout'] for x in rows):.2f} ~ {max(x['uout'] for x in rows):.2f} m/s), 세 형상 같은 크기", "형상 비교에는 상쇄"],
       ["격자 독립성 (GCI)", "WP1 형상에서 아직 안 함", "<b>형상 간 S_F 차이 판정에 필요</b>"]]
story += [tbl([[P(a, cell), P(b, cell), P(c_, cell)] for a, b, c_ in chk], [36 * mm, 88 * mm, 46 * mm], center=False)]

story += [P("7. 보고서와 다음 단계", h2),
          B("<b>보고서는 ② 문서(기대와 다른 결과)로 간다.</b> 가설과 1~5장은 그대로 두고(HARKing 방지), 6~8장을 ②의 내용으로 채운다."),
          B("② 안의 두 갈래(\"차이 없음\" / \"라운드가 더 민감\") 중 어느 쪽인지는 GCI로 정한다. 형상 간 S<sub>F</sub> 차이 0.5~1.4 %p가 GCI보다 작으면 \"차이 없음\", 크면 \"모서리를 다듬으면 오히려 더 민감\"이다. "
            "40 °C 쪽 차이(약 4 %p)는 별도로 보고하는 것을 제안한다. S<sub>F</sub>(최댓값)만 쓰면 이 차이가 가려진다."),
          B("보고서 2.2절 F<sub>ref</sub> TBD: \"형상마다 자기 20 °C 값\"으로 확정 제안. 유량 고정이라 20 °C 감쇠력이 형상마다 다르다(샤프 116.5 N, 챔퍼 108.2 N, 라운드 108.6 N)."),
          B("② 7.1절 논리(\"S<sub>F</sub>는 Cd 값이 아니라 Cd의 온도 변화율이 정한다\")가 그대로 맞는다. 챔퍼·라운드는 Cd 값은 3~6 % 높지만 변화율은 같거나 더 크다."),
          B("할 일: (1) D06을 평균값으로 승인할지 결정, (2) 0·20·40 °C에서 격자 2단계 더(GCI), (3) 필요하면 D09처럼 진동한 고온 샤프를 비정상 계산으로 확인.")]
story += [Spacer(1, 6), P("자료: GitHub nowphil0529/IEDIED-REDRED-GREENGREEN, results/D01~D27/result.json, axis.csv, img/. 그림 1~4는 이 값들로 다시 그렸다.", small)]

def footer(cv, dd):
    cv.saveState(); cv.setFont("Malgun", 7.5); cv.setFillColor(GREY)
    cv.drawRightString(A4[0] - 18 * mm, 10 * mm, f"입구 형상 3종 온도 민감도 비교 · {dd.page}"); cv.restoreState()
doc = SimpleDocTemplate(OUTPDF, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                        title="입구 형상 3종의 온도 민감도 비교 (WP1)", author="IED 팀 6")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print({e: round(sf[e]["SF"], 2) for e in EDGES})
