# V0 S3_4 35.1 °C Re 372 Golijanek 오리피스 검증 결과

| 항목 | 값 |
|---|---|
| 작업ID | V0 S3_4 |
| 경우 | 온도 35.1 °C (시리즈 S3), 유량 4번 Q 0.3064 L/s, Re_D 371.5 |
| 해석 종류 | Fluent 2D 축대칭 층류 정상, 포물선 입구, 코너 탭 Δp → 유량계수 C (논문 Eq. 1) |
| Fluent 입력 | ρ 855.6 kg/m³, μ 0.0179676 Pa·s, U 0.15605 m/s |
| 메시 | medium, 첫 칸 0.1 mm, 66,800 셀 (mapped quad) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜 | 2026-11-06 (계산 5.5 분, 반복 2,991번) |
| 올린 날짜 | 2026-12-11 |
| 노트북 / ANSYS 버전 | JAEPHIL / ANSYS Student Fluent 2026 R1 |
| 돌린 방법 | 작업자 시스템 이전, Fluent Python 저널로 직접 실행 (`scripts/fl_run_cases.py`) |
| Δp | 실험 261.3 Pa / CFD 254.88 Pa |
| 판정 | C 실험 0.7736 / CFD 0.7830, 오차 +1.21 % (±2 % 안) |
| 반복 수렴 | 수렴 (잔차 10⁻⁹) |
| 질량 보존 | 입구·출구 차이 6.1e-10 % |
| 재순환 길이 | 구멍 뒤 11.1D |
| 올린 파일 | summary.csv, result.json, run_meta.json, axis.csv, wall.csv, dp_history.csv, massflow.txt, images/ |
| 원본 (올리지 않음) | JAEPHIL `C:\cfdwork\ied_v2\05_solve\S3_4.cas.h5`, `.dat.h5` |

## 파일

- `summary.csv`: 이 점의 입력과 결과 한 줄
- `axis.csv`: 축(r = 0) 위 셀의 x, 속도, 압력 (Fluent export)
- `wall.csv`: 관 벽(r = 25 mm) 셀의 x, 압력 (Fluent export)
- `dp_history.csv`: 반복마다 탭 압력 p_up, p_dn과 Δp (Fluent report file에서 변환)
- `massflow.txt`: Fluent Flux Report (입구·출구 질량유량)
- `images/`: `cfdpost_*.png` = CFD-Post(ANSYS) 화면, `contour_python.png`·`principle_python.png` = Fluent에서 뽑은 유동장 값을 Python으로 그린 그림

## 메모

- 격자 3단계 확인 점이다: [V0c1](../V0c1_격자수렴_S3_4_Re372/). 균일 입구 확인: [V0c3](../V0c3_입구분포_균일_S3_4_S1_9/).
