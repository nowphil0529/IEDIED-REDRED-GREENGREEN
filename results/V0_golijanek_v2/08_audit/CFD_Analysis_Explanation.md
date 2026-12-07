# 오리피스 층류 CFD 해석 설명서 (CFD Analysis Explanation)

대상: `C:\cfdwork\ied_v2` — Golijanek-Jędrzejczyk & Mrowiec, *Sci. Rep.* 13:15411 (2023) 원통형 오리피스(β = 0.5) 층류 실험의 CFD 검증
함께 보는 파일: `CFD_Actual_Setup_Audit.xlsx` (같은 폴더). 이 문서의 모든 값은 그 엑셀의 근거 열(Evidence)로 추적할 수 있습니다.
작성일: 2026-11-14. 기존 코드·Case·Data는 수정하지 않았고 새 계산도 하지 않았습니다(읽기 전용 감사).

---

## 0. 한눈에 보기

| 항목 | 내용 |
|---|---|
| 무엇을 풀었나 | 2D 축대칭(axisymmetric), 비압축(incompressible), 층류(laminar), 정상(steady) Navier–Stokes. 에너지식(energy equation) 없음 |
| 무엇을 비교했나 | 판 앞뒤 corner-tap 차압 Δp → 유량계수(discharge coefficient) C, 논문 실험 12점 |
| 결과 | C_CFD가 실험보다 +0.64 ~ +2.10 % (평균 +1.25 %), 12점 중 10점 ±2 % 이내. Re 450–950 평균 C = 0.8093 (논문 0.8036, +0.70 %) |
| 설정표 행 수 | 103행: CONFIRMED 77, REVIEW REQUIRED 10, N/A 10, MISMATCH 2, UNKNOWN 2, PARTIAL 1, INTENDED ONLY 1 |
| Critical 문제 | 없음 |
| Major 문제 | 4건: 고Re 정상해 미수렴, 출구 역류, 격자 독립성 방법, 비정상 확인 계산의 시간 해상도 |

**도구에 대한 정정.** 요청서에는 "Python/PyFluent"라고 되어 있지만, 프로젝트 어디에도 외부 PyFluent(`ansys-fluent-core`) import가 없습니다. 실제로는 Fluent 2026 R1 **내부** Python 저널(in-process journal, `solver` 객체의 settings API)을 `/file/read-journal`로 실행했습니다. 설정 API의 이름 체계는 PyFluent와 같은 계열이지만 실행 방식이 다릅니다.

---

## 1. 감사 방법: "의도"와 "확인"을 구분한 방법

같은 설정이라도 근거의 강도가 다릅니다. 이 감사에서는 세 등급으로 나눴습니다.

| 등급 | 뜻 | 근거 예 |
|---|---|---|
| 의도된 설정 (Intended) | 스크립트에 적힌 값 | `scripts\fl_setup.py:97` `flow_scheme = "SIMPLE"` |
| 확인된 설정 (Confirmed) | Fluent가 실제로 저장·출력한 값 | `05_solve\S3_4.cas.h5`의 settings 텍스트 `(flow/scheme 20)`, transcript의 잔차, 저장 Case를 연 GUI 화면 |
| 미확인 (Unverified) | 어느 쪽으로도 확인 불가 | Workbench Geometry 셀의 Analysis Type (Case에 저장되지 않음) |

가장 강한 근거는 **.cas.h5 파일 자체**입니다. Fluent Case는 HDF5 파일이고, 그 안의 `settings/Rampant Variables`(모델·해법)와 `settings/Thread Variables`(영역별 경계조건)에 Scheme 텍스트로 모든 설정이 들어 있습니다. 이것을 h5py로 **읽기만** 해서 24개 Case 전부를 비교했습니다. 코드에 `SIMPLE`이라고 적혀 있어도 Case에 `flow/scheme 20`이 없으면 적용됐다고 보지 않았습니다.

코드와 Case가 다르거나 보고서 서술과 다른 항목은 두 곳입니다(엑셀 `Code_vs_Case` 시트).
1. 초기화(Initialization): 기존 보고서 표는 Hybrid, 실제 Case는 **Standard**(모든 값 0에서 시작).
2. 진동 Case 잔차: 보고서는 "10⁻²–10⁻⁴에서 맴돔", 실제 scaled continuity 잔차는 **1.8×10⁻² – 2.7×10⁻¹**(coarse 격자는 최대 0.68).

