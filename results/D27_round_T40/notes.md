# WP1: round 입구, 40 °C (Workbench, 직접 실행)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 116209
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2026 R1
- 오일: 밀도 864.3 kg/m³, 점도 0.012961 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\d27_check_sb\wround1\case\wb\wp1.wbpj
- 결과: Δp_tap 83973 Pa, Cd 0.8928, F 95.38 N, Re_D 830, 반복 500 (converged)
- 확인: 뒷면 평균 기준 Δp 83961 Pa (탭 대비 -0.01 %), 챔버 사이 Δp 102745 Pa (참고), 질량 불균형 0.0000 %
- 출구에 역류 있음 (u_out_min < 0)
- 실행: 큐 밖 직접 실행(LAPTOP-HOQ2L9QL, 2026 R1, 12/8 20:49~20:59). 사전 시험 SB_D27_round와 같은 실행이며, 코드는 main ec047a2와 같다(run_wp1_job.ps1의 WP1_KEEP_PROFILE 한 줄만 다름, 결과 무관). 파라미터는 jobs_src의 D27_round_T40과 같다.
- 라운드 ANSYS 버전: 2025 R2 작업자가 멈춰(D19 40분 무응답) 계획서 4.1절에 따라 라운드 9점을 2026 R1로 옮겼다.
