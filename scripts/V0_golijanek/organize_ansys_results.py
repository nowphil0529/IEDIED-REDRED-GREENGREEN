"""Split C:/cfdwork/ied_v2 (Golijanek 2023 validation) into CAECAE-1 style case folders.
Usage: python organize_golijanek.py <ied_v2 dir> <output 'ANSYS분석결과' dir>
Only existing images are copied (no new plots). Raw .cas/.dat/.msh are not copied."""
import csv, json, math, os, re, shutil, sys

SRC, DST = sys.argv[1], sys.argv[2]
R06, R05, R03 = (os.path.join(SRC, p) for p in ("06_results", "05_solve", "03_mesh"))
CSV = os.path.join(R06, "csv")
D = 0.05
A_PIPE = math.pi * D * D / 4
rr = lambda x: int(float(x) + 0.5)
WHO = "nowphil0529 (재필)"
DATE = "2026-11-06"
PC = "JAEPHIL / ANSYS Student Fluent 2026 R1"
RAW = r"C:\cfdwork\ied_v2\05_solve"
TEMP = {"S1": 48.9, "S2": 44.4, "S3": 35.1, "S4": 25.1}
STATE_KO = {"converged": "수렴 (잔차 10⁻⁹)", "oscillating": "진동 (마지막 1,000번 평균)", "slow": "느린 수렴 (7,000번에서 멈춤)"}

rows = list(csv.DictReader(open(os.path.join(R06, "results.csv"), encoding="utf-8-sig")))
R = {r["case"]: r for r in rows}
S = {}
for line in open(os.path.join(R05, "summary.jsonl"), encoding="utf-8"):
    if line.strip():
        j = json.loads(line)
        S[j["id"]] = j
V = json.load(open(os.path.join(R06, "verify.json"), encoding="utf-8"))
RC = {c: L for c, _, L in json.load(open(os.path.join(R06, "recirculation.json")))}
index = []


def mk(name):
    p = os.path.join(DST, name)
    os.makedirs(os.path.join(p, "images"), exist_ok=True)
    return p


def cp(src, dst_dir, new=None):
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(dst_dir, new or os.path.basename(src)))
        return new or os.path.basename(src)
    return None


def mass_imbalance(cid):
    f = os.path.join(R05, f"{cid}_massflow.txt")
    if not os.path.exists(f):
        return None
    t = open(f, encoding="utf-8", errors="ignore").read()
    m_in = float(re.search(r"inlet\s+([-\d.eE+]+)", t).group(1))
    net = float(re.search(r"Net\s+([-\d.eE+]+)", t).group(1))
    return abs(net / m_in) * 100


