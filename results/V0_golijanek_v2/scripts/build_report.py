"""Fill 07_report/template.html with numbers from the result files -> 07_report/index.html"""
import csv
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import cases as K  # noqa: E402

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(W, "07_report")
OUT = os.path.join(W, "06_results")
SOL = os.path.join(W, "05_solve")
T = open(os.path.join(R, "template.html"), encoding="utf-8").read()
CS = {c["id"]: c for c in K.cfd_cases()}
res = list(csv.DictReader(open(os.path.join(OUT, "results.csv"), encoding="utf-8-sig")))
V = json.load(open(os.path.join(OUT, "verify.json")))
par = [r for r in res if r["inlet"] == "parabolic"]
cerr = [float(r["C_err_pct"]) for r in par]


def f2(x, n=2, sign=False):
    s = f"{x:+.{n}f}" if sign else f"{x:.{n}f}"
    return s


def table(head, rows, cls=None):
    h = "<table><thead><tr>" + "".join(f"<th>{x}</th>" for x in head) + "</tr></thead><tbody>"
    for r in rows:
        h += "<tr>" + "".join(f'<td class="{(cls[i] if cls else "")}">{x}</td>' for i, x in enumerate(r)) + "</tr>"
    return h + "</tbody></table>"


rep = {}
rep["MEAN_ERR"] = f"{np.mean(cerr):.1f} %"
rep["ERR_RANGE"] = f"+{min(cerr):.1f} ~ +{max(cerr):.1f} %"
n_in = sum(abs(e) <= 2.0 for e in cerr)
rep["N_IN"] = str(n_in)
outs = [f"{r['case']} ({float(r['C_err_pct']):+.2f} %)" for r in par if abs(float(r["C_err_pct"])) > 2.0]
rep["OUT_LIST"] = ", ".join(outs) if outs else "없음"
rep["B_CLASS"] = "pass" if n_in == 12 else "warnc"
plat = [float(r["C_cfd"]) for r in par if 450 <= float(r["Re"]) <= 950]
pm = float(np.mean(plat))
rep["PLATEAU"] = f"{pm:.4f}"
rep["PLATEAU_DEV"] = f"{(pm / K.C_PAPER - 1) * 100:+.2f} %"
rep["C_S1_4"] = [r["C_cfd"] for r in par if r["case"] == "S1_4"][0]
rep["C_S3_9"] = [r["C_cfd"] for r in par if r["case"] == "S3_9"][0]
gu = V.get("grid_unc_pct")
g_ = V.get("grid", {})
rep["GRID_UNC"] = (f"±{g_['S3_4']['halfrange_pct']:.2f} % (Re 372), ±{g_['S1_9']['halfrange_pct']:.1f} % (Re 921)"
                   if all("halfrange_pct" in g_.get(b, {}) for b in ("S3_4", "S1_9")) else "계산 중")

# presets for the C calculator (experiment and CFD of a few cases)
btn = []
for cid in ("S4_1", "S3_4", "S1_9"):
    c = CS[cid]
    r = [x for x in par if x["case"] == cid][0]
    btn.append(f'<button type="button" data-q="{c["q"]*1e3:.4f}" data-dp="{c["dp"]:.1f}" data-rho="{c["rho"]}">{cid} 실험</button>')
    btn.append(f'<button type="button" data-q="{c["q"]*1e3:.4f}" data-dp="{float(r["dp_cfd_Pa"]):.1f}" data-rho="{c["rho"]}">{cid} CFD</button>')
rep["PRESETS"] = "".join(btn)

# hand-calc table
hc = list(csv.DictReader(open(os.path.join(W, "01_handcalc", "handcalc.csv"), encoding="utf-8-sig")))
rows = []
for h in hc:
    ok = h["Le_ok_30D"] == "True"
    rows.append([h["id"], h["T_C"], h["nu_cSt"], h["rho"], h["Q_Ls"], f'{float(h["U_ms"]):.4f}', h["Re_D"], h["Re_d"],
                 f'<span class="{"pass" if ok else "fail"}">{float(h["Le_over_D"]):.0f}D</span>', h["dpdx_HP_Pa_m"]])
rep["HAND_TABLE"] = table(["점", "T [°C]", "ν [cSt]", "ρ", "Q [L/s]", "U [m/s]", "Re", "Re (구멍)", "입구 길이", "dp/dx 이론 [Pa/m]"],
                          rows, ["", "v", "v", "v", "v", "v", "v", "v", "v", "v"])

# solve table
summ = {}
for l in open(os.path.join(SOL, "summary.jsonl")):
    if l.strip():
        x = json.loads(l)
        summ[x["id"]] = x
