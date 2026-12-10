# V0 S1_9 48.9 °C Re 921 Golijanek 오리피스 검증 결과

| 항목 | 값 |
|---|---|
| 작업ID | V0 S1_9 |
| 경우 | 온도 48.9 °C (시리즈 S1), 유량 9번 Q 0.4833 L/s, Re_D 920.5 |
| 해석 종류 | Fluent 2D 축대칭 층류 정상, 포물선 입구, 코너 탭 Δp → 유량계수 C (논문 Eq. 1) |
| Fluent 입력 | ρ 846.2 kg/m³, μ 0.0113137 Pa·s, U 0.24614 m/s |
| 메시 | medium, 첫 칸 0.1 mm, 66,800 셀 (mapped quad) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜 | 2026-11-06 (계산 12.4 분, 반복 7,000번) |
| 올린 날짜 | 2026-12-11 |
| 노트북 / ANSYS 버전 | JAEPHIL / ANSYS Student Fluent 2026 R1 |
| 돌린 방법 | 작업자 시스템 이전, Fluent Python 저널로 직접 실행 (`scripts/fl_run_cases.py`) |
| Δp | 실험 589.6 Pa / CFD 580.04 Pa |
| 판정 | C 실험 0.8080 / CFD 0.8142, 오차 +0.77 % (±2 % 안) |
| 반복 수렴 | 진동 (마지막 1,000번 평균), Δp 흔들림 0.650 % |
| 질량 보존 | 입구·출구 차이 3.1e-02 % |
| 재순환 길이 | 구멍 뒤 19.9D |
| 올린 파일 | summary.csv, result.json, run_meta.json, axis.csv, wall.csv, dp_history.csv, massflow.txt, images/ |
| 원본 (올리지 않음) | JAEPHIL `C:\cfdwork\ied_v2\05_solve\S1_9.cas.h5`, `.dat.h5` |

## 파일

- `summary.csv`: 이 점의 입력과 결과 한 줄
- `axis.csv`: 축(r = 0) 위 셀의 x, 속도, 압력 (Fluent export)
- `wall.csv`: 관 벽(r = 25 mm) 셀의 x, 압력 (Fluent export)
- `dp_history.csv`: 반복마다 탭 압력 p_up, p_dn과 Δp (Fluent report file에서 변환)
- `massflow.txt`: Fluent Flux Report (입구·출구 질량유량)
- `images/`: `cfdpost_*.png` = CFD-Post(ANSYS) 화면, `contour_python.png`·`principle_python.png` = Fluent에서 뽑은 유동장 값을 Python으로 그린 그림

## 메모

- 재순환 영역이 하류 20D 출구까지 닿았다(구멍 뒤 19.9D). 50D로 늘린 확인 계산에서 Δp 변화 −0.017 %, 재순환 길이 23.3D ([V0c4](../V0c4_하류길이_50D_S1_9_Re921/)).
- 정상 SIMPLE 계산이 한 값으로 멈추지 않고 진동했다. 표의 Δp·C는 마지막 1,000번 평균이다.
- 격자 3단계 [V0c2](../V0c2_격자수렴_S1_9_Re921/), 균일 입구 [V0c3](../V0c3_입구분포_균일_S3_4_S1_9/), 하류 50D [V0c4](../V0c4_하류길이_50D_S1_9_Re921/), 비정상 [V0c5](../V0c5_비정상_S1_9_Re921/) 확인 점이다.