---

## 2. 해석의 전체 구조 (Workflow)

```
손계산(hand calc) → 형상(geometry, SpaceClaim) → 메시(mesh, Ansys Meshing) → 설정(setup, Fluent)
   → 계산(solve, 점별 반복) → 후처리(post: Δp, C) → 검증(verification) → 실험 비교(validation)
```

| 단계 | 도구 | 핵심 산출물 |
|---|---|---|
| 손계산 | Python (`cases.py`, `s1_handcalc.py`) | Re, 입구 길이(entrance length) → 층류·포물선 입구 결정 |
| 형상 | SpaceClaim 스크립트 (`sc_geometry.py`) | 2D 단면 절반, 사각형 면 9개, 경계 이름 7개 |
| 메시 | Mechanical API (`wb_mesh.py`) | mapped 사각형 66,800칸, 첫 칸 0.1 mm |
| 설정 | Fluent 내부 Python (`fl_setup.py`) | 모델, 재료, 경계, 수식(named expressions), 해법 |
| 계산 | Fluent 내부 Python (`fl_run_cases.py`) | 점마다 입력 수식 4개(ρ, μ, U, profile)만 바꿔 반복 계산 |
| 검증 | `fl_transient.py`, 격자 3종, 50D 영역 | 격자·출구·입구·정상 가정 민감도 |

계산은 모두 같은 Case 구조에서 **입력 4개만 바꾸는** 방식입니다. 24개 Case 파일을 모두 읽어 보니 모델·해법·경계조건 설정이 동일했고, 다른 값은 입력 수식, 반복 상한(7,000/8,000/12,000), 그리고 비정상 Case의 시간 설정뿐이었습니다.

---

## 3. 지배방정식 (Governing Equations): 일반형에서 실제 형태까지

### 3.1 출발점: 일반형

질량 보존(continuity equation):

$$\frac{\partial \rho}{\partial t} + \nabla\cdot(\rho\mathbf{V}) = 0$$

운동량 보존(momentum equation, Navier–Stokes):

$$\frac{\partial(\rho\mathbf{V})}{\partial t} + \nabla\cdot(\rho\mathbf{V}\mathbf{V}) = -\nabla p + \nabla\cdot\boldsymbol{\tau} + \rho\mathbf{g} + \mathbf{F},\qquad \boldsymbol{\tau} = \mu\left(\nabla\mathbf{V}+\nabla\mathbf{V}^T\right) - \tfrac{2}{3}\mu(\nabla\cdot\mathbf{V})\mathbf{I}$$

에너지 보존(energy equation):

$$\frac{\partial(\rho E)}{\partial t} + \nabla\cdot[\mathbf{V}(\rho E + p)] = \nabla\cdot(k\nabla T) + \Phi + S_h$$

### 3.2 가정을 하나씩 적용하기

| 단계 | 가정 (assumption) | 대응 Fluent 설정 (확인값) | 사라지거나 바뀌는 항 |
|---|---|---|---|
| ① | 정상 상태 (steady) | Time = Steady, `rp-unsteady? #f` | ∂ρ/∂t, ∂(ρ**V**)/∂t → 0 |
| ② | 밀도 일정 (incompressible) | density = 상수 수식 `rho_in` | 연속식 → ∇·**V** = 0, τ의 −⅔μ(∇·**V**) 항 → 0 |
| ③ | 점성 일정 | viscosity = 상수 수식 `mu_in` | ∇·τ → μ∇²**V** |
| ④ | 층류 (laminar) | Viscous = Laminar, `rp-lam? #t`, `rp-turb? #f` | 난류 응력(Reynolds stress) −ρ⟨u′ᵢu′ⱼ⟩, 난류 점성 μ_t 없음 |
| ⑤ | 중력 무시 | Gravity Off, `gravity? #f` | ρ**g** → 0 |
| ⑥ | 외부 체적력 없음 | cell zone `sources? #f`, 회전 좌표계 없음 | **F** → 0 |
| ⑦ | 축대칭, 회전 없음 (axisymmetric, no swirl) | 2D Space = Axisymmetric (Swirl 아님), `rp-axi? #t` | ∂/∂θ = 0, w = 0 → 원주방향 운동량식과 ρw²/r 항 제거 |
| ⑧ | 등온 (isothermal) | Energy Off, `rf-energy? #f` | 에너지식 전체를 풀지 않음 |

