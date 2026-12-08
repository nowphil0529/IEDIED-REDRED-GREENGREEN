# WP1: chamfer 입구, 20 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 113372
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2026 R1
- 오일: 밀도 876.873 kg/m³, 점도 0.0272145 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\ied-worker\work\D14_chamfer_T20\case\wb\wp1.wbpj
- 결과: Δp_tap 95296 Pa, Cd 0.8442, F 108.24 N, Re_D 401, 반복 3900 (converged)
- 확인: 뒷면 평균 기준 Δp 95268 Pa (탭 대비 -0.03 %), 챔버 사이 Δp 125027 Pa (참고), 질량 불균형 0.0049 %
- 출구에 역류 있음 (u_out_min < 0)
