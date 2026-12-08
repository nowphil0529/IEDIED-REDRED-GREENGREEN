# WP1: round 입구, 35 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 116209
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2026 R1
- 오일: 밀도 867.452 kg/m³, 점도 0.0153264 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\ied-worker\work\D26_round_T35\case\wb\wp1.wbpj
- 결과: Δp_tap 86233 Pa, Cd 0.8827, F 97.95 N, Re_D 704, 반복 450 (converged)
- 확인: 뒷면 평균 기준 Δp 86219 Pa (탭 대비 -0.02 %), 챔버 사이 Δp 106873 Pa (참고), 질량 불균형 0.0000 %
- 출구에 역류 있음 (u_out_min < 0)
