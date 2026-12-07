# Lecture 6 – Assignment 1, Topic 3 (강의 89쪽)

공통 물성 (공기): ρ = 1.225 kg/m³, μ = 1.7894×10⁻⁵ Pa·s

---

## 1. Re = 1,000과 10,000에서 Darcy 마찰계수 (상대 거칠기 ε/D = 0) – 손계산

**Re = 1,000 → 층류 (Re < 2,300)**

강의 7쪽: ΔP = (64/Re)(L/D)(ρV²/2) 이므로

> f = 64 / Re = 64 / 1,000 = **0.064**

**Re = 10,000 → 난류**

매끈한 관(ε = 0)의 Colebrook 식 (Moody 차트의 난류 영역 식):

> 1/√f = −2.0 log₁₀( ε/(3.7D) + 2.51/(Re √f) ),  ε = 0 → 1/√f = −2.0 log₁₀( 2.51/(Re √f) )

f = 0.02에서 시작해 반복 계산하면 수렴값은

> **f = 0.0309**

| 반복 | f |
|---|---|
| 시작 | 0.0200 |
| 1 | 0.0330 |
| 2 | 0.0306 |
| 3 | 0.0309 |
| 4 이후 | 0.0309 (변화 없음) |

- 확인 1: 같은 식으로 Re = 13,690을 계산하면 0.0285로, 강의 11쪽 moody_NEL(0, 0.02, 13690) = 0.0285와 같다.
- 확인 2: Blasius 식 f = 0.316 Re^(-1/4) = 0.0316 (Colebrook과 2 % 차이).

---

## 2. Problem 3의 Darcy 마찰계수 – Ansys Fluent

자세한 내용: `problem3_turbulent_pipe/answers.md`

- 2D 축대칭, k-ε + Enhanced Wall Treatment, 격자 500 × 20 (bias 10), Re = 13,690
- 완전 발달 구간 (x = 0.30–0.45 m) 벽 마찰계수 Cf = 0.00788
- **f = 4 Cf = 0.0315** (압력 구배로 검산: 0.0315)
- Moody 0.0285 대비 +10.6 %

---

## 3. Couette flow: 움직이는 벽에 걸리는 힘 (L = 0.03 m, b = 2 m, U = 2 m/s)

간격 a는 강의 기본 문제(63쪽)와 같은 1 mm로 두었다.

### 손계산 (강의 61–62, 86–87쪽)
순수 Couette 유동 (dp/dx = 0): u(y) = U y / a  →  τ = μ du/dy = μU/a

| 단계 | 계산 | 값 |
|---|---|---|
| 벽 전단응력 | τ = μU/a = 1.7894×10⁻⁵ × 2 / 0.001 | 0.035788 Pa |
| 벽 면적 | A = L × b = 0.03 × 2 | 0.06 m² |
| **힘** | F = τA = 0.035788 × 0.06 | **2.1473×10⁻³ N** |

### Ansys Fluent (강의 63–85쪽 순서)
- 형상 30 mm × 1 mm, 격자 75 × 20 (균일, bias 없음; 강의 기본 격자와 같은 0.4 mm × 0.05 mm 칸)
- 2D Planar, Laminar, 에너지 방정식 끔, 공기 상수 물성
- 좌·우: translational periodic (translation 0.030 m, 압력 구배 0)
- 위 벽: Moving Wall, translational, 2 m/s, +x 방향 / 아래 벽: stationary
- Reference Values → Depth = 2 m (b)
- 1000회 반복, 잔차 10⁻¹¹ 이하로 수렴

Reports → Forces, 방향 벡터 (1, 0):

| 벽 | Pressure [N] | Viscous [N] | Total [N] |
|---|---|---|---|
| wall_fixed | 0 | 0.00214728 | 0.00214728 |
| wall_moving | 0 | −0.00214728 | −0.00214728 |
| Net | 0 | ≈ 0 (−4×10⁻¹²) | ≈ 0 |

> **Fluent: |F| = 2.1473×10⁻³ N, 손계산 2.1473×10⁻³ N → 오차 0.0000001 %**

- 움직이는 벽의 힘이 음수(−x)인 것은 유체가 벽을 뒤로 잡아당기기 때문이다. 벽을 2 m/s로 계속 움직이려면 +x 방향으로 2.1473×10⁻³ N을 가해야 한다.
- 두 벽의 힘은 크기가 같고 방향이 반대라서 합이 0이다 (강의 85쪽).
- Fluent 2D의 힘은 Reference Depth에 비례한다. Depth = 1 m이면 1.0736×10⁻³ N(단위 폭당 힘)이고, b = 2 m를 넣어야 2.1473×10⁻³ N이 된다.
- 속도 분포 (x = 5, 15, 25 mm)는 세 위치에서 완전히 겹치고 해석해 u = Uy/a와 최대 10⁻⁹ m/s 차이 → 완전 발달 직선 분포 (`couette_assignment/xy_vel_profile.png`).

### 참고: 강의 기본 문제 검증 (L = 20 mm, U = 1 m/s, b = 1 m) – `couette_baseline/`
- Fluent 힘 3.5788×10⁻⁴ N = 강의 87쪽 값 3.5788×10⁻⁴ N
- x = 5, 10, 15 mm 속도 분포가 해석해 직선과 일치 (강의 88쪽 그래프)

---

## 결과 요약

| 항목 | 답 |
|---|---|
| 1. f (Re = 1,000) | 0.064 (층류, 64/Re) |
| 1. f (Re = 10,000) | 0.0309 (Colebrook, ε = 0) |
| 2. Problem 3 f (Fluent) | 0.0315 (Moody 0.0285 대비 +10.6 %) |
| 3. Couette 힘 – Fluent | 2.1473×10⁻³ N |
| 3. Couette 힘 – 손계산 | 2.1473×10⁻³ N |

## 폴더
- `problem3_turbulent_pipe/` 난류 관 유동 (Problem 3)
- `couette_baseline/` 강의 기본 Couette 문제 (검증용)
- `couette_assignment/` 과제 3번 (L = 0.03 m, b = 2 m, U = 2 m/s)
  - `xy_vel_profile_fluent.png` Fluent XY Plot, `xy_vel_profile.png` 해석해 비교 (강의 88쪽 형식),
    `contour_x_velocity.png`, `residuals.png`, `mesh.png`, `summary.json`, `work/couette.cas.h5`