### 3.3 실제로 푼 방정식

원통좌표(cylindrical coordinates) x(축), r(반경), 속도 (u, v)로 쓰면 Fluent가 푼 식은 다음과 같습니다.

**연속식**

$$\frac{\partial u}{\partial x} + \frac{1}{r}\frac{\partial (r v)}{\partial r} = 0$$

**축방향 운동량 (x-momentum)**

$$\rho\left(u\frac{\partial u}{\partial x} + v\frac{\partial u}{\partial r}\right) = -\frac{\partial p}{\partial x} + \mu\left[\frac{\partial^2 u}{\partial x^2} + \frac{1}{r}\frac{\partial}{\partial r}\left(r\frac{\partial u}{\partial r}\right)\right]$$

**반경방향 운동량 (r-momentum)**

$$\rho\left(u\frac{\partial v}{\partial x} + v\frac{\partial v}{\partial r}\right) = -\frac{\partial p}{\partial r} + \mu\left[\frac{\partial^2 v}{\partial x^2} + \frac{1}{r}\frac{\partial}{\partial r}\left(r\frac{\partial v}{\partial r}\right) - \frac{v}{r^2}\right]$$

미지수는 u, v, p 세 개이고 식도 세 개입니다. transcript의 잔차 목록이 정확히 `continuity, x-velocity, y-velocity` 세 개라서, 이 세 식만 풀렸다는 것이 확인됩니다(Fluent 축대칭에서 y가 반경 r).

### 3.4 각 항의 물리적 의미

| 항 | 이름 | 물리 현상 | 이 문제에서의 역할 |
|---|---|---|---|
| ρ(u∂u/∂x + v∂u/∂r) | 대류항 (convective term) | 유체가 움직이며 운동량을 실어 나름(관성) | 구멍을 지나며 속도가 4배로 빨라지고 제트가 생김. Re가 클수록 커짐 |
| −∂p/∂x | 압력 구배 (pressure gradient) | 압력차가 유체를 밂 | 판 앞뒤 압력 강하 = 우리가 구하는 Δp |
| μ∇²u | 점성 확산 (viscous diffusion) | 벽 마찰과 층 사이 전단 | 배관·구멍 벽 경계층, 제트 가장자리. Re가 작을수록 커져서 C가 작아짐 |
| (1/r)∂/∂r(r ·) | 축대칭 기하 항 | 반경이 커지면 둘레(면적)가 커지는 효과 | 원형 단면을 2D로 풀 수 있게 해 줌 |
| −μv/r² | 축대칭 점성 고유항 | 원주방향 늘어남(hoop strain)에 의한 점성 응력 | 축 근처 반경 속도에 작용 |

**C가 Re에 따라 변하는 이유.** 같은 유량에서 점성항이 크면(저Re) 벽 경계층이 두꺼워져 실제 유로가 좁아지고 손실이 커집니다. 그러면 Δp가 커지고 C = Q√(1−β⁴)/(A_d√(2Δp/ρ))는 작아집니다. Re가 커지면 대류항이 지배해 C가 일정값(약 0.81)에 가까워집니다. CFD는 이 경향을 재현했습니다.

### 3.5 누락됐을 가능성이 있는 항과 모델

| 후보 | 판단 | 근거 |
|---|---|---|
| 점성 소산 발열 (viscous dissipation) Φ | 무시 가능 (물리적 추정) | ΔT ≈ Δp/(ρc_p) ≈ 260/(856×1900) ≈ 2×10⁻⁴ K. c_p는 일반 광유 값으로 추정했고 논문에는 없음 |
| 난류 천이 (transition) | 부분적으로만 확인 | 구멍 Re_d 최대 1841. Re 921 한 점만 비정상 계산으로 안정 확인 |
| 3D 비대칭 불안정 | 미확인 (UNKNOWN) | 3D 계산 없음 |
| 측정 중 온도 상승 (S4 시리즈) | 근사 처리 | 점마다 Table 1의 Re로 ν를 역산(36 → 30 cSt) |
| 탭 슬롯 형상 | 단순화 | 벽 0.5 mm 구간 평균으로 대체(논문에 치수 없음) |

---

## 4. 설정별 물리적 의미 (요약)

자세한 값·근거·증거는 엑셀 `Setup_Audit`에 있습니다. 여기서는 의미 위주로 정리합니다.

