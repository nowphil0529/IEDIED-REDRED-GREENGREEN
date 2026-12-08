# WP1: sharp 입구, 15 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 102156
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2026 R1
- 오일: 밀도 880.0 kg/m³, 점도 0.0338864 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\ied-worker\work\D04_sharp_T15\case\wb\wp1.wbpj
- 결과: Δp_tap 106374 Pa, Cd 0.8005, F 120.83 N, Re_D 323, 반복 5000 (oscillating)
- 확인: 뒷면 평균 기준 Δp 106332 Pa (탭 대비 -0.04 %), 챔버 사이 Δp 141283 Pa (참고), 질량 불균형 0.1347 %
- 수렴하지 않음(oscillating): 질량 불균형 0.13 % (기준 0.1 %), 결과 사용 불가
- 출구에 역류 있음 (u_out_min < 0)
