# ANSYS 해석 계획과 작업 현황 (WP1: 오리피스 입구 모서리 3종 × 오일 온도 9점)

- 정리한 날: 2026-12-08
- 이 문서를 읽고 해석하는 사람(팀원, 팀원 노트북의 Claude Code 세션)은 **0절 규칙을 똑같이 따른다.**
- 형상·치수·탭 위치의 근거: [docs/WP1_형상/README.md](../WP1_형상/README.md). 전체 일정: [docs/FINAL_PLAN.md](../FINAL_PLAN.md).
- **돌릴 ANSYS 해석은 27개(4절 D01~D27)뿐이다.** 검증(V0, 12점)은 11/06에 끝났고 다시 돌리지 않는다.

---

## 0. 작업 규칙 (모든 작업자 공통)

해석은 두 가지 방법으로 돌릴 수 있다. **어느 쪽이든 4절 작업 표에 먼저 자리를 잡는다.** 이 표가 "누가 무엇을 하는지"의 기준이다.

| 방법 | 누가 ANSYS를 돌리나 | 결과가 쌓이는 곳 |
|---|---|---|
| 대기열 (queue, 기본) | 작업자 노트북들이 자동으로 ([WORKER_GUIDE.md](../WORKER_GUIDE.md)). 분배는 4.1절 | `results/<작업 id>/` (작업자가 자동 커밋) |
| 직접 | 자리를 잡은 사람이 자기 노트북에서 같은 스크립트를 손으로 실행 (0.4절) | `results/<작업 id>/` (본인이 커밋) |

두 방법 모두 **같은 스크립트**(Workbench 경로, 2절)로 돌린다. 그래서 어느 노트북에서 돌려도 결과 형식이 같다.

### 0.1 진행 표시

4절 작업 표의 "상태" 칸은 아래 넷 중 하나다.

| 표시 | 뜻 | 다른 사람이 잡아도 되나 |
|---|---|---|
| `[ ]` | 시작 전 | **된다** (선행 작업이 모두 `[x]`일 때만) |
| `[해석중] 이름 MM-DD HH:MM (직접)` 또는 `(queue)` | 누군가 돌리는 중 | 안 된다 |
| `[x] 이름 MM-DD 커밋해시` | `results/<작업 id>/`가 origin/main에 올라간 것을 확인함 | 안 된다 (끝남) |
| `[실패] 이름 이유` | 돌렸지만 문제가 생김 | 안 된다. 원인을 확인한 뒤 담당자가 `[ ]`로 되돌린다 |

### 0.2 작업 id 규칙

- 작업 id = `<작업ID>_<형상>_T<온도>` (예: `D01_sharp_T00`, `D14_chamfer_T20`). 대기열 `group`은 작업ID(`D01`).
- 작업 파일은 이미 만들어져 있다: `jobs_src/WP1_edges/<작업 id>.json` (만드는 스크립트: `scripts/WP1_edges/make_jobs.py`). **손으로 고치지 않는다.**

### 0.3 시작할 때 (순서를 바꾸지 않는다)

**1단계: 표에 자리 잡기**

```powershell
cd C:\cfdwork\IEDIED-REDRED-GREENGREEN
git pull --rebase origin main
```
1. 4절 표에서 상태가 `[ ]`이고 선행 작업이 `[x]`인 행을 고른다. 여러 행을 한 번에 잡아도 된다(예: D01~D04).
2. 대기열 현황(`queue` 브랜치 `STATUS.md`)에 그 id가 이미 있으면 다른 사람이 넣은 것이므로 잡지 않는다.
3. 그 행의 상태를 `[해석중] 이름 MM-DD HH:MM (직접)` 또는 `(queue)`로 바꾼다. **이 파일의 그 줄만** 바꾼다.
4. 바로 올린다.
   ```powershell
   git add docs/해석계획/ANSYS_해석계획.md
   git commit -m "Claim D01-D04"
   git pull --rebase origin main
   git push origin main
   ```
