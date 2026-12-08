# WP1: chamfer 입구, 5 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 113372
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2026 R1
- 오일: 밀도 886.234 kg/m³, 점도 0.0552784 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\ied-worker\work\D11_chamfer_T05\case\wb\wp1.wbpj
- 결과: Δp_tap 110703 Pa, Cd 0.7874, F 125.74 N, Re_D 200, 반복 300 (converged)
- 확인: 뒷면 평균 기준 Δp 110633 Pa (탭 대비 -0.06 %), 챔버 사이 Δp 161438 Pa (참고), 질량 불균형 -0.0002 %
- 출구에 역류 있음 (u_out_min < 0)
