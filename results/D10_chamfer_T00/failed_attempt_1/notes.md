# WP1: chamfer 입구, 0 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 113372
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2026 R1
- 오일: 밀도 889.341 kg/m³, 점도 0.0726866 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\ied-worker\work\D10_chamfer_T00\case\wb\wp1.wbpj
- 시간 초과 (140 분): Workbench 강제 종료
- 실패: no Fluent result (see wb.log, fl_setup.log, fl_solve.log)