5. `git pull --rebase`에서 이 파일이 충돌하면 다른 사람이 먼저 잡은 것이다. `git rebase --abort` → `git fetch origin` → `git reset --hard origin/main` (아직 결과 파일이 없을 때만) → 1번부터 다시.

**2단계: push가 성공한 뒤에만 해석을 시작한다**

- 대기열: `powershell -ExecutionPolicy Bypass -File system\add_jobs.ps1 -Path jobs_src\WP1_edges\D01_sharp_T00.json,jobs_src\WP1_edges\D02_sharp_T05.json`
  - **표에 적은 id만 넣는다.** 작업자 노트북 중 비어 있는 것이 가져간다.
- 직접: 0.4절.

**금지**
- 표에 자기 이름으로 `[해석중]`이 올라가지 않은 행을 돌리거나 대기열에 넣지 않는다.
- 대기열에 이미 있는 id를 직접 돌리지 않는다.

### 0.4 직접 돌리는 방법 (대기열을 안 쓸 때)

같은 노트북에서 작업자를 켜 두었다면 먼저 끈다(학생판은 ANSYS 세션 하나). PowerShell 창 하나에서:

```powershell
cd C:\cfdwork\IEDIED-REDRED-GREENGREEN
git pull --rebase origin main
$env:CAE_ANSYS_ROOT = 'C:\Program Files\ANSYS Inc\ANSYS Student\v261'    # 2025 R2면 v252
$env:CAE_ANSYS_CODE = '261'                                                # 2025 R2면 252
$env:CAE_ANSYS_NAME = '2026 R1'                                            # 2025 R2면 '2025 R2'
$id = 'D01_sharp_T00'
powershell -ExecutionPolicy Bypass -File scripts\WP1_edges\run_wp1_job.ps1 -JobFile "jobs_src\WP1_edges\$id.json" -OutDir "results\$id" -WorkDir "C:\cfdwork\wp1\$id"
```

- 30분 안팎 걸린다. 화면에 창이 안 떠도 정상이다(Workbench 일괄 실행).
- 끝나면 `results\<id>\notes.md` 첫 줄과 "결과" 줄을 본다. 실패하면 같은 폴더의 `wb.log` → `sc_geometry.log` → `wb_mesh.log` → `fl_setup.log` → `fl_solve.log` 순서로 어디서 멈췄는지 본다.
- Workbench 프로젝트는 `C:\cfdwork\wp1\<id>\case\wb\wp1.wbpj`에 남는다. 지우지 않는다(나중에 캡처, Case & Data).

### 0.5 끝났을 때

1. 대기열: 작업자가 `results/<id>/`를 자동으로 커밋한다. 직접: 본인이 올린다.
   ```powershell
   git add "results\D01_sharp_T00"
   git commit -m "Result D01_sharp_T00: <한 줄 요약> - <이름>"
   git pull --rebase origin main
   git push origin main
   ```
2. 확인: `results/<id>/result.json`의 `status`가 `Done`이고 `notes.md`의 Cd가 0.3~1.2 사이인지 본다.
3. 확인되면 상태를 `[x] 이름 MM-DD 커밋해시`로 바꾸고 0.3절 4번과 같은 순서로 올린다(`"Done D01"`).
4. 문제가 생기면 `[실패] 이름 이유`로 바꿔 올린다. 결과 폴더(로그 포함)는 남긴다.
5. `[해석중]`으로 24시간 넘게 바뀌지 않은 행은 임의로 가져가지 말고 그 사람에게 먼저 묻는다.

### 0.6 항상 지킬 것

- 조건(형상, 유량, 물성, 격자 규칙, 수렴 기준)은 바꾸지 않는다. 바꿔야 하면 먼저 담당자에게 묻는다.
- `.cas.h5`, `.dat.h5`, `.msh`, `.wbpj`와 프로젝트 폴더는 올리지 않는다(작업자 노트북에 남긴다).
- 계산하지 않은 값을 결과처럼 쓰지 않는다.
- 사용자 이름이 한글인 노트북은 `TEMP`, `TMP`를 `C:\cfdwork\tmp`로 한다(스크립트가 자동으로 바꾼다).

