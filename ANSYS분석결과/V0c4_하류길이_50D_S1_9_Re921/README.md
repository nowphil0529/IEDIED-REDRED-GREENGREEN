# V0c4 하류길이 50D S1_9 Re 921 결과

| 항목 | 값 |
|---|---|
| 작업ID | V0c4 |
| 경우 | S1_9 (Re 921), 하류 직관 20D → 50D, medium 격자 (126,800 셀) |
| 해석 종류 | Fluent 2D 축대칭 층류 정상 |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜 | 2026-11-06 |
| 올린 날짜 | 2026-12-11 |
| 노트북 / ANSYS 버전 | JAEPHIL / ANSYS Student Fluent 2026 R1 |
| 판정 | Δp 20D 580.04 Pa → 50D 579.94 Pa (-0.017 %). 재순환 길이 23.3D로 20D 출구에 닿지만 탭 차압 영향은 작음 |
| 올린 파일 | summary.csv, result.json, axis.csv, wall.csv, dp_history.csv, massflow.txt |
| 원본 (올리지 않음) | JAEPHIL `C:\cfdwork\ied_v2\05_solve\S1_9_medium_long50D.*.h5`, `C:\cfdwork\ied_v2\03_mesh\orifice_medium_long50D.msh` |

- 남은 일: S2_9 (Re 806)도 20D 영역에서 재순환이 출구에 닿았지만 50D 확인을 하지 않았다.
- 그림은 따로 찍지 않았다.
