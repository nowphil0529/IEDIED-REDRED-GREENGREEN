# WP1: round 입구, 25 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 116209
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2026 R1
- 오일: 밀도 873.739 kg/m³, 점도 0.0221827 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\ied-worker\work\D24_round_T25\case\wb\wp1.wbpj
- 결과: Δp_tap 91933 Pa, Cd 0.8580, F 104.42 N, Re_D 490, 반복 500 (converged)
- 확인: 뒷면 평균 기준 Δp 91911 Pa (탭 대비 -0.02 %), 챔버 사이 Δp 117839 Pa (참고), 질량 불균형 0.0008 %
- 출구에 역류 있음 (u_out_min < 0)