### 4.1 형상과 계산 영역 (Geometry & Domain)
- **2D 축대칭**: 배관·구멍이 원형이고 회전이 없으니 단면 위쪽 절반을 x축 둘레로 돌린 것과 같습니다. Planar로 풀면 "두 평판 사이 틈"이 되어 면적비가 β² = 0.25가 아니라 β = 0.5가 됩니다.
- **치수**: D = 50 mm, d = 25 mm, L = 25 mm. 노드 좌표로 확인했습니다.
- **상류 30D·하류 20D**: 논문 개략도에서 읽은 가정입니다. 하류 20D는 Re ≥ 806에서 재순환이 출구에 닿아 문제가 됐습니다(6장 I-02).
- **판은 영역 밖**: 판 표면은 벽 경계 `wall-orifice`로만 들어갑니다.

### 4.2 메시 (Mesh)
- **mapped 사각형**: 모든 칸이 직사각형이라 Orthogonal Quality 1.0, Skewness 1.3×10⁻¹⁰입니다. 비직교 보정이 필요 없어 확산항 오차가 작습니다.
- **bias로 국부 세분화(local refinement)**: 판 모서리·구멍 양끝·벽 쪽 첫 칸이 0.1 mm이고 먼 상류는 28 mm입니다. 종횡비 281은 유동이 축방향으로 변하지 않는 곳에 있습니다.
- **inflation 없음**: 층류라 y⁺ 기준이 필요 없습니다. 구멍 입구 경계층 두께를 δ ≈ 5x/√Re_x ≈ 4.6 mm로 추정하면(S3_4) 0.1 mm 칸으로 수십 칸이 들어갑니다.

### 4.3 모델 (Models)
- **Pressure-Based**: 마하수가 약 7×10⁻⁴이라 밀도가 압력으로 변하지 않습니다. 압력은 상태방정식이 아니라 "연속식을 만족시키는 값"으로 정해집니다.
- **Laminar**: Re_D 122–921, 구멍 안 Re_d 243–1841 < 2300입니다. 난류 모델을 켜면 존재하지 않는 난류 점성이 더해져 Δp가 틀려집니다.
- **Energy Off**: 오일 온도는 실험 조건이고, 그 효과는 이미 ρ·μ 값에 들어 있습니다.

### 4.4 물성 (Material Properties)
- ρ와 μ는 Case마다 상수 수식입니다(예: S3_4는 ρ = 855.6 kg/m³, μ = ρν = 0.0179676 Pa·s).
- **주의**: 재료를 air에서 복사해 만들었기 때문에 c_p = 1006.43, k = 0.0242(공기 값)가 남아 있습니다. 에너지식을 풀지 않아 지금은 영향이 없지만, 나중에 에너지식을 켜면 반드시 고쳐야 합니다.

### 4.5 경계·초기조건 (Boundary & Initial Conditions)

| 경계 | 종류 | 실제 값 | 수학적 의미 |
|---|---|---|---|
| inlet | velocity-inlet | u = 2U(1 − r²/R²) (`u_inlet`) | 완전 발달 Hagen–Poiseuille 분포, 평균 U로 유량 고정 |
| outlet | pressure-outlet | p = 0 (게이지) | 압력 기준점. 비압축성에서는 압력차만 의미 |
| wall, wall-orifice, tap-up, tap-dn | wall | 정지, no-slip | u = v = 0 |
| axis | axis | — | v = 0, ∂u/∂r = 0 |
| 초기조건 | Standard | p = 0, u = 0, v = 0 | 반복의 출발점. 수렴하면 결과와 무관 |

포물선 입구가 맞게 들어갔는지는 결과로 확인했습니다. 상류 중심 속도 u_c/2U = 1.0003, 압력 구배가 이론값의 0.99995배였습니다. 입구 질량유량은 ρUA보다 0.015 % 큽니다. 포물선을 경계면에서 면적분할 때 생기는 이산화 오차입니다.

### 4.6 해법 (Solver & Numerical Methods)

