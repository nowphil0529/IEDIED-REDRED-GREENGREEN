# WP1: chamfer 입구, 25 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 113372
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2025 R2
- 오일: 밀도 873.739 kg/m³, 점도 0.0221827 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\ied-worker\work\D15_chamfer_T25\case\wb\wp1.wbpj
- 결과: Δp_tap 91807 Pa, Cd 0.8585, F 104.28 N, Re_D 490, 반복 3700 (converged)
- 확인: 뒷면 평균 기준 Δp 91785 Pa (탭 대비 -0.02 %), 챔버 사이 Δp 117735 Pa (참고), 질량 불균형 0.0054 %
- 출구에 역류 있음 (u_out_min < 0)