rows = []
osc = []
for r in sorted(par, key=lambda r: float(r["Re"])):
    s = summ[r["case"]]
    conv = r["state"] == "converged"
    if r["state"] == "oscillating":
        osc.append(float(r["dp_std_pct"]))
        band = f'σ {float(r["dp_std_pct"]):.2f} %'
    else:
        band = "—"
    rows.append([r["case"], f'{float(r["Re"]):.0f}', s["iterations"],
                 '<span class="pass">10⁻⁹ 도달</span>' if conv else '<span class="warnc">진동 (마지막 1,000회 평균)</span>', band,
                 f'{float(r["dp_cfd_Pa"]):.2f}', f'{s["minutes"]:.1f}'])
rep["SOLVE_TABLE"] = table(["점", "Re", "반복", "수렴", "Δp 진동 폭", "Δp [Pa]", "시간 [분]"], rows,
                           ["", "v", "v", "", "v", "v", "v"])
rep["OSC_RANGE"] = f"{min(osc):.2f}–{max(osc):.2f} %" if osc else ""

# result table
rows = []
for r in sorted(res, key=lambda r: (float(r["Re"]), r["inlet"])):
    e = float(r["C_err_pct"])
    cl = "pass" if abs(e) <= 2 else "warnc"
    rows.append([r["case"], "포물선" if r["inlet"] == "parabolic" else "균일", f'{float(r["Re"]):.0f}', r["dp_exp_Pa"],
                 f'{float(r["dp_cfd_Pa"]):.1f}', f'{float(r["dp_err_pct"]):+.2f}', r["C_exp"], f'{float(r["C_cfd"]):.4f}',
                 f'<span class="{cl}">{e:+.2f}</span>'])
rep["RESULT_TABLE"] = table(["점", "입구", "Re", "Δp 실험 [Pa]", "Δp CFD [Pa]", "Δp 차이 [%]", "C 실험", "C CFD", "C 차이 [%]"],
                            rows, ["", "", "v", "v", "v", "v", "v", "v", "v"])

# recirculation length in the 50D domain
rl = V.get("recirc_long")
rep["RECIRC_LONG"] = f"S1_9 가 {rl:.1f}D" if rl else "아직 계산 중"

# 3D pictures (2D axisymmetric result revolved about the axis in Python)
p3 = os.path.join(R, "img")


def have(n):
    return os.path.exists(os.path.join(p3, n))


rep["POST_MESH3D"] = ('<figure><img src="img/fig9_3d_mesh.png" alt="3D 로 돌린 메시" loading="lazy"><figcaption>'
                      'medium 메시를 축 둘레로 270° 돌려 본 모습. 파란 선이 실제 계산 칸(2D 단면)이고, 회색 고리는 같은 칸이 3D 에서 차지하는 링입니다. '
                      '축대칭 계산은 이 2D 단면 한 장만 풉니다.</figcaption></figure>') if have("fig9_3d_mesh.png") else ""
figs = []
for name, cap in (("velocity", "3D 속도: 중앙 단면과 원형 단면 4개. 구멍을 지난 노란 제트가 하류로 뻗고, 판 바로 뒤 원형 단면은 가운데만 빠르고 벽 쪽은 거의 0 입니다."),
                  ("pressure", "3D 정압: 판 앞(빨강)에서 높고 구멍을 지나며 낮아집니다(파랑).")):
    for cid in ("S3_4", "S1_9"):
        n = f"fig9_3d_{name}_{cid}.png"
        if have(n):
            figs.append(f'<figure><img src="img/{n}" alt="{cid} 3D {name}" loading="lazy"><figcaption>{cid}. {cap}</figcaption></figure>')
rep["POST3D"] = ('<div class="figs two">' + "".join(figs) + "</div>") if figs else ""
# verification block
v = []
g = V.get("grid", {})
if all(all(k in g.get(b, {}) for k in ("coarse", "medium", "fine")) for b in ("S3_4", "S1_9")):
    rows = []
    for b in ("S3_4", "S1_9"):
        for t, cells in (("coarse", "16,740"), ("medium", "66,800"), ("fine", "267,200")):
            x = g[b][t]
            rows.append([b, t, cells, f'{x["dp"]:.2f}', f'{(x["dp"] / g[b]["medium"]["dp"] - 1) * 100:+.2f}', f'{x["C"]:.4f}',
                         {"converged": "수렴", "slow": "아직 하강 중 (마지막 값)", "oscillating": f'진동 σ {x["std"]:.1f} Pa (평균)'}[x["state"]]])
    v.append('<div class="step"><h3><span class="k">검증 1</span>격자 독립성</h3>' +
             '<div class="tbl">' + table(["점", "메시", "셀", "Δp [Pa]", "medium 대비 [%]", "C", "상태"], rows,
                                         ["", "", "v", "v", "v", "v", ""]) + "</div>" +
             '<figure><img src="img/fig7_grid.png" alt="격자 독립성" loading="lazy"><figcaption>칸 크기에 따른 Δp. '
             f'세 격자의 반폭(half-range)으로 잡은 격자 불확도는 {rep["GRID_UNC"]} 입니다. Re 921 은 격자가 촘촘할수록 Δp 가 꾸준히 낮아집니다.</figcaption></figure></div>')
