# WP1: sharp 입구, 40 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 102156
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2026 R1
- 오일: 밀도 864.3 kg/m³, 점도 0.012961 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\ied-worker\work\D09_sharp_T40\case\wb\wp1.wbpj
- 실패: no Fluent result (see wb.log, fl_setup.log, fl_solve.log)