---

## 1. 확정 조건

| 항목 | 값 | 근거 |
|---|---|---|
| 형상 | 챔버 Ø40 × 40 → 통로 Ø4 × 120 → 오리피스 Ø2 × 2 → 챔버 Ø40 × 200 (mm), 2D 축대칭 | [WP1_형상/README.md](../WP1_형상/README.md) |
| 입구 모서리 | 샤프 / 챔퍼 45° 0.4 mm / 라운드 R0.4 mm (0.2d) | 같은 문서 |
| 유량 | Q = 39.1 mL/s, **모든 케이스 같음** (피스톤 0.0344 m/s × 환형 면적 1,135.9 mm²) | 중간 보고서 |
| 오일 | Castrol Fork Oil 10W, 온도마다 ρ, μ 상수 (아래 표) | `make_jobs.py` (ASTM D1250, Walther) |
| 결과 | Δp_tap (코너 탭 차압) → Cd = Q / (A_o √(2Δp/ρ)), 감쇠력 F = Δp_tap × A_ann | 같은 문서 5절 |
| 모델 | 정상, 층류, 비압축, 에너지식 없음 | Re_D 152~830, V0 검증과 같은 범위 |

| T (°C) | 0 | 5 | 10 | 15 | 20 | 25 | 30 | 35 | 40 |
|---|---|---|---|---|---|---|---|---|---|
| ρ (kg/m³) | 889.3 | 886.2 | 883.1 | 880.0 | 876.9 | 873.7 | 870.6 | 867.5 | 864.3 |
| μ (Pa·s) | 0.07269 | 0.05528 | 0.04289 | 0.03389 | 0.02721 | 0.02218 | 0.01833 | 0.01533 | 0.01296 |
| Re_D (통로) | 152 | 200 | 256 | 323 | 401 | 490 | 591 | 704 | 830 |

---

## 2. 해석 경로 (Workbench, 스크립트가 전부 한다)

작업 하나 = Workbench 프로젝트 하나. `run_wp1_job.ps1` → `RunWB2 -B -R wp1_wb.wbjn`.

| 단계 | 스크립트 (`scripts/WP1_edges/`) | 하는 일 |
|---|---|---|
| Geometry | `sc_wp1_geometry.py` | SpaceClaim에서 2D 면(사각 면 32~39개)과 Named Selection 10개 |
| Mesh | `wb_wp1_mesh.py` | 매핑 사각형, 선 분할 수 + 편향. 첫 칸 0.008 mm, 셀 약 10만~12만 |
| Setup | `fl_wp1_setup.py` | 축대칭·층류, 재료 oil, Coupled, 2차. Named Expression: dp_tap, Cd, F_damp, Re_D (출력 파라미터) |
| Solution | `fl_wp1_solve.py` | 50회씩 반복, Δp_tap 변화 ≤ 1e-5이면 멈춤 (최소 300, 최대 5,000회). 결과·CSV·Case & Data 저장 |

결과 폴더 `results/<id>/`에 남는 것:
- 수치: `result.json`, `summary.csv`, `notes.md`
- 수렴: `iterations.csv`(50회마다 Δp), `dp_history.out`(매 반복 Δp·Cd), `residuals.csv`(매 반복 잔차)
- 분포: `axis.csv`, `walls.csv`, `outlet.csv` (절점 x, r, 압력, 속도)
- Fluent 그림(`img/`): 속도(색 범위 0~26 m/s 고정, 모든 케이스 같음), 압력, 유선(stream function)을 오리피스·모서리 확대·하류 시점으로. 축 대칭으로 거울상
- 메시 그림(`img/mesh_*.png`): 40 °C 작업(D09, D18, D27)만
- 로그: `wb.log`, `sc_geometry.log`, `wb_mesh.log`, `fl_setup.log`, `fl_solve.log`

