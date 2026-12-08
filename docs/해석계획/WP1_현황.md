# WP1 작업 현황

결과가 올라올 때와 30분마다 갱신한다. 기준 표는 [ANSYS_해석계획.md](ANSYS_해석계획.md) 4절, 지난 보고는 [WP1_보고기록.md](WP1_보고기록.md).

## 결과 보고 12-09 01:42 — D21 완료

- **D21 라운드 10 °C** (nowphil0529, LAPTOP-IOQEC19P, 7분): 300회에 수렴. **Cd 0.807, F 119.4 N.** 같은 10 °C 샤프(D03, 127.2 N)보다 6 % 작다.
- **라운드 지금까지:** 0 °C 135.9 · 5 °C 126.8 · 10 °C 119.4 · 20 °C 108.6 · 40 °C 95.4 N.
- **이어서:** 이 노트북이 D24 라운드 25 °C를 시작했다. 계산 중 5 (D10 sungpil2da 132분, D11 seongbina02-jpg 120분, D13 nowphil0529-2 재시도, D22 uirim9-star, D24 nowphil0529) · 완료 19 · 대기 2 · 보류 1 (D06).

## 작업 (12-09 01:42)

| 작업 | 상태 | 노트북 | 단계 | 내용 | 경과 | Cd | F (N) |
|---|---|---|---|---|---|---|---|
| D01_sharp_T00 | 완료(검토 대기) |  |  |  |  | 0.7366 | 144.2 |
| D02_sharp_T05 | 완료(검토 대기) | sungpil2da |  |  |  | 0.7608 | 134.7 |
| D03_sharp_T10 | 완료(검토 대기) |  |  |  |  | 0.7815 | 127.2 |
| D04_sharp_T15 | 완료(검토 대기) | sungpil2da |  |  |  | 0.7991 | 121.2 |
| D05_sharp_T20 | 완료(검토 대기) | nowphil0529 |  |  |  | 0.8137 | 116.5 |
| D06_sharp_T25 | 대기 |  |  |  |  |  |  |
| D07_sharp_T30 | 완료(검토 대기) |  |  |  |  | 0.8341 | 110.1 |
| D08_sharp_T35 | 완료(검토 대기) | nowphil0529 |  |  |  | 0.8393 | 108.3 |
| D09_sharp_T40 | 완료 |  |  |  |  | 0.8407 | 107.6 |
| D10_chamfer_T00 | 계산중 | sungpil2da | 4/4 계산 | starting Fluent (2.2시간 전) | 133분 |  |  |
| D11_chamfer_T05 | 계산중 | seongbina02-jpg | 시작 전 보고 없음 |  | 120분 |  |  |
| D12_chamfer_T10 | 완료(검토 대기) | uirim9-star |  |  |  | 0.8090 | 118.7 |
| D13_chamfer_T15 | 계산중 | nowphil0529-2 | 시작 전 보고 없음 |  | 2분 |  |  |
| D14_chamfer_T20 | 완료(검토 대기) |  |  |  |  | 0.8442 | 108.2 |
| D15_chamfer_T25 | 완료(검토 대기) | uirim9-star |  |  |  | 0.8585 | 104.3 |
| D16_chamfer_T30 | 완료(검토 대기) | nowphil0529 |  |  |  | 0.8710 | 100.9 |
| D17_chamfer_T35 | 완료(검토 대기) | uirim9-star |  |  |  | 0.8821 | 98.1 |
| D18_chamfer_T40 | 완료 |  |  |  |  | 0.8915 | 95.7 |
| D19_round_T00 | 완료(검토 대기) | nowphil0529 |  |  |  | 0.7588 | 135.9 |
| D20_round_T05 | 완료(검토 대기) | uirim9-star |  |  |  | 0.7843 | 126.8 |
| D21_round_T10 | 완료(검토 대기) | nowphil0529 |  |  |  | 0.8065 | 119.4 |
| D22_round_T15 | 계산중 | uirim9-star | 4/4 계산 | starting Fluent (3분 전) | 5분 |  |  |
| D23_round_T20 | 완료(검토 대기) |  |  |  |  | 0.8430 | 108.6 |
| D24_round_T25 | 계산중 | nowphil0529 | 1/4 형상 | SpaceClaim (0분 전) | 0분 |  |  |
| D25_round_T30 | 대기 |  |  |  |  |  |  |
| D26_round_T35 | 대기 |  |  |  |  |  |  |
| D27_round_T40 | 완료(검토 대기) |  |  |  |  | 0.8928 | 95.4 |

계산중 5, 대기 3, 완료 2, 완료(검토 대기) 17

## 노트북

| 노트북 | ANSYS | 상태 | 작업 | 마지막 신호 |
|---|---|---|---|---|
| KBG0503 | 2025 R2 | idle |  | 12.9시간 전 |
| nowphil0529-2 | 2026 R1 | running | D13_chamfer_T15 | 2분 전 |
| nowphil0529 | 2026 R1 | running | D24_round_T25 | 0분 전 |
| seongbina02-jpg | 2026 R1 | running | D11_chamfer_T05 | 3분 전 |
| sungpil2da | 2026 R1 | running | D10_chamfer_T00 | 0분 전 |
| uirim9-star | 2025 R2 | running | D22_round_T15 | 0분 전 |
| yuun28848-hub | 2025 R2 | running | D19_round_T00 | 4.4시간 전 |
