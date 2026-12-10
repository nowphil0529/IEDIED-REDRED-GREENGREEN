# WP1: chamfer 입구 (한쪽 10.0°), 0 °C (Workbench)

- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 1.0, 셀 
- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, 2025 R2
- 오일: 밀도 889.341 kg/m³, 점도 0.0726866 Pa·s. 유량 3.91E-05 m³/s 고정
- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)
- Workbench 프로젝트(작업자 노트북): C:\cfdwork\ied-worker\work\E10_chamfer10deg_T00\case\wb\wp1.wbpj
- 실패: no mesh (see wb.log, sc_geometry.log, wb_mesh.log)
