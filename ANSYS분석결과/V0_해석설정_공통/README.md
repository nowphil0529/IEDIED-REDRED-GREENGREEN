# V0 해석 설정 공통 (형상·메시·Fluent 설정 화면)

12점과 확인 계산이 모두 같이 쓰는 설정이다. 점마다 바뀌는 것은 ρ, μ, U(Named Expression `rho_in`, `mu_in`, `U_in`)뿐이다.

| 항목 | 값 |
|---|---|
| 작업ID | V0 공통 |
| 형상 | D 50 mm, d 25 mm (β 0.5), 구멍 길이 25 mm, 샤프 입구, 상류 30D, 하류 20D |
| 모델 | 2D 축대칭, 층류, 정상, 비압축, 에너지식 없음. SIMPLE, 압력 2차, 운동량 2차 풍상 |
| 경계 | Velocity Inlet (포물선 `u_inlet`), Pressure Outlet 0 Pa, 벽 no-slip, 탭 tap-up/tap-dn 벽 0.5 mm 구간 |
| 초기화 | Standard (모두 0). 당시 보고서의 'Hybrid'는 잘못 적은 것 |
| 메시 (본계산) | medium, mapped quad, 첫 칸 0.1 mm, 66,800 셀, Skewness 최대 1.3×10⁻¹⁰ |
| 올린 사람 | nowphil0529 (재필) |
| 화면 캡처 날짜 | 2026-11-14 (설정 매뉴얼 작성 때) |
| 노트북 / ANSYS 버전 | JAEPHIL / ANSYS Student Fluent 2026 R1 |
| 올린 파일 | setup_params.json, images/ |
| 원본 (올리지 않음) | JAEPHIL `C:\cfdwork\ied_v2\wb\ied_v2.wbpj`, `03_mesh\orifice_*.msh`, `05_solve\base_*.cas.h5` |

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