---

## 3. 예상 시간

- 한 작업 약 30분(Workbench 시작·메시 수 분 + Fluent). Re가 높을수록(40 °C 쪽) 반복이 많다.
- 노트북 5대가 동시에 돌리면 27개가 약 3시간.

---

## 4. 작업 현황

선행 작업이 모두 `[x]`인 행만 시작한다. **D09(샤프 40 °C)가 Workbench 경로 시험이다.** D09가 끝나 결과를 확인하기 전에는 다른 행을 시작하지 않는다.

| 작업ID | 형상 | T (°C) | 작업 id | 선행 | 상태 |
|---|---|---|---|---|---|
| D09 | 샤프 | 40 | `D09_sharp_T40` (시험은 `wp1_sharp_T40`으로 돌림) | - | [x] nowphil0529 12-08 b6595ed |
| D01 | 샤프 | 0 | `D01_sharp_T00` | D09 | [x] seongbina02-jpg 12-08 05e74c5 |
| D02 | 샤프 | 5 | `D02_sharp_T05` | D09 | [x] sungpil2da 12-08 6f42c93 |
| D03 | 샤프 | 10 | `D03_sharp_T10` | D09 | [x] seongbina02-jpg 12-08 316de61 |
| D04 | 샤프 | 15 | `D04_sharp_T15` | D09 | [x] sungpil2da 12-08 51f189a |
| D05 | 샤프 | 20 | `D05_sharp_T20` | D09 | [x] nowphil0529 12-08 5310b38 |
| D06 | 샤프 | 25 | `D06_sharp_T25` | D09 | [x] 진동 3회 평균 (Cd 0.826, F 112.6 N, 변동 0.6~1.3 %) 12-09 8676905 |
| D07 | 샤프 | 30 | `D07_sharp_T30` | D09 | [x] nowphil0529-2 12-08 9de8935 |
| D08 | 샤프 | 35 | `D08_sharp_T35` | D09 | [x] nowphil0529 12-08 a581ba7 |
| D10 | 챔퍼 | 0 | `D10_chamfer_T00` | D09 | [x] sungpil2da 12-09 7f4a4d1 |
| D11 | 챔퍼 | 5 | `D11_chamfer_T05` | D09 | [x] sungpil2da 12-09 ea15d0e |
| D12 | 챔퍼 | 10 | `D12_chamfer_T10` | D09 | [x] uirim9-star 12-09 c2d7ccf |
| D13 | 챔퍼 | 15 | `D13_chamfer_T15` | D09 | [x] nowphil0529-2 12-09 bdb7728 |
| D14 | 챔퍼 | 20 | `D14_chamfer_T20` | D09 | [x] seongbina02-jpg 12-08 f49c15c |
| D15 | 챔퍼 | 25 | `D15_chamfer_T25` | D09 | [x] uirim9-star 12-09 e48a369 |
| D16 | 챔퍼 | 30 | `D16_chamfer_T30` | D09 | [x] nowphil0529 12-09 73c5446 |
| D17 | 챔퍼 | 35 | `D17_chamfer_T35` | D09 | [x] uirim9-star 12-09 1f6c5e0 |
| D18 | 챔퍼 | 40 | `D18_chamfer_T40` | D09 | [x] sungpil2da 12-08 bba460b |
| D19 | 라운드 | 0 | `D19_round_T00` | D09 | [x] nowphil0529 12-09 0f96f82 |
| D20 | 라운드 | 5 | `D20_round_T05` | D09 | [x] uirim9-star 12-09 8ce5211 |
| D21 | 라운드 | 10 | `D21_round_T10` | D09 | [x] nowphil0529 12-09 93cbe4b |
| D22 | 라운드 | 15 | `D22_round_T15` | D09 | [x] uirim9-star 12-09 7d570a4 |
| D23 | 라운드 | 20 | `D23_round_T20` | D09 | [x] nowphil0529-2 12-08 293dbd2 |
| D24 | 라운드 | 25 | `D24_round_T25` | D09 | [x] nowphil0529 12-09 39d826c |
| D25 | 라운드 | 30 | `D25_round_T30` | D09 | [x] uirim9-star 12-09 0d469e8 |
| D26 | 라운드 | 35 | `D26_round_T35` | D09 | [x] nowphil0529-2 12-09 0f59b17 |
| D27 | 라운드 | 40 | `D27_round_T40` | D09 | [x] seongbina02-jpg 12-08 cd9f9a1 |
| M00 | 샤프 격자 확인(GCI): 격자 수준 0.7·1.4 × 0 °C·40 °C, 2025 R2 (수준 1.0은 D01·D09 결과 사용) | 0, 40 | `D01_sharp_T00_L07_v252` 외 3개 → `results/PC705_v252/GCI/` | D01, D09 | [x] PC705 12-09 ed52282 |
| S01 | 27개 모으기: F(T)·Cd(T) 곡선 3개, 극대·극소 위치, 지표 후보 → **팀이 지표 결정** (해석 없음, 맥북) | - | - | D01~D27 | [ ] |

