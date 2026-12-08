# WP1: chamfer 입구, 35 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 113372
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2025 R2
- 오일: 밀도 867.452 kg/m³, 점도 0.0153264 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\ied-worker\work\D17_chamfer_T35\case\wb\wp1.wbpj
- 결과: Δp_tap 86343 Pa, Cd 0.8821, F 98.08 N, Re_D 704, 반복 5000 (slow)
- 확인: 뒷면 평균 기준 Δp 86329 Pa (탭 대비 -0.02 %), 챔버 사이 Δp 106997 Pa (참고), 질량 불균형 0.0157 %
- 수렴 기준 미달(slow), 마지막 500회 dp 변동 0.021 % → 평균값 사용
- 출구에 역류 있음 (u_out_min < 0)