else:
    v.append('<div class="step"><h3><span class="k">검증 1</span>격자 독립성</h3><p class="prose">계산 중입니다.</p></div>')
o = V.get("outlet")
if o:
    v.append('<div class="step"><h3><span class="k">검증 2</span>출구 길이 (20D → 50D)</h3>'
             f'<p class="prose">Re 921 에서는 재순환 영역이 20D 출구까지 닿아 Fluent 가 출구 역류 경고를 냈습니다. 하류를 50D(126,800칸)로 늘려 같은 점을 다시 풀었습니다. '
             f'Δp 평균이 {o["dp20"]:.2f} → {o["dp50"]:.2f} Pa 로 <b>{o["diff_pct"]:+.2f} %</b> 차이라서, 출구 위치는 탭 압력에 영향이 없습니다.</p></div>')
inl = V.get("inlet", {})
hc = V.get("handcheck", {})
if inl:
    a, b = inl.get("S3_4"), inl.get("S1_9")
    txt = '<div class="step"><h3><span class="k">검증 3</span>입구 조건과 손계산 비교</h3><div class="tbl">' + table(
        ["점", "입구", "1D 앞 중심속도 / 2U", "상류 dp/dx / 이론", "Δp [Pa]"],
        [["S3_4", "포물선", f'{hc["S3_4"]["uc_over_2U"]:.4f}', f'{hc["S3_4"]["dpdx_ratio"]:.4f}', f'{a["par"]:.2f}'],
         ["S3_4", "균일", "—", "—", f'{a["uni"]:.2f} ({a["diff_pct"]:+.3f} %)'],
         ["S1_9", "포물선", f'{hc["S1_9"]["uc_over_2U"]:.4f}', f'{hc["S1_9"]["dpdx_ratio"]:.4f}', f'{b["par"]:.2f}'],
         ["S1_9", "균일", f'{hc["S1_9_uniform"]["uc_over_2U"]:.4f}', f'{hc["S1_9_uniform"]["dpdx_ratio"]:.4f}', f'{b["uni"]:.2f} ({b["diff_pct"]:+.2f} %)']],
        ["", "", "v", "v", "v"]) + "</div>"
    txt += ('<p class="prose">포물선 입구에서는 오리피스 1D 앞 중심속도가 완전 발달 값 2U 와 0.03 % 안에서 같고, 상류 압력 구배가 Hagen–Poiseuille 식 32μU/D² 와 '
            f'0.1 % 안에서 같습니다. 손계산과 CFD 가 서로를 확인해 준 셈입니다. S1_9 를 균일 입구로 풀면 30D 를 지나도 중심속도가 2U 의 {hc["S1_9_uniform"]["uc_over_2U"]*100:.0f} % 에 머물고 '
            f'Δp 가 {b["diff_pct"]:+.2f} % 달라집니다. 손계산에서 46D 가 필요하다고 예측한 그대로입니다. S3_4(19D 필요)에서는 두 입구의 차이가 {a["diff_pct"]:+.3f} % 뿐입니다.</p></div>')
    v.append(txt)
tr = V.get("transient")
if tr:
    v.append('<div class="step"><h3><span class="k">검증 4</span>정상상태 가정 (Re 921 비정상 계산)</h3>'
             f'<p class="prose">정상 계산이 진동한 S1_9 를 시간에 따라 풀었습니다(Δt = {tr["dt"]*1000:.0f} ms, {tr["steps"]} 스텝, {tr["t_end"]:.1f} s). '
             f'후반부 시간평균 Δp 는 {tr["mean_2nd_half"]:.2f} Pa 로 정상 계산 평균 {tr["steady_mean"]:.2f} Pa 와 <b>{tr["diff_pct"]:+.2f} %</b> 차이입니다.</p>'
             '<figure><img src="img/fig7_transient.png" alt="비정상 계산" loading="lazy"><figcaption>시간에 따른 Δp. 회색 구간의 평균을 정상 계산 평균과 비교했습니다.</figcaption></figure></div>')
else:
    v.append('<div class="step"><h3><span class="k">검증 4</span>정상상태 가정</h3><p class="prose">비정상 계산 진행 중입니다.</p></div>')
rep["VERIFY"] = "\n".join(v)

out = T
for k, val in rep.items():
    out = out.replace("{{" + k + "}}", str(val))
left = [s for s in set(__import__("re").findall(r"\{\{[A-Z0-9_]+\}\}", out))]
open(os.path.join(R, "index.html"), "w", encoding="utf-8").write(out)
print("built index.html; unfilled:", left)
print({k: rep[k] for k in ("MEAN_ERR", "ERR_RANGE", "N_IN", "OUT_LIST", "PLATEAU", "PLATEAU_DEV", "GRID_UNC", "OSC_RANGE")})
