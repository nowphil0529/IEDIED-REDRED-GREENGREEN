# Lecture 6 – Problem 3 (Turbulent pipe flow)

## 조건 (강의 p.10, p.28–50 그대로)
- 원관: D = 20 mm (R = 10 mm), L = 500 mm, 2D 축대칭
- 공기: ρ = 1.225 kg/m³, μ = 1.7894×10⁻⁵ kg/m·s, 입구 V = 10 m/s
- Re = ρVD/μ = 13,690 → 난류
- 격자: 축 방향 500칸, 반경 방향 20칸 (bias 10, 벽 쪽 조밀) = 10,000셀
- 모델: k-ε (standard) + Enhanced Wall Treatment, SIMPLE, 수렴 판정 끔
- 입구 난류: Intensity and Hydraulic Diameter, I = 0.16·Re^(-1/8) = 4.86 %, D_h = 0.02 m
- 출구: pressure outlet 0 Pa, 벽: no slip, 하단: axis
- 1000회 반복, 잔차 10⁻¹¹ 이하로 수렴 (`residuals.png`)

## 1) 속도 분포 (x = 5, 10, 20, 50, 300 mm)
그림: `xy_vel_profile.png`

| x [mm] | 중심 속도 [m/s] | u_c / V |
|---|---|---|
| 5   | 10.08 | 1.008 |
| 10  | 10.19 | 1.019 |
| 20  | 10.37 | 1.037 |
| 50  | 10.74 | 1.074 |
| 300 | 11.92 | 1.192 |

- 입구 근처(5–50 mm)는 경계층이 벽 근처에만 얇게 있고, 중심부는 평평한 균일 코어다.
  질량 보존 때문에 경계층이 두꺼워질수록 코어 속도가 올라간다.
- x = 300 mm는 완전 발달 난류 분포다. 층류(u_max = 2V = 20 m/s 포물선)보다 훨씬 평평하고
  (u_max/V ≈ 1.19), 벽 근처에서 속도 기울기가 급하다.
- 난류 입구 길이 손계산: L_h/D = 1.359·Re^(1/4) = 14.6 → L_h ≈ 0.29 m.
  벽 마찰계수 그래프(`xy_skin_friction.png`)도 x ≈ 0.2–0.3 m 이후 일정해진다.

## 2) Darcy 마찰계수 f
완전 발달 구간(x = 0.30–0.45 m, 출구 영향을 피함)에서 두 가지 방법으로 계산했다.

| 방법 | 식 | 값 |
|---|---|---|
| 벽 마찰계수 (강의 p.52) | Cf = τw / (½ρV²) = 0.007884 → f = 4Cf | **f = 0.0315** |
| 압력 구배 | f = (−dp/dx)·D / (½ρV²), dp/dx = −96.5 Pa/m | f = 0.0315 |
| 손계산: Moody (강의 p.11) | moody_NEL(0, 0.02, 13690) | 0.0285 |
| 손계산: Blasius | f = 0.316·Re^(-1/4) | 0.0292 |

- Fluent f = 0.0315, Moody 대비 **+10.6 %**, Blasius 대비 +7.9 %.
- 두 방법이 0.05 % 이내로 일치하므로 후처리 계산 자체는 일관적이다.
  (Cf는 Reference Values를 ρ = 1.225, V = 10 m/s로 설정해야 한다. 기본값을 쓰면 값이 달라진다.)
- 참고: 입구 영역을 포함한 관 전체 압력강하(54.4 Pa)로 계산하면 f = 0.0355로 더 크다.
  입구 영역은 경계층이 얇아 전단응력이 크기 때문이다. 문제의 f는 완전 발달 값으로 보고했다.

### 오차 원인
- 표준 k-ε + Enhanced Wall Treatment는 Re ≈ 10⁴ 수준의 낮은 Re 난류에서 벽 전단응력을
  다소 크게 예측하는 경향이 있다. 강의 p.52에도 "Value could be different"라고 되어 있다.
- 벽 첫 셀 y+ ≈ 2.7 (EWT 권장 y+ ≈ 1보다 약간 크다). 반경 방향 격자를 더 촘촘하게 하면
  값이 조금 바뀔 수 있다 (이번에는 격자 연구는 하지 않았다).

## 파일
- `case.json` 설정, `work/pipe.cas.h5`·`pipe.dat.h5` Fluent case/data
- `xy_vel_profile.png`, `xy_skin_friction.png`, `xy_pressure_axis.png`, `axial-velocity.png`, `residuals.png`
- `xy_skin_friction_fluent.png` Fluent XY Plot 화면 (강의 p.52 형식)
- `summary.json` 수치 결과, 후처리 스크립트 `cfd_lab/lecture06_post.py`
- 다시 돌리기 (cfd_lab 폴더에서): `load_case.py ../week06/problem3_turbulent_pipe/case.json` → `solve.py 1000` → `lecture06_post.py ../week06/problem3_turbulent_pipe/case.json`