| 설정 | 확인값 | 의미 |
|---|---|---|
| Pressure–Velocity Coupling | SIMPLE (`flow/scheme 20`) | 운동량식 → 압력 보정식 → 속도·압력 보정을 반복 |
| Pressure 이산화 | Second Order (`12`) | 면 압력을 2차로 보간 |
| Momentum 이산화 | Second Order Upwind (`1`) | 대류항의 수치 확산(numerical diffusion) 감소 |
| Gradient | Least Squares Cell Based | 칸 기울기 계산 |
| 이완계수 (under-relaxation) | p 0.3, mom 0.7 | 반복 안정화. 수렴한 해에는 영향 없음 |
| 잔차 기준 | 1e-9 (scaled, absolute) | 기본 1e-3보다 매우 엄격 |
| 반복 상한 | 12,000 / 7,000 | Case별로 다름 |

---

## 5. 실제 계산 과정 (Solution Procedure)

1. **기준 Case 만들기**: Workbench에서 S3_4 Case를 만들고 풀었습니다(Δp = 254.87861 Pa). 같은 설정 스크립트로 coarse/fine/50D 메시의 기준 Case도 만들었습니다(`fl_make_base.py`).
2. **점별 계산** (`fl_run_cases.py`): 기준 Case를 읽고 → 입력 수식 4개를 바꾸고 → Standard 초기화 → SIMPLE로 반복합니다.
3. **SIMPLE 한 번의 반복 안에서 일어나는 일**:
   - 현재 압력으로 운동량식을 풀어 임시 속도 u*, v*를 구합니다.
   - 이 속도는 연속식을 만족하지 않으므로, 질량 불균형으로부터 압력 보정 p′ 식을 풉니다.
   - p, u, v를 보정합니다(이완계수만큼만 반영).
   - 잔차를 계산하고, 모든 잔차가 1e-9 아래면 멈춥니다.
4. **결과 기록**: 반복마다 p_up, p_dn을 파일(`hist_*.out`)에 쓰고, 끝나면 Δp, C, 질량유량, 벽·축 CSV를 저장했습니다.
5. **수렴하지 않은 점의 처리**: Re ≥ 509의 5점은 잔차가 내려가지 않고 Δp가 평균 주위에서 진동했습니다. 반복 상한에 닿으면 **마지막 1,000회 Δp 평균**을 결과로 썼습니다(`dpstat.py:28-30`).
6. **비정상 확인** (`fl_transient.py`): Re 921(S1_9)을 정상 해에서 출발해 2차 implicit 시간 적분으로 풀었습니다. 조건은 Δt = 0.002 s × 1000스텝(2 s), 스텝당 최대 15회 반복입니다.

실제 수렴 기록(transcript에서 추출):

| 구분 | Case | 반복 | 마지막 scaled continuity |
|---|---|---|---|
| 1e-9 수렴 | S4_1, S3_1, S4_5, S2_1, S1_1, S3_4, S4_9 | 2,991–3,499 | < 1e-9 |
| 상한 도달(진동) | S2_4, S1_4, S3_9, S2_9, S1_9 | 7,000 / 12,000 | 1.8e-2 – 2.7e-1 |

---

## 6. 결과의 신뢰성 (Verification & Validation)

### 6.1 검증 (Verification): 식을 제대로 풀었나

| 확인 | 결과 | 판정 |
|---|---|---|
| 질량 보존 (mass conservation) | 수렴점 \|Net\|/inlet ≤ 3×10⁻⁹ %, 진동점 ≤ 0.031 %, 최대 0.32 % (S1_9 coarse) | 양호 |
| 에너지 보존 | 해당 없음 (에너지식 미해석) | N/A |
| 격자 독립성 (Re 372) | 255.44 / 254.88 / 255.09 Pa → ±0.11 % | 작음. 단 coarse·fine 미수렴, 비단조 |
| 격자 독립성 (Re 921) | 589.67 / 580.04 / 575.45 Pa → ±1.23 % | 실험과의 차이(+0.77 %)보다 큼 |
| 출구 길이 20D → 50D (Re 921) | −0.017 % | 영향 작음 |
| 입구 포물선 → 균일 | Re 372 −0.006 %, Re 921 +0.75 % | 손계산 예측과 같은 경향 |
| 정상 평균 vs 비정상 (Re 921) | −0.012 % | 평균값 일치 |
| 해석해 대조 (Hagen–Poiseuille) | u_c/2U = 1.0003, dp/dx 비 0.99995 | 우수 |
| 재현성 | Workbench 254.87861 Pa vs Fluent 저널 254.8792 Pa | 일치 |

### 6.2 확인 (Validation): 맞는 모델인가

