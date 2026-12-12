# WP1 댐퍼 해석 설정 화면 (캡처 요청)

> 2026-12-12 의림(Claude 작성). 기말 PPT 32쪽 «CFD set-up in Fluent»에 넣을 Fluent 설정 화면 8장이 필요하다.
> 같은 내용의 인쇄용 파일: [댐퍼_Fluent_캡처요청.pdf](댐퍼_Fluent_캡처요청.pdf) (예시 그림 포함)

## 캡처 완료 (2026-12-12 19:16-19:25, 재필 노트북 JAEPHIL, Claude 작성)

8장 모두 [images/](images)에 있다. 아래 표의 값이 화면에 그대로 보이는 것을 확인했다.

- **찍은 케이스: `D05_sharp_T20_L14`** (`C:\cfdwork\ied-worker\work\D05_sharp_T20_L14\case\wp1.cas.h5`, 이 노트북에서 돌린 케이스).
  D05_sharp_T20 케이스 파일은 다른 노트북(LAPTOP-IOQEC19P)에만 있어서 대신 썼다.
  이 케이스는 M01 격자 확인용으로 **D05_sharp_T20과 조건(sharp, 20 °C, ρ 876.873, μ 0.0272145, Q 39.1 mL/s)이 같고 격자 수준만 1.4**다
  (`results/D05_sharp_T20_L14/run_meta.json`). 그래서 8장에 나오는 값은 D05_sharp_T20과 모두 같다. 그래픽 창의 격자만 더 촘촘하다.
- 원본을 건드리지 않도록 케이스 파일을 `C:\cfdwork\tmp\wp1_shots\`로 복사해서 열었다. 계산·저장은 하지 않았고, 대화창은 모두 Close로 닫았다.
- 화면 전체 2560×1440 캡처. 오른쪽 아래 «Windows 정품 인증» 워터마크는 PPT에서 잘라 쓰면 된다.

| 파일 | 확인한 값 |
|---|---|
| c01_general.png | Pressure-Based · Absolute · Steady · Axisymmetric · Gravity 꺼짐 |
| c02_models.png | Viscous - Laminar · Energy - Off (나머지 모델 Off) |
| c03_material_oil.png | oil: Density constant 876.873 kg/m³ · Viscosity constant 0.0272145 kg/(m·s) |
| c04_bc_tree.png | axis (axis) · inlet (velocity-inlet) · outlet (pressure-outlet) · wall 5개 face-back, tap-dn, tap-up, wall, wall-orifice + 가운데 Task Page에 전체 zone 목록 |
| c05_bc_inlet.png | Magnitude, Normal to Boundary · Velocity Magnitude 0.03111479137447 m/s (상수) |
| c06_bc_outlet.png | Gauge Pressure 0 Pa |
| c07_bc_wall.png | wall-orifice: Stationary Wall · No Slip |
| c08_methods.png | Coupled · Least Squares Cell Based · Pressure Second Order · Momentum Second Order Upwind |

## 왜 필요한가

1. 댐퍼 27케이스(WP1)는 스크립트로 돌려서 Fluent 설정 화면이 남아 있지 않다.
2. [V0_해석설정_공통/images](../V0_해석설정_공통/images)의 캡처는 V0 검증 케이스다. 입구가 포물선 `u_inlet`이고 풀이법이 SIMPLE이다. 댐퍼는 입구 균일 0.0311 m/s, Coupled다.
3. 그래서 댐퍼 케이스 파일을 열어 같은 화면을 다시 찍어야 한다.

## 순서

1. Fluent 2026 R1을 연다.
2. `C:\cfdwork\ied-worker\work\D05_sharp_T20\wp1.cas.h5`를 연다. (D05_sharp_T20을 돌린 노트북: LAPTOP-IOQEC19P)
3. 아래 8개 화면을 차례로 열고 화면 전체를 PNG로 캡처한다.
4. 파일 이름 그대로 이 폴더의 `images/`에 올린다.

**하지 말 것:** 계산(Run Calculation)을 누르지 않는다. 케이스를 저장(덮어쓰기)하지 않는다.
D05_sharp_T20이 없으면 다른 WP1 케이스의 `wp1.cas.h5`도 된다. 그때는 3번 물성값만 다르다. 어느 케이스인지 적는다.

## 캡처 목록 (값은 `results/D05_sharp_T20/fl_setup.log` 기록값)

| 파일 이름 | 여는 곳 | 화면에 보여야 하는 값 | V0 예시 |
|---|---|---|---|
| `c01_general.png` | Setup › General | Pressure-Based · Steady · 2D Space: **Axisymmetric** | f01_general |
| `c02_models.png` | Setup › Models (트리 펼침) | **Viscous (Laminar)** · **Energy (Off)** | f02_models |
| `c03_material_oil.png` | Materials › Fluid › oil | Density **876.873 kg/m³** · Viscosity **0.0272145 Pa·s** (20 °C) | f05_material |
| `c04_bc_tree.png` | Boundary Conditions (트리 전부 펼침) | inlet (velocity-inlet) · outlet (pressure-outlet) · axis · wall 5개 (face-back, tap-dn, tap-up, wall, wall-orifice) | f06_bc_list |
| `c05_bc_inlet.png` | inlet › Momentum 탭 | Velocity Magnitude **0.0311148 m/s** (균일 값) | f07_bc_inlet |
| `c06_bc_outlet.png` | outlet | Gauge Pressure **0 Pa** | f08_bc_outlet |
| `c07_bc_wall.png` | wall-orifice | Stationary Wall · **No Slip** | f09_bc_wall |
| `c08_methods.png` | Solution › Methods | Scheme **Coupled** · Pressure Second Order · Momentum Second Order Upwind (V0 예시는 SIMPLE) | f13_methods |

## 근거

- `scripts/WP1_edges/fl_wp1_setup.py` 158행(Coupled), 159행(2nd order)
- `scripts/WP1_edges/fl_wp1_solve.py` 275행(`wp1.cas.h5` 저장)
- `results/D05_sharp_T20/fl_setup.log`, `run_meta.json`