def history_csv(cid, out):
    f = os.path.join(R05, f"hist_{cid}.out")
    if not os.path.exists(f):
        return None
    with open(out, "w", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        w.writerow(["iteration", "p_tap_up_Pa", "p_tap_dn_Pa", "dp_Pa"])
        for line in open(f, encoding="utf-8", errors="ignore"):
            p = line.split()
            if len(p) >= 3 and p[0].isdigit():
                up, dn = float(p[1]), float(p[2])
                w.writerow([p[0], up, dn, up - dn])
    return os.path.basename(out)


def copy_case_data(cid, d, prefix=""):
    got = []
    for kind in ("axis", "wall"):
        n = cp(os.path.join(CSV, f"{cid}_{kind}.csv"), d, f"{prefix}{kind}.csv")
        if n:
            got.append(n)
    n = history_csv(cid, os.path.join(d, f"{prefix}dp_history.csv"))
    if n:
        got.append(n)
    n = cp(os.path.join(R05, f"{cid}_massflow.txt"), d, f"{prefix}massflow.txt")
    if n:
        got.append(n)
    return got


def case_values(cid):
    r, s = R.get(cid), S.get(cid, {})
    U = s.get("U")
    return {
        "case": cid, "T_C": TEMP[cid[:2]], "rho_kg_m3": s.get("rho"), "mu_Pa_s": s.get("mu"),
        "U_m_s": U, "Q_L_s": round(U * A_PIPE * 1000, 5) if U else None,
        "Re_D": float(r["Re"]) if r else s.get("Re"),
        "dp_exp_Pa": float(r["dp_exp_Pa"]) if r else None, "dp_cfd_Pa": float(r["dp_cfd_Pa"]) if r else s.get("dp"),
        "C_exp": float(r["C_exp"]) if r else None, "C_cfd": float(r["C_cfd"]) if r else s.get("C"),
        "C_err_pct": float(r["C_err_pct"]) if r else None,
        "state": r["state"] if r else None, "dp_std_pct": (float(r["dp_std_pct"]) if r and r["dp_std_pct"] else 0.0),
        "iterations": s.get("iterations"), "minutes": s.get("minutes"),
        "mesh": s.get("mesh"), "inlet": r["inlet"] if r else "parabolic",
        "mass_imbalance_pct": mass_imbalance(cid), "recirc_len_D": RC.get(cid),
    }


def write_json(p, obj):
    json.dump(obj, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def write_summary(d, recs):
    keys = list(recs[0].keys())
    with open(os.path.join(d, "summary.csv"), "w", newline="", encoding="utf-8") as g:
        w = csv.DictWriter(g, fieldnames=keys)
        w.writeheader()
        for r in recs:
            w.writerow(r)


def table(rows_):
    return "\n".join(["| 항목 | 값 |", "|---|---|"] + [f"| {a} | {b} |" for a, b in rows_])


def img_list(d):
    im = sorted(os.listdir(os.path.join(d, "images")))
    if not im:
        os.rmdir(os.path.join(d, "images"))
    return im


def fmt(x, n=1):
    return f"{x:,.{n}f}" if isinstance(x, (int, float)) else "-"


# ---------------------------------------------------------------- 12 points
IMG_POINT = {
    "S1_9": [("fig6_contour_S1_9.png", "contour_python.png"), ("fig9_3d_pressure_S1_9.png", "cfdpost_3d_pressure.png"),
             ("fig9_3d_velocity_S1_9.png", "cfdpost_3d_velocity.png")],
    "S3_4": [("fig6_contour_S3_4.png", "contour_python.png"), ("fig6_principle_S3_4.png", "principle_python.png"),
             ("fig9_3d_pressure_S3_4.png", "cfdpost_3d_pressure.png"), ("fig9_3d_velocity_S3_4.png", "cfdpost_3d_velocity.png"),
             ("post3d/S3_4_iso_slices.png", "cfdpost_iso_slices.png"), ("post3d/S3_4_iso_wall.png", "cfdpost_iso_wall.png"),
             ("post3d/S3_4_mesh_mid.png", "cfdpost_mesh_mid.png"), ("post3d/S3_4_p_mid.png", "cfdpost_pressure_mid.png"),
             ("post3d/S3_4_v_mid.png", "cfdpost_velocity_mid.png")],
    "S4_1": [("fig6_contour_S4_1.png", "contour_python.png")],
}
IMG_NOTE = ("`cfdpost_*.png` = CFD-Post(ANSYS) 화면, `contour_python.png`·`principle_python.png` = Fluent에서 뽑은 "
            "유동장 값을 Python으로 그린 그림")

for r in sorted(rows, key=lambda x: float(x["Re"])):
    cid = r["case"]
    if "uniform" in cid:
        continue
    v = case_values(cid)
    name = f"V0_{cid}_{v['T_C']}C_Re{rr(v['Re_D'])}"
    d = mk(name)
    files = copy_case_data(cid, d)
    for s_, n_ in IMG_POINT.get(cid, []):
        cp(os.path.join(R06, s_), os.path.join(d, "images"), n_)
    write_summary(d, [v])
    ok = abs(v["C_err_pct"]) <= 2.0
    verdict = (f"C 실험 {v['C_exp']:.4f} / CFD {v['C_cfd']:.4f}, 오차 {v['C_err_pct']:+.2f} % "
               f"({'±2 % 안' if ok else '±2 % 밖'})")
    write_json(os.path.join(d, "result.json"), {
        "case": cid, "verdict": "within_2pct" if ok else "outside_2pct", **v})
    write_json(os.path.join(d, "run_meta.json"), {
        "job": cid, "worker": "nowphil0529", "computer": "JAEPHIL", "ansys": "Fluent 2026 R1 (Student)",
        "date": DATE, "minutes": v["minutes"], "iterations": v["iterations"], "mesh": "medium (66,800 cells)",
        "params": {"rho": v["rho_kg_m3"], "mu": v["mu_Pa_s"], "U_in": v["U_m_s"], "inlet_profile": "parabolic"},
        "local_raw": {"case": rf"{RAW}\{cid}.cas.h5", "data": rf"{RAW}\{cid}.dat.h5"},
        "source_folder": r"C:\cfdwork\ied_v2", "github_bundle": "results/V0_golijanek_v2/"})
    ims = img_list(d)
    state = STATE_KO.get(v["state"], v["state"])
    if v["state"] == "oscillating":
        state += f", Δp 흔들림 {v['dp_std_pct']:.3f} %"
    title = f"V0 {cid} {v['T_C']} °C Re {rr(v['Re_D'])} Golijanek 오리피스 검증 결과"
    notes = []
    if v["recirc_len_D"] and v["recirc_len_D"] > 19.5:
        notes.append(f"- 재순환 영역이 하류 20D 출구까지 닿았다(구멍 뒤 {v['recirc_len_D']:.1f}D). "
                     + ("50D로 늘린 확인 계산에서 Δp 변화 −0.017 %, 재순환 길이 23.3D ([V0c4](../V0c4_하류길이_50D_S1_9_Re921/))."
                        if cid == "S1_9" else "이 점은 50D 확인을 하지 않았다(V4 남은 일)."))
    if v["state"] == "oscillating":
        notes.append("- 정상 SIMPLE 계산이 한 값으로 멈추지 않고 진동했다. 표의 Δp·C는 마지막 1,000번 평균이다.")
    if not ok:
        notes.append("- ±2 % 밖. Δp가 80~90 Pa로 작은 점이라 탭 단순화나 점도 값의 영향이 상대적으로 크다고 보지만 확인하지 않았다.")
    if cid == "S3_4":
        notes.append("- 격자 3단계 확인 점이다: [V0c1](../V0c1_격자수렴_S3_4_Re372/). 균일 입구 확인: [V0c3](../V0c3_입구분포_균일_S3_4_S1_9/).")
    if cid == "S1_9":
        notes.append("- 격자 3단계 [V0c2](../V0c2_격자수렴_S1_9_Re921/), 균일 입구 [V0c3](../V0c3_입구분포_균일_S3_4_S1_9/), "
                     "하류 50D [V0c4](../V0c4_하류길이_50D_S1_9_Re921/), 비정상 [V0c5](../V0c5_비정상_S1_9_Re921/) 확인 점이다.")
    if not ims:
        notes.append("- 이 점은 유동장 그림을 따로 찍지 않았다. 축·벽 값은 `axis.csv`, `wall.csv`에 있다.")
    md = f"""# {title}

{table([
    ("작업ID", f"V0 {cid}"),
    ("경우", f"온도 {v['T_C']} °C (시리즈 {cid[:2]}), 유량 {cid[3:]}번 Q {v['Q_L_s']:.4f} L/s, Re_D {v['Re_D']:.1f}"),
    ("해석 종류", "Fluent 2D 축대칭 층류 정상, 포물선 입구, 코너 탭 Δp → 유량계수 C (논문 Eq. 1)"),
    ("Fluent 입력", f"ρ {v['rho_kg_m3']} kg/m³, μ {v['mu_Pa_s']:.6g} Pa·s, U {v['U_m_s']:.5f} m/s"),
    ("메시", "medium, 첫 칸 0.1 mm, 66,800 셀 (mapped quad)"),
    ("올린 사람", WHO),
    ("해석한 날짜", f"{DATE} (계산 {fmt(v['minutes'],1)} 분, 반복 {v['iterations']:,}번)"),
    ("올린 날짜", "2026-12-11"),
    ("노트북 / ANSYS 버전", PC),
    ("돌린 방법", "작업자 시스템 이전, Fluent Python 저널로 직접 실행 (`scripts/fl_run_cases.py`)"),
    ("Δp", f"실험 {v['dp_exp_Pa']} Pa / CFD {v['dp_cfd_Pa']:.2f} Pa"),
    ("판정", verdict),
    ("반복 수렴", state),
    ("질량 보존", f"입구·출구 차이 {v['mass_imbalance_pct']:.1e} %" if v["mass_imbalance_pct"] is not None else "-"),
    ("재순환 길이", f"구멍 뒤 {v['recirc_len_D']:.1f}D" if v["recirc_len_D"] is not None else "-"),
    ("올린 파일", ", ".join(["summary.csv", "result.json", "run_meta.json"] + files + (["images/"] if ims else []))),
    ("원본 (올리지 않음)", f"JAEPHIL `{RAW}\\{cid}.cas.h5`, `.dat.h5`"),
])}

## 파일

- `summary.csv`: 이 점의 입력과 결과 한 줄
- `axis.csv`: 축(r = 0) 위 셀의 x, 속도, 압력 (Fluent export)
- `wall.csv`: 관 벽(r = 25 mm) 셀의 x, 압력 (Fluent export)
- `dp_history.csv`: 반복마다 탭 압력 p_up, p_dn과 Δp (Fluent report file에서 변환)
- `massflow.txt`: Fluent Flux Report (입구·출구 질량유량)
{('- `images/`: ' + IMG_NOTE) if ims else ''}

## 메모

{chr(10).join(notes) if notes else '- 특이 사항 없음.'}
"""
    open(os.path.join(d, "README.md"), "w", encoding="utf-8").write(md)
    index.append((f"V0 {cid}", title, f"{v['T_C']} °C, Q {v['Q_L_s']:.3f} L/s, Re {rr(v['Re_D'])}",
                  DATE, f"{verdict}. {STATE_KO.get(v['state'], v['state']).split(' (')[0]}", name))


# ---------------------------------------------------------------- common setup
name = "V0_해석설정_공통"
d = mk(name)
MS = os.path.join(SRC, "manual", "shots")
shots = [f for f in sorted(os.listdir(MS)) if f.endswith(".png") and f not in ("tmp.png", "layout_check.png")]
for f in shots:
    cp(os.path.join(MS, f), os.path.join(d, "images"))
for f in sorted(os.listdir(os.path.join(SRC, "shots"))):
    if f.endswith(".png"):
        cp(os.path.join(SRC, "shots", f), os.path.join(d, "images"), "geo_" + f)
for f in sorted(os.listdir(R03)):
    if f.startswith("medium_") and f.endswith(".png"):
        cp(os.path.join(R03, f), os.path.join(d, "images"), "mesh_" + f)
cp(os.path.join(R06, "fig9_3d_mesh.png"), os.path.join(d, "images"), "cfdpost_3d_mesh.png")
cp(os.path.join(SRC, "04_setup", "setup_params.json"), d)
md = f"""# V0 해석 설정 공통 (형상·메시·Fluent 설정 화면)

12점과 확인 계산이 모두 같이 쓰는 설정이다. 점마다 바뀌는 것은 ρ, μ, U(Named Expression `rho_in`, `mu_in`, `U_in`)뿐이다.

{table([
    ("작업ID", "V0 공통"),
    ("형상", "D 50 mm, d 25 mm (β 0.5), 구멍 길이 25 mm, 샤프 입구, 상류 30D, 하류 20D"),
    ("모델", "2D 축대칭, 층류, 정상, 비압축, 에너지식 없음. SIMPLE, 압력 2차, 운동량 2차 풍상"),
    ("경계", "Velocity Inlet (포물선 `u_inlet`), Pressure Outlet 0 Pa, 벽 no-slip, 탭 tap-up/tap-dn 벽 0.5 mm 구간"),
    ("초기화", "Standard (모두 0). 당시 보고서의 'Hybrid'는 잘못 적은 것"),
    ("메시 (본계산)", "medium, mapped quad, 첫 칸 0.1 mm, 66,800 셀, Skewness 최대 1.3×10⁻¹⁰"),
    ("올린 사람", WHO),
    ("화면 캡처 날짜", "2026-11-14 (설정 매뉴얼 작성 때)"),
    ("노트북 / ANSYS 버전", PC),
    ("올린 파일", "setup_params.json, images/"),
    ("원본 (올리지 않음)", r"JAEPHIL `C:\cfdwork\ied_v2\wb\ied_v2.wbpj`, `03_mesh\orifice_*.msh`, `05_solve\base_*.cas.h5`"),
])}

## 그림 (`images/`)

| 파일 앞머리 | 내용 |
|---|---|
| `geo_*` | SpaceClaim 형상, Workbench 프로젝트 화면 |
| `w01_*` | Workbench 프로젝트 |
| `m01_*` ~ `m13_*` | Meshing: 형상, 바디, Face Meshing, 변별 Sizing, 품질, Skewness |
| `n_*` | Named Selection (inlet, outlet, wall, wall-orifice, tap-up, tap-dn, axis) |
| `f00_*` ~ `f20_*` | Fluent: General, Models, Material, 경계조건, Named Expression, Methods, Controls, 잔차, Report, 초기화, 실행, 메시 품질 |
| `mesh_medium_*` | 본계산 메시 확대 그림 (전체, 상류, 탭, 구멍, 모서리, 하류) |
| `cfdpost_3d_mesh.png` | CFD-Post에서 회전시킨 3D 메시 |

설정 근거와 실제 Case 대조는 [../../results/V0_golijanek_v2/08_audit/](../../results/V0_golijanek_v2/08_audit/)와 [VALIDATION_SUMMARY.md](../../results/V0_golijanek_v2/VALIDATION_SUMMARY.md) 2·3절에 있다.
"""
open(os.path.join(d, "README.md"), "w", encoding="utf-8").write(md)
common = ("V0 공통", "V0 해석 설정 공통 (형상·메시·Fluent 설정 화면)", "12점·확인 계산 공통", "2026-11-14",
          "SpaceClaim·Meshing·Fluent 설정 화면과 medium 메시 그림", name)


# ---------------------------------------------------------------- grid checks
def grid_folder(tag, cid, name):
    d = mk(name)
    g = V["grid"][cid]
    recs = []
    for lvl, cells, first in (("coarse", 16740, 0.2), ("medium", 66800, 0.1), ("fine", 267200, 0.05)):
        run = cid if lvl == "medium" else f"{cid}_{lvl}"
        copy_case_data(run, d, prefix=f"{lvl}_")
        e = g[lvl]
        recs.append({"level": lvl, "first_cell_mm": first, "cells": cells, "dp_Pa": e["dp"], "C": e["C"],
                     "state": e["state"], "dp_std_Pa": e["std"], "iterations": e["iterations"],
                     "C_err_vs_exp_pct": (e["C"] / float(R[cid]["C_exp"]) - 1) * 100,
                     "mass_imbalance_pct": mass_imbalance(run)})
        for f in sorted(os.listdir(R03)):
            if f.startswith(lvl + "_") and f.endswith(".png"):
                cp(os.path.join(R03, f), os.path.join(d, "images"), "mesh_" + f)
    cp(os.path.join(R06, "fig7_grid.png"), os.path.join(d, "images"), "grid_python.png")
    write_summary(d, recs)
    write_json(os.path.join(d, "result.json"), {"case": cid, "levels": recs, "halfrange_pct": g["halfrange_pct"],
                                                 "fine_vs_medium_pct": g["fine_vs_medium_pct"]})
    rows_ = "\n".join(f"| {r['level']} | {r['first_cell_mm']} mm | {r['cells']:,} | {r['dp_Pa']:.2f} | {r['C']:.5f} | "
                      f"{r['C_err_vs_exp_pct']:+.2f} % | {STATE_KO.get(r['state'], r['state'])} (std {r['dp_std_Pa']:.3g} Pa) |"
                      for r in recs)
    return d, g, rows_


d, g, rows_ = grid_folder("V0c1", "S3_4", "V0c1_격자수렴_S3_4_Re372")
title = "V0c1 격자수렴 S3_4 Re 372 결과"
md = f"""# {title}

{table([
    ("작업ID", "V0c1"),
    ("경우", "S3_4 (35.1 °C, Re 372), 격자 3단계 coarse / medium / fine, 세분비 r = 2"),
    ("해석 종류", "Fluent 2D 축대칭 층류 정상, 같은 입력으로 격자만 바꿈"),
    ("올린 사람", WHO), ("해석한 날짜", DATE), ("올린 날짜", "2026-12-11"), ("노트북 / ANSYS 버전", PC),
    ("판정", f"C 반폭 ±{g['halfrange_pct']:.2f} %로 실험 차이(+1.2 %)보다 10배 작음 → 실용적으로 격자 독립. "
             "C가 올랐다 내려가 공식 GCI는 계산 못 함"),
    ("올린 파일", "summary.csv, result.json, <격자>_axis.csv, <격자>_wall.csv, <격자>_dp_history.csv, <격자>_massflow.txt, images/"),
    ("원본 (올리지 않음)", rf"JAEPHIL `{RAW}\S3_4_coarse.*.h5`, `S3_4.*.h5`, `S3_4_fine.*.h5`"),
])}

| 격자 | 첫 칸 | 셀 | Δp (Pa) | C | 실험 대비 | 반복 상태 |
|---|---|---|---|---|---|---|
{rows_}

- medium 값은 본계산 [V0_S3_4](../V0_S3_4_35.1C_Re372/)와 같은 계산이다.
- `images/mesh_<격자>_*.png`: 격자별 메시 확대 그림(Meshing 화면). `grid_python.png`: 두 점의 격자별 C (Python 그림, V0c2와 같은 그림).
"""
open(os.path.join(d, "README.md"), "w", encoding="utf-8").write(md)
index.append(("V0c1", title, "S3_4, coarse/medium/fine (0.2/0.1/0.05 mm)", DATE,
              f"C 0.7821 / 0.7830 / 0.7827, 반폭 ±{g['halfrange_pct']:.2f} % → 격자 독립", "V0c1_격자수렴_S3_4_Re372"))

d, g, rows_ = grid_folder("V0c2", "S1_9", "V0c2_격자수렴_S1_9_Re921")
title = "V0c2 격자수렴 S1_9 Re 921 결과"
md = f"""# {title}

{table([
    ("작업ID", "V0c2"),
    ("경우", "S1_9 (48.9 °C, Re 921), 격자 3단계 coarse / medium / fine, 세분비 r = 2"),
    ("해석 종류", "Fluent 2D 축대칭 층류 정상, 같은 입력으로 격자만 바꿈"),
    ("올린 사람", WHO), ("해석한 날짜", DATE), ("올린 날짜", "2026-12-11"), ("노트북 / ANSYS 버전", PC),
    ("판정", "단조 수렴, 겉보기 차수 p 1.05, C 외삽 0.8205, GCI_fine 0.47 %, GCI_medium 0.96 %. "
             "격자를 줄일수록 C가 실험에서 멀어짐 (medium +0.77 % → 외삽 +1.54 %)"),
    ("올린 파일", "summary.csv, result.json, <격자>_axis.csv, <격자>_wall.csv, <격자>_dp_history.csv, <격자>_massflow.txt, images/"),
    ("원본 (올리지 않음)", rf"JAEPHIL `{RAW}\S1_9_coarse.*.h5`, `S1_9.*.h5`, `S1_9_fine.*.h5`"),
])}

| 격자 | 첫 칸 | 셀 | Δp (Pa) | C | 실험 대비 | 반복 상태 |
|---|---|---|---|---|---|---|
{rows_}

GCI (Celik 2008), GCI 값은 2026-12-07 정리 때 계산:
```
ε32 = 0.81419 − 0.80752 = 0.00667,  ε21 = 0.81743 − 0.81419 = 0.00324
R = 0.485 (단조),  p = ln(ε32/ε21)/ln 2 = 1.05
C_ext = 0.8205,  GCI_fine = 0.47 %,  GCI_medium = 0.96 %
```

- 세 격자 모두 정상 계산이 진동했다(Δp 흔들림 6.9 → 3.8 → 0.15 Pa). 차수가 1 근처인 것은 진동 평균 때문일 수 있다.
- medium 값은 본계산 [V0_S1_9](../V0_S1_9_48.9C_Re921/)와 같은 계산이다.
"""
open(os.path.join(d, "README.md"), "w", encoding="utf-8").write(md)
index.append(("V0c2", title, "S1_9, coarse/medium/fine (0.2/0.1/0.05 mm)", DATE,
              "C 0.8075 / 0.8142 / 0.8174, GCI_medium 0.96 %. 격자 줄일수록 실험에서 멀어짐", "V0c2_격자수렴_S1_9_Re921"))

# ---------------------------------------------------------------- uniform inlet
name = "V0c3_입구분포_균일_S3_4_S1_9"
d = mk(name)
recs = []
for cid in ("S3_4", "S1_9"):
    run = cid + "_uniform"
    copy_case_data(run, d, prefix=f"{cid}_uniform_")
    v, hc = case_values(run), V["handcheck"]
    recs.append({**v, "dp_parabolic_Pa": V["inlet"][cid]["par"], "dp_change_pct": V["inlet"][cid]["diff_pct"],
                 "uc_over_2U_upstream": hc.get(run, {}).get("uc_over_2U")})
write_summary(d, recs)
write_json(os.path.join(d, "result.json"), {"inlet": V["inlet"], "handcheck": V["handcheck"]})
title = "V0c3 입구분포 균일 S3_4·S1_9 결과"
md = f"""# {title}

{table([
    ("작업ID", "V0c3"),
    ("경우", "입구 속도 분포 포물선(완전발달) → 균일. S3_4 (Re 372), S1_9 (Re 921)"),
    ("해석 종류", "Fluent 2D 축대칭 층류 정상, medium 격자"),
    ("올린 사람", WHO), ("해석한 날짜", DATE), ("올린 날짜", "2026-12-11"), ("노트북 / ANSYS 버전", PC),
    ("판정", f"Δp 변화 Re 372 {V['inlet']['S3_4']['diff_pct']:+.3f} %, Re 921 {V['inlet']['S1_9']['diff_pct']:+.2f} %. "
             "층류 발달 길이 ≈ 0.05·Re·D: Re 372는 약 19D < 상류 30D라 영향 없음, Re 921은 약 46D > 30D라 영향 있음"),
    ("올린 파일", "summary.csv, result.json, <점>_uniform_axis.csv, _wall.csv, _dp_history.csv, _massflow.txt"),
    ("원본 (올리지 않음)", rf"JAEPHIL `{RAW}\S3_4_uniform.*.h5`, `S1_9_uniform.*.h5`"),
])}

| 점 | Δp 포물선 (Pa) | Δp 균일 (Pa) | 변화 | 판 1D 앞 축 속도 u/2U (균일) |
|---|---|---|---|---|
""" + "\n".join(f"| {r['case'][:4]} | {r['dp_parabolic_Pa']:.2f} | {r['dp_cfd_Pa']:.2f} | {r['dp_change_pct']:+.3f} % | " + 
                (f"{r['uc_over_2U_upstream']:.4f} |" if r['uc_over_2U_upstream'] else "- (계산 안 함) |") for r in recs) + """

- u/2U = 1이면 판 1D 앞에서 완전발달 포물선이다. S1_9 균일 입구는 0.953으로 아직 덜 발달했다.
- 그림은 따로 찍지 않았다.
"""
open(os.path.join(d, "README.md"), "w", encoding="utf-8").write(md)
index.append(("V0c3", title, "포물선 → 균일 입구, S3_4·S1_9", DATE,
              f"Δp {V['inlet']['S3_4']['diff_pct']:+.3f} % (Re 372), {V['inlet']['S1_9']['diff_pct']:+.2f} % (Re 921)", name))

# ---------------------------------------------------------------- 50D outlet
name = "V0c4_하류길이_50D_S1_9_Re921"
d = mk(name)
copy_case_data("S1_9_medium_long50D", d)
o = V["outlet"]
write_summary(d, [{"case": "S1_9_medium_long50D", "outlet_D": 50, "cells": 126800, "dp_20D_Pa": o["dp20"],
                   "dp_50D_Pa": o["dp50"], "dp_change_pct": o["diff_pct"], "recirc_len_20D_domain_D": RC.get("S1_9"),
                   "recirc_len_50D_domain_D": V.get("recirc_long"), "mass_imbalance_pct": mass_imbalance("S1_9_medium_long50D")}])
write_json(os.path.join(d, "result.json"), {"outlet": o, "recirc_long_D": V.get("recirc_long")})
title = "V0c4 하류길이 50D S1_9 Re 921 결과"
md = f"""# {title}

{table([
    ("작업ID", "V0c4"),
    ("경우", "S1_9 (Re 921), 하류 직관 20D → 50D, medium 격자 (126,800 셀)"),
    ("해석 종류", "Fluent 2D 축대칭 층류 정상"),
    ("올린 사람", WHO), ("해석한 날짜", DATE), ("올린 날짜", "2026-12-11"), ("노트북 / ANSYS 버전", PC),
    ("판정", f"Δp 20D {o['dp20']:.2f} Pa → 50D {o['dp50']:.2f} Pa ({o['diff_pct']:+.3f} %). "
             f"재순환 길이 {V.get('recirc_long'):.1f}D로 20D 출구에 닿지만 탭 차압 영향은 작음"),
    ("올린 파일", "summary.csv, result.json, axis.csv, wall.csv, dp_history.csv, massflow.txt"),
    ("원본 (올리지 않음)", rf"JAEPHIL `{RAW}\S1_9_medium_long50D.*.h5`, `C:\cfdwork\ied_v2\03_mesh\orifice_medium_long50D.msh`"),
])}

- 남은 일: S2_9 (Re 806)도 20D 영역에서 재순환이 출구에 닿았지만 50D 확인을 하지 않았다.
- 그림은 따로 찍지 않았다.
"""
open(os.path.join(d, "README.md"), "w", encoding="utf-8").write(md)
index.append(("V0c4", title, "S1_9, 하류 20D → 50D", DATE,
              f"Δp {o['diff_pct']:+.3f} %, 재순환 {V.get('recirc_long'):.1f}D", name))

# ---------------------------------------------------------------- transient
name = "V0c5_비정상_S1_9_Re921"
d = mk(name)
with open(os.path.join(d, "transient_history.csv"), "w", newline="", encoding="utf-8") as g_:
    w = csv.writer(g_)
    w.writerow(["time_step", "flow_time_s", "p_tap_up_Pa", "p_tap_dn_Pa", "dp_Pa"])
    for line in open(os.path.join(R05, "trans_S1_9.out"), encoding="utf-8", errors="ignore"):
        p = line.split()
        if len(p) >= 4 and p[0].isdigit():
            w.writerow([p[0], p[3], p[1], p[2], float(p[1]) - float(p[2])])
cp(os.path.join(R06, "fig7_transient.png"), os.path.join(d, "images"), "transient_python.png")
t = V["transient"]
write_summary(d, [{"case": "S1_9_transient", "dt_s": t["dt"], "steps": t["steps"], "t_end_s": t["t_end"],
                   "iters_per_step": 15, "dp_mean_2nd_half_Pa": t["mean_2nd_half"], "dp_std_Pa": t["std"],
                   "dp_steady_mean_Pa": t["steady_mean"], "diff_pct": t["diff_pct"]}])
write_json(os.path.join(d, "result.json"), t)
title = "V0c5 비정상 S1_9 Re 921 결과"
md = f"""# {title}

{table([
    ("작업ID", "V0c5"),
    ("경우", "S1_9 (Re 921), 정상 SIMPLE이 진동한 점을 비정상으로 다시 풂. Δt 0.002 s × 1,000 스텝 = 2 s, 스텝당 15번 반복"),
    ("해석 종류", "Fluent 2D 축대칭 층류 비정상 (정상 해에서 시작), medium 격자"),
    ("올린 사람", WHO), ("해석한 날짜", DATE), ("올린 날짜", "2026-12-11"), ("노트북 / ANSYS 버전", PC),
    ("판정", f"뒤 절반 시간 평균 Δp {t['mean_2nd_half']:.2f} Pa vs 정상 진동 평균 {t['steady_mean']:.2f} Pa ({t['diff_pct']:+.3f} %) → 진동 평균을 써도 됨"),
    ("올린 파일", "summary.csv, result.json, transient_history.csv, images/transient_python.png"),
    ("원본 (올리지 않음)", rf"JAEPHIL `{RAW}\S1_9_transient.*.h5`"),
])}

- 한계: Δt 1개, 2 s뿐이다(유체가 영역을 지나는 시간 약 10 s보다 짧음). 감사 문서의 Major 항목(V3)으로 남아 있다.
- `transient_python.png`: Fluent report file 값을 Python으로 그린 Δp 시간 기록.
"""
open(os.path.join(d, "README.md"), "w", encoding="utf-8").write(md)
index.append(("V0c5", title, "S1_9, 비정상 Δt 0.002 s, 2 s", DATE, f"시간 평균 Δp 정상 대비 {t['diff_pct']:+.3f} %", name))

# ---------------------------------------------------------------- summary
name = "V0_결과모음"
d = mk(name)
for f in ("results.csv", "verify.json", "recirculation.json"):
    cp(os.path.join(R06, f), d)
for f in ("fig6_C_Re.png", "fig6_C_error.png", "fig6_axis_velocity_all.png", "fig6_wall_pressure_all.png",
          "fig6_convergence.png", "fig6_recirculation.png"):
    cp(os.path.join(R06, f), os.path.join(d, "images"), f.replace("fig6_", "") .replace(".png", "_python.png"))
pts = sorted([r for r in rows if "uniform" not in r["case"]], key=lambda x: float(x["Re"]))
tab = "\n".join(f"| [{r['case']}](../V0_{r['case']}_{TEMP[r['case'][:2]]}C_Re{rr(r['Re'])}/) | {TEMP[r['case'][:2]]} °C | "
                f"{float(r['Re']):.0f} | {r['dp_exp_Pa']} | {float(r['dp_cfd_Pa']):.1f} | {r['C_exp']} | {r['C_cfd']} | "
                f"{float(r['C_err_pct']):+.2f} % | {'수렴' if r['state']=='converged' else '진동'} |" for r in pts)
title = "V0 결과모음 Golijanek 12점"
md = f"""# {title}

{table([
    ("작업ID", "V0 결과모음"),
    ("경우", "논문 Table 1의 4 온도 × 3 유량 = 12점 (Re_D 122 ~ 921)"),
    ("올린 사람", WHO), ("해석한 날짜", DATE), ("올린 날짜", "2026-12-11"),
    ("판정", "C 오차 +0.64 ~ +2.10 %, 평균 +1.25 %, 12점 중 10점이 ±2 % 안. 12점 모두 CFD C가 실험보다 높음. "
             "Re 450 ~ 950 평균 C 0.809 (논문 0.8036)"),
    ("올린 파일", "results.csv, verify.json, recirculation.json, images/ (Python 그림)"),
])}

| 점 | 온도 | Re | Δp 실험 (Pa) | Δp CFD (Pa) | C 실험 | C CFD | C 오차 | 반복 |
|---|---|---|---|---|---|---|---|---|
{tab}

- 기준 밖: S3_1 +2.04 %, S1_1 +2.10 % (Δp 80 ~ 90 Pa로 작은 점).
- Re 509 이상 5점은 정상 계산이 진동해 평균값을 썼고, 격자 오차가 약 1 % 남아 있다 ([V0c2](../V0c2_격자수렴_S1_9_Re921/)).
- 남은 일: 36점 중 24점(V1), 높은 Re 격자 수렴(V2), 비정상 시간 해상도(V3), S2_9 하류 길이·상류 길이(V4).
- `recirculation.json`: [점, Re, 구멍 뒤 재순환 길이 (D 단위)]. 19.9D는 20D 출구에 닿은 값.
"""
open(os.path.join(d, "README.md"), "w", encoding="utf-8").write(md)
summary_row = ("V0 결과모음", title, "12점 표, C–Re, 오차, 축 속도, 벽 압력, 수렴, 재순환 그림", DATE,
               "C 오차 +0.64 ~ +2.10 % (평균 +1.25 %), 12점 중 10점 ±2 % 안", name)

# ---------------------------------------------------------------- index
lines = "\n".join(f"| {a} | {b} | {c} | {WHO} | {e} | {f} | [{g}]({g}/) |"
                  for a, b, c, e, f, g in [summary_row, common] + index)
md = f"""# ANSYS 분석 결과

IED 오리피스 연구의 ANSYS 해석 결과를 케이스별로 모으는 폴더다. 지금은 Golijanek(2023) 검증(V0)만 있다.

- 대상 논문: Golijanek-Jędrzejczyk & Mrowiec, *Scientific Reports* 13, 15411 (2023). 원통형 오리피스(β = 0.5) 층류 실험.
- 원래 묶음 폴더: [../results/V0_golijanek_v2/](../results/V0_golijanek_v2/) (보고서, 스크립트, 감사 문서 포함). 전체 정리: [VALIDATION_SUMMARY.md](../results/V0_golijanek_v2/VALIDATION_SUMMARY.md)
- 케이스마다 `<작업ID>_<경우>/` 폴더 하나. 안의 `README.md` 첫 표에 작업ID, 경우, 올린 사람, 날짜, 노트북·버전, 판정, 원본 위치를 적는다.
- 결과 원본(Fluent .cas/.dat .h5, .msh, Workbench 프로젝트 wb/, 유동장 전체 *_field.csv)은 올리지 않는다. 위치는 각 README의 "원본" 줄에 적었다. JAEPHIL 노트북 `C:\\cfdwork\\ied_v2`를 지우지 않는다.
- 그림은 이미 있던 것만 옮겼다. `cfdpost_*`·Meshing·Fluent 화면 = ANSYS 그림, `*_python.png` = Fluent 값으로 그린 Python 그림. 유동장 그림은 S1_9, S3_4, S4_1 세 점에만 있다.
- 다른 사람의 결과 폴더는 고치지 않는다. 다시 돌린 결과는 `_재해석2`를 붙인 새 폴더에 둔다.

## 결과 목록

결과를 올릴 때마다 아래 표에 한 줄을 추가한다.

| 작업ID | 결과 제목 | 경우 | 올린 사람 | 날짜 | 판정 요약 | 폴더 |
|---|---|---|---|---|---|---|
{lines}
"""
open(os.path.join(DST, "README.md"), "w", encoding="utf-8").write(md)
print("folders:", len(index) + 2)
