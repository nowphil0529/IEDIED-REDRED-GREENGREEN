# WP1: sharp 입구, 10 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 관 Ø4 × 200 (V5, 하류 코너 탭) (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 138178
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2026 R1
- 오일: 밀도 883.121 kg/m³, 점도 0.0428904 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\ied-worker\work\V5_sharp_pipe_T10\case\wb\wp1.wbpj
- 결과: Δp_tap 112016 Pa, Cd 0.7814, F 127.24 N, Re_D 256, 반복 550 (converged)
- 확인: 뒷면 평균 기준 Δp 112226 Pa (탭 대비 0.19 %), 챔버 사이 Δp 131822 Pa (참고), 질량 불균형 0.0001 %
