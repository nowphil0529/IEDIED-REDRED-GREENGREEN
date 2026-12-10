# V0c1 격자수렴 S3_4 Re 372 결과

| 항목 | 값 |
|---|---|
| 작업ID | V0c1 |
| 경우 | S3_4 (35.1 °C, Re 372), 격자 3단계 coarse / medium / fine, 세분비 r = 2 |
| 해석 종류 | Fluent 2D 축대칭 층류 정상, 같은 입력으로 격자만 바꿈 |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜 | 2026-11-06 |
| 올린 날짜 | 2026-12-11 |
| 노트북 / ANSYS 버전 | JAEPHIL / ANSYS Student Fluent 2026 R1 |
| 판정 | C 반폭 ±0.11 %로 실험 차이(+1.2 %)보다 10배 작음 → 실용적으로 격자 독립. C가 올랐다 내려가 공식 GCI는 계산 못 함 |
| 올린 파일 | summary.csv, result.json, <격자>_axis.csv, <격자>_wall.csv, <격자>_dp_history.csv, <격자>_massflow.txt, images/ |
| 원본 (올리지 않음) | JAEPHIL `C:\cfdwork\ied_v2\05_solve\S3_4_coarse.*.h5`, `S3_4.*.h5`, `S3_4_fine.*.h5` |

| 격자 | 첫 칸 | 셀 | Δp (Pa) | C | 실험 대비 | 반복 상태 |
|---|---|---|---|---|---|---|
| coarse | 0.2 mm | 16,740 | 255.44 | 0.78213 | +1.10 % | 진동 (마지막 1,000번 평균) (std 0.000497 Pa) |
| medium | 0.1 mm | 66,800 | 254.88 | 0.78299 | +1.21 % | 수렴 (잔차 10⁻⁹) (std 0 Pa) |
| fine | 0.05 mm | 267,200 | 255.09 | 0.78267 | +1.17 % | 느린 수렴 (7,000번에서 멈춤) (std 0 Pa) |

- medium 값은 본계산 [V0_S3_4](../V0_S3_4_35.1C_Re372/)와 같은 계산이다.
- `images/mesh_<격자>_*.png`: 격자별 메시 확대 그림(Meshing 화면). `grid_python.png`: 두 점의 격자별 C (Python 그림, V0c2와 같은 그림).