### 4.1 노트북 분배 (12/8 결정)

한 형상의 온도 9점(= F(T) 곡선 하나)은 **같은 ANSYS 버전**으로 계산한다. 버전 차이가 온도 효과처럼 보이지 않게 하려는 것이다.
작업 파일의 `needs.ansys_versions`로 정해져 있어서, 대기열에 넣으면 그 버전 노트북만 가져간다.

| 형상 | 작업 | ANSYS | 가져가는 노트북 |
|---|---|---|---|
| 샤프 | D01~D09 | 2026 R1 | nowphil0529, nowphil0529-2, sungpil2da, seongbina02-jpg 중 비어 있는 것 |
| 챔퍼 | D10~D18 | 2026 R1 | 위와 같음 |
| 라운드 | D19~D27 | 2026 R1 (12/8 변경, 원래 2025 R2) | 샤프·챔퍼와 같음 |

- 노트북 한 대를 콕 집어 정하지는 않는다. 같은 버전 노트북 중 먼저 비는 쪽이 가져가므로, 한 대가 실패하거나 꺼져도 다른 노트북이 이어받는다.
- 실패하면 2번까지 다시 시도한다(`max_retries` 2). 계속 실패하면 원인을 확인하고, 라운드가 2025 R2에서만 실패하면 9점 모두 2026 R1로 옮긴다.
- **12/8 변경:** 2025 R2 작업자가 멈추고(yuun28848-hub의 D19 40분 무응답, KBG0503 꺼짐) 라운드 D27을 2026 R1로 직접 실행해 수렴했다. 그래서 라운드 9점을 모두 2026 R1로 옮겼다. 세 형상이 같은 버전이 된다.
- 대기열에 넣는 것은 맥북(관리자)이 한다. 팀원은 작업자를 켜 두기만 하면 된다.

### 4.2 진행 현황 보기

맥북에서 `python3 scripts/tools/ied_status.py` → 작업마다 상태(대기/계산중/완료/실패), 노트북, **단계**(1/4 형상 → 2/4 메시 → 3/4 설정 → 4/4 계산, 반복 수와 Δp), 경과 시간, 끝난 작업의 Cd와 F를 보여 준다.
단계는 각 작업이 `progress` 브랜치에 3분마다 올린다(`run_wp1_job.ps1`).

## 5. 하지 않는 것 (12/8 결정)

- 검증 나머지 24점(V01), 격자 확인(M00), 비정상·영역 확인: 27개 결과를 본 뒤 필요할 때만 다시 정한다.
- V0 검증 12점은 끝난 결과를 그대로 쓴다: [results/V0_golijanek_v2](../../results/V0_golijanek_v2/README.md).