- 12점 모두 CFD의 C가 실험보다 큽니다(+0.64 ~ +2.10 %, 평균 +1.25 %). 10점이 논문이 쓴 ±2 % 안에 있습니다.
- ±2 % 밖의 두 점(S3_1 +2.04 %, S1_1 +2.10 %)은 차압이 80–90 Pa로 작은 저Re 점입니다. 같은 Re에서 논문 데이터끼리도 1.3 % 흩어져 있는 구간입니다.
- Re 450–950 평균 C = 0.8093으로, 논문 결론 0.8036과 +0.70 % 차이입니다.

### 6.3 신뢰도 판단

- **저Re 7점(수렴)**: 수치 오차(격자 ±0.1 %, 반복 오차 사실상 0)가 실험과의 차이(+1–2 %)보다 훨씬 작습니다. 그래서 남은 차이는 모델 단순화(탭 슬롯, 점도 값)나 실험 쪽에서 온 것으로 볼 수 있습니다.
- **고Re 5점(진동)**: 값 자체는 비정상 확인 1건과 맞지만, 정상해가 수렴하지 않았고 격자 불확도도 ±1.2 % 수준입니다. 실험과의 차이(+0.8–1.3 %)를 "모델이 맞다"는 증거로 쓰기에는 수치 불확도가 비슷한 크기입니다.

---

## 7. 문제점과 개선 사항

Critical(결과를 무효로 만드는 문제)은 발견되지 않았습니다. 상세 내용은 엑셀 `Issues` 시트에 있습니다.

| ID | 심각도 | 문제 | 판단 근거 | 권장 수정 |
|---|---|---|---|---|
| I-01 | Major | 고Re 5점 정상해 미수렴, 시간평균 사용 | 마지막 continuity 1.8e-2 – 2.7e-1. 비정상 확인은 1점뿐 | 나머지 4점도 비정상 또는 Coupled/pseudo-transient로 확인 |
| I-02 | Major | 하류 20D 출구 역류 (Re 806, 921) | 출구 면적 14.9–25.2 % 역류(비정상 31.8 %) | 고Re는 50D 영역 사용. S2_9 재확인 |
| I-03 | Major | 격자 독립성이 반폭만 사용, 비교 격자 미수렴 | S3_4 coarse·fine이 7000회에서 미수렴, 비단조 | GCI(Celik 2008), 수렴해 확보, 추가 세분 |
| I-04 | Major | 비정상 확인의 시간 해상도 | Δt 1개, CFL ≈ 20, 스텝 끝 잔차 1.7e-5 > 1e-6, 2 s < 통과시간 약 10 s | Δt 독립성, 스텝 수렴 확인, 계산 시간 연장 |
| I-05 | Minor | 보고서 서술 오류 (초기화, 잔차 범위) | Case/transcript와 다름 | 보고서 두 곳 수정 |
| I-06 | Minor | 탭 슬롯 미모델, 민감도는 v1 결과 | 이번 감사에서 재확인 불가 | v2에서 탭 구간 민감도 재계산 |
| I-07 | Minor | 직관 길이 가정 | 개략도에서 읽은 값 | 실제 장치 치수 확인 |
| I-08 | Minor | 점도 출처 불명확, S4 역산 | 논문에 측정법 없음 | 점도 ±1–2 % 민감도 |
| I-09 | Minor | air 물성 잔존, Body 표시 Solid | 에너지 Off라 현재 영향 없음 | 정리 |
| I-10 | Minor | scaled residual 해석 한계 | 0 초기화 정규화 | 반복별 Δp·질량 불균형 기록 |
| I-11 | Minor | 수치·입력·실험 불확도 합성 없음 | V&V 20 판정 불가 | u_val 계산 |
| I-12 | Minor | 3D 불안정 미확인 | 2D 축대칭만 | 고Re 1점 3D 확인 |

**결과를 더 믿을 수 있게 하려면 (우선순위 순)**
1. 고Re 4점의 비정상 확인과 S2_9의 50D 확인(I-01, I-02)
2. 수렴한 해로 GCI 계산(I-03)
3. Δt를 2–3개 바꾼 비정상 확인(I-04)
4. 점도와 탭 구간 민감도로 +1.25 % 편차의 원인 범위 좁히기(I-06, I-08)
5. 위 결과로 수치·입력·실험 불확도를 합성해 검증 판정(I-11)

---

## 8. 용어집 (Glossary)

