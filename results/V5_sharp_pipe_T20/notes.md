# WP1: sharp 입구, 20 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 관 Ø4 × 200 (V5, 하류 코너 탭) (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 138178
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2026 R1
- 오일: 밀도 876.873 kg/m³, 점도 0.0272145 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\ied-worker\work\V5_sharp_pipe_T20\case\wb\wp1.wbpj
- 결과: Δp_tap 102587 Pa, Cd 0.8136, F 116.53 N, Re_D 401, 반복 300 (converged)
- 확인: 뒷면 평균 기준 Δp 102704 Pa (탭 대비 0.11 %), 챔버 사이 Δp 104040 Pa (참고), 질량 불균형 0.0010 %
