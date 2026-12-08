# WP1: sharp 입구, 25 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 102156
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2025 R2
- 오일: 밀도 873.739 kg/m³, 점도 0.0221827 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\v252check\work_D06_sharp_T25_v252\case\wb\wp1.wbpj
- 결과: Δp_tap 99198 Pa, Cd 0.8259, F 112.68 N, Re_D 490, 반복 5000 (oscillating)
- 확인: 뒷면 평균 기준 Δp 99177 Pa (탭 대비 -0.02 %), 챔버 사이 Δp 125188 Pa (참고), 질량 불균형 0.0638 %
- 수렴하지 않음(oscillating), 마지막 500회 dp 변동 0.62 %. 비정상 계산 필요
- 출구에 역류 있음 (u_out_min < 0)
