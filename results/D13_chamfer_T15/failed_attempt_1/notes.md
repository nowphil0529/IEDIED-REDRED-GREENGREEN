# WP1: chamfer 입구, 15 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 113372
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2026 R1
- 오일: 밀도 880.0 kg/m³, 점도 0.0338864 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\ied-worker\work\D13_chamfer_T15\case\wb\wp1.wbpj
- 결과: Δp_tap 117926 Pa, Cd 0.7602, F 133.95 N, Re_D 323, 반복 5000 (oscillating)
- 확인: 뒷면 평균 기준 Δp 117888 Pa (탭 대비 -0.03 %), 챔버 사이 Δp 158481 Pa (참고), 질량 불균형 -9.5691 %
- 수렴하지 않음(oscillating): 질량 불균형 -9.57 % (기준 0.1 %), 결과 사용 불가
- 출구에 역류 있음 (u_out_min < 0)
