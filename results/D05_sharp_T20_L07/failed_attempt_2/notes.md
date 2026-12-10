# WP1: sharp 입구, 20 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 0.7, 셀 50177
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2026 R1
- 오일: 밀도 876.873 kg/m³, 점도 0.0272145 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\ied-worker\work\D05_sharp_T20_L07\case\wb\wp1.wbpj
- 결과: Δp_tap 94002 Pa, Cd 0.8500, F 106.77 N, Re_D 401, 반복 5000 (oscillating)
- 확인: 뒷면 평균 기준 Δp 93723 Pa (탭 대비 -0.30 %), 챔버 사이 Δp 145177 Pa (참고), 질량 불균형 1.3553 %
- 수렴하지 않음(oscillating): 질량 불균형 1.36 % (기준 0.1 %), 결과 사용 불가
- 출구에 역류 있음 (u_out_min < 0)