| 한국어 | English | 뜻 |
|---|---|---|
| 지배방정식 | Governing equations | 질량·운동량·에너지 보존을 미분방정식으로 쓴 것 |
| 연속방정식 | Continuity equation | 질량 보존 |
| 운동량방정식 | Momentum (Navier–Stokes) equation | 뉴턴 제2법칙을 유체에 적용한 식 |
| 대류항 | Convective term | 유동이 운동량을 실어 나르는 항 (관성) |
| 점성 확산항 | Viscous diffusion term | 점성에 의한 운동량 확산 (마찰) |
| 축대칭 | Axisymmetric | 축 둘레로 모든 값이 같은 유동 |
| 층류 / 난류 | Laminar / Turbulent | 매끈한 층 흐름 / 불규칙 혼합 흐름 |
| 비압축성 | Incompressible | 밀도가 일정한 유동 |
| 정상 / 비정상 | Steady / Transient (unsteady) | 시간에 따라 안 변함 / 변함 |
| 유량계수 | Discharge coefficient (C) | 실제 유량 / 이론 유량 |
| 직경비 | Diameter ratio (β = d/D) | 구멍 지름 / 배관 지름 |
| 레이놀즈 수 | Reynolds number (Re) | 관성력 / 점성력, ρUD/μ |
| 입구 길이 | Entrance length | 유동이 완전 발달하는 데 필요한 거리, 층류 약 0.05·Re·D |
| 완전 발달 유동 | Fully developed flow | 축방향으로 속도 분포가 더 변하지 않는 유동 |
| 재순환 영역 | Recirculation zone | 판 뒤에서 거꾸로 도는 흐름 |
| 축류 수축부 | Vena contracta | 구멍 뒤 제트가 가장 좁아지는 곳 |
| 격자 | Mesh / Grid | 계산 영역을 나눈 칸 |
| 사각형 정렬 격자 | Mapped (structured) quad mesh | 바둑판처럼 정렬된 사각형 칸 |
| 격자 독립성 | Mesh (grid) independence | 칸 크기를 바꿔도 답이 거의 안 변함 |
| 격자 수렴 지수 | Grid Convergence Index (GCI) | Richardson 외삽 기반 격자 오차 추정 |
| 직교 품질 | Orthogonal quality | Fluent 격자 품질 지표 (1이 최고) |
| 비틀림도 | Skewness | 칸이 찌그러진 정도 (0이 최고) |
| 종횡비 | Aspect ratio | 칸의 가장 긴 변 / 가장 짧은 변 |
| 경계조건 | Boundary condition (BC) | 영역 경계에서 정해 준 값 |
| 속도 입구 | Velocity inlet | 속도(유량)를 지정하는 입구 |
| 압력 출구 | Pressure outlet | 압력을 지정하는 출구 |
| 미끄럼 없음 | No-slip | 벽에서 유체 속도 0 |
| 역류 | Backflow (reversed flow) | 출구로 거꾸로 들어오는 흐름 |
| 초기화 | Initialization | 반복 계산의 시작값 |
| 압력 기반 솔버 | Pressure-based solver | 압력 보정으로 연속식을 만족시키는 해법 |
| 압력–속도 연성 | Pressure–velocity coupling | 압력과 속도를 함께 맞추는 알고리즘 (SIMPLE 등) |
| 공간 이산화 | Spatial discretization | 미분을 칸 값의 차분으로 근사 |
| 2차 풍상 | Second-order upwind | 상류 값으로 2차 정확도 보간 |
| 수치 확산 | Numerical (false) diffusion | 이산화 오차가 점성처럼 작용하는 현상 |
| 이완계수 | Under-relaxation factor | 반복마다 새 값을 반영하는 비율 |
| 잔차 | Residual | 현재 해를 식에 넣었을 때 남는 불균형 |
| 수렴 | Convergence | 잔차와 관심 값이 더 변하지 않는 상태 |
| 시간 간격 | Time step (Δt) | 비정상 계산의 시간 증분 |
| 쿠랑 수 | Courant number (CFL) | U·Δt/Δx, 한 스텝에 유체가 지나는 칸 수 |
| 검증 / 확인 | Verification / Validation | 식을 맞게 풀었나 / 맞는 식을 골랐나 |
| 질량 불균형 | Mass imbalance | 입구와 출구 질량유량의 차이 |
| 이름 붙인 수식 | Named expression | Fluent 안에서 이름으로 부르는 수식 (rho_in, u_inlet 등) |
