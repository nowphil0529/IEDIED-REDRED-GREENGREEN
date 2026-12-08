# WP1 작업 현황

결과가 올라올 때와 30분마다 갱신한다. 기준 표는 [ANSYS_해석계획.md](ANSYS_해석계획.md) 4절, 지난 보고는 [WP1_보고기록.md](WP1_보고기록.md).

## 보고 12-08 21:44

- **전체 27개:** 완료 4 (D01, D02, D03, D09) · 계산 중 5 · 대기 18
- **노트북별**
  - nowphil0529 (LAPTOP-IOQEC19P): D05 샤프 20 °C, Fluent 계산 중 (10분째)
  - nowphil0529-2 (JAEPHIL): D07 샤프 30 °C, 시작 (4분째)
  - seongbina02-jpg: D06 샤프 25 °C (9분째)
  - sungpil2da: D04 샤프 15 °C (23분째)
  - yuun28848-hub: D19 라운드 0 °C, **SpaceClaim 단계에서 24분째 진행 보고 없음**
  - KBG0503: 꺼짐 (약 9시간 신호 없음)
- **결과 (샤프):** D01 0 °C Cd 0.737 / F 144.2 N, D02 5 °C Cd 0.761 / F 134.7 N, D03 10 °C Cd 0.782 / F 127.2 N, D09 40 °C Cd 0.841 / F 107.6 N. 모두 수렴(D09는 진동, 마지막 500회 평균).
- **확인할 것:** D19(2025 R2 라운드) 형상 단계 정체 여부. KBG0503이 꺼져 있어 라운드 9개를 yuun28848-hub 한 대가 맡고 있다.

## 작업 (12-08 21:45)

| 작업 | 상태 | 노트북 | 단계 | 내용 | 경과 | Cd | F (N) |
|---|---|---|---|---|---|---|---|
| D01_sharp_T00 | 완료(검토 대기) |  |  |  |  | 0.7366 | 144.2 |
| D02_sharp_T05 | 완료(검토 대기) |  |  |  |  | 0.7608 | 134.7 |
| D03_sharp_T10 | 완료(검토 대기) |  |  |  |  | 0.7815 | 127.2 |
| D04_sharp_T15 | 계산중 | sungpil2da | 시작 전 보고 없음 |  | 23분 |  |  |
| D05_sharp_T20 | 계산중 | nowphil0529 | 4/4 계산 | starting Fluent (7분 전) | 11분 |  |  |
| D06_sharp_T25 | 계산중 | seongbina02-jpg | 시작 전 보고 없음 |  | 9분 |  |  |
| D07_sharp_T30 | 계산중 | nowphil0529-2 | 시작 전 보고 없음 |  | 5분 |  |  |
| D08_sharp_T35 | 대기 |  |  |  |  |  |  |
| D09_sharp_T40 | 완료 | nowphil0529 |  |  |  | 0.8407 | 107.6 |
| D10_chamfer_T00 | 대기 |  |  |  |  |  |  |
| D11_chamfer_T05 | 대기 |  |  |  |  |  |  |
| D12_chamfer_T10 | 대기 |  |  |  |  |  |  |
| D13_chamfer_T15 | 대기 |  |  |  |  |  |  |
| D14_chamfer_T20 | 대기 |  |  |  |  |  |  |
| D15_chamfer_T25 | 대기 |  |  |  |  |  |  |
| D16_chamfer_T30 | 대기 |  |  |  |  |  |  |
| D17_chamfer_T35 | 대기 |  |  |  |  |  |  |
| D18_chamfer_T40 | 대기 |  |  |  |  |  |  |
| D19_round_T00 | 계산중 | yuun28848-hub | 1/4 형상 | SpaceClaim (24분 전) | 25분 |  |  |
| D20_round_T05 | 대기 |  |  |  |  |  |  |
| D21_round_T10 | 대기 |  |  |  |  |  |  |
| D22_round_T15 | 대기 |  |  |  |  |  |  |
| D23_round_T20 | 대기 |  |  |  |  |  |  |
| D24_round_T25 | 대기 |  |  |  |  |  |  |
| D25_round_T30 | 대기 |  |  |  |  |  |  |
| D26_round_T35 | 대기 |  |  |  |  |  |  |
| D27_round_T40 | 대기 |  |  |  |  |  |  |

계산중 5, 대기 18, 완료 1, 완료(검토 대기) 3

## 노트북

| 노트북 | ANSYS | 상태 | 작업 | 마지막 신호 |
|---|---|---|---|---|
| KBG0503 | 2025 R2 | idle |  | 8.9시간 전 |
| nowphil0529-2 | 2026 R1 | running | D07_sharp_T30 | 0분 전 |
| nowphil0529 | 2026 R1 | running | D05_sharp_T20 | 1분 전 |
| seongbina02-jpg | 2026 R1 | running | D06_sharp_T25 | 4분 전 |
| sungpil2da | 2026 R1 | running | D04_sharp_T15 | 3분 전 |
| yuun28848-hub | 2025 R2 | running | D19_round_T00 | 25분 전 |
