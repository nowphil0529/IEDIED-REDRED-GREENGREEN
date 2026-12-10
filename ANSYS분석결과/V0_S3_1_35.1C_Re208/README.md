# V0 S3_1 35.1 °C Re 208 Golijanek 오리피스 검증 결과

| 항목 | 값 |
|---|---|
| 작업ID | V0 S3_1 |
| 경우 | 온도 35.1 °C (시리즈 S3), 유량 1번 Q 0.1715 L/s, Re_D 208.0 |
| 해석 종류 | Fluent 2D 축대칭 층류 정상, 포물선 입구, 코너 탭 Δp → 유량계수 C (논문 Eq. 1) |
| Fluent 입력 | ρ 855.6 kg/m³, μ 0.0179676 Pa·s, U 0.08734 m/s |
| 메시 | medium, 첫 칸 0.1 mm, 66,800 셀 (mapped quad) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜 | 2026-11-06 (계산 6.8 분, 반복 3,094번) |
| 올린 날짜 | 2026-12-11 |
| 노트북 / ANSYS 버전 | JAEPHIL / ANSYS Student Fluent 2026 R1 |
| 돌린 방법 | 작업자 시스템 이전, Fluent Python 저널로 직접 실행 (`scripts/fl_run_cases.py`) |
| Δp | 실험 93.2 Pa / CFD 89.43 Pa |
| 판정 | C 실험 0.7251 / CFD 0.7399, 오차 +2.04 % (±2 % 밖) |
| 반복 수렴 | 수렴 (잔차 10⁻⁹) |
| 질량 보존 | 입구·출구 차이 3.3e-09 % |
| 재순환 길이 | 구멍 뒤 6.6D |
| 올린 파일 | summary.csv, result.json, run_meta.json, axis.csv, wall.csv, dp_history.csv, massflow.txt |
| 원본 (올리지 않음) | JAEPHIL `C:\cfdwork\ied_v2\05_solve\S3_1.cas.h5`, `.dat.h5` |

## 파일

- `summary.csv`: 이 점의 입력과 결과 한 줄
- `axis.csv`: 축(r = 0) 위 셀의 x, 속도, 압력 (Fluent export)
- `wall.csv`: 관 벽(r = 25 mm) 셀의 x, 압력 (Fluent export)
- `dp_history.csv`: 반복마다 탭 압력 p_up, p_dn과 Δp (Fluent report file에서 변환)
- `massflow.txt`: Fluent Flux Report (입구·출구 질량유량)


## 메모

- ±2 % 밖. Δp가 80~90 Pa로 작은 점이라 탭 단순화나 점도 값의 영향이 상대적으로 크다고 보지만 확인하지 않았다.
- 이 점은 유동장 그림을 따로 찍지 않았다. 축·벽 값은 `axis.csv`, `wall.csv`에 있다.
