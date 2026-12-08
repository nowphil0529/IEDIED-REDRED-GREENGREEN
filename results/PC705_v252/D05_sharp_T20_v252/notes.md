# WP1: sharp 입구, 20 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 102156
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2025 R2
- 오일: 밀도 876.873 kg/m³, 점도 0.0272145 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\v252check\work_D05_sharp_T20_v252\case\wb\wp1.wbpj
- 결과: Δp_tap 102563 Pa, Cd 0.8137, F 116.50 N, Re_D 401, 반복 350 (converged)
- 확인: 뒷면 평균 기준 Δp 102536 Pa (탭 대비 -0.03 %), 챔버 사이 Δp 132225 Pa (참고), 질량 불균형 -0.0007 %
- 출구에 역류 있음 (u_out_min < 0)
