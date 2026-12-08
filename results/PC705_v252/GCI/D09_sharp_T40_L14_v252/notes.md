# WP1: sharp 입구, 40 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.4, 셀 200882
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2025 R2
- 오일: 밀도 864.3 kg/m³, 점도 0.012961 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\v252check\work_D09_sharp_T40_L14_v252\case\wb\wp1.wbpj
- 결과: Δp_tap 94455 Pa, Cd 0.8418, F 107.29 N, Re_D 830, 반복 350 (converged)
- 확인: 뒷면 평균 기준 Δp 94445 Pa (탭 대비 -0.01 %), 챔버 사이 Δp 113199 Pa (참고), 질량 불균형 -0.0028 %
- 출구에 역류 있음 (u_out_min < 0)
