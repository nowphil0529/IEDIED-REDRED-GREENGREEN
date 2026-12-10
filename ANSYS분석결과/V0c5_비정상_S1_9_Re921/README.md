# V0c5 비정상 S1_9 Re 921 결과

| 항목 | 값 |
|---|---|
| 작업ID | V0c5 |
| 경우 | S1_9 (Re 921), 정상 SIMPLE이 진동한 점을 비정상으로 다시 풂. Δt 0.002 s × 1,000 스텝 = 2 s, 스텝당 15번 반복 |
| 해석 종류 | Fluent 2D 축대칭 층류 비정상 (정상 해에서 시작), medium 격자 |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜 | 2026-11-06 |
| 올린 날짜 | 2026-12-11 |
| 노트북 / ANSYS 버전 | JAEPHIL / ANSYS Student Fluent 2026 R1 |
| 판정 | 뒤 절반 시간 평균 Δp 579.97 Pa vs 정상 진동 평균 580.04 Pa (-0.012 %) → 진동 평균을 써도 됨 |
| 올린 파일 | summary.csv, result.json, transient_history.csv, images/transient_python.png |
| 원본 (올리지 않음) | JAEPHIL `C:\cfdwork\ied_v2\05_solve\S1_9_transient.*.h5` |

- 한계: Δt 1개, 2 s뿐이다(유체가 영역을 지나는 시간 약 10 s보다 짧음). 감사 문서의 Major 항목(V3)으로 남아 있다.
- `transient_python.png`: Fluent report file 값을 Python으로 그린 Δp 시간 기록.
