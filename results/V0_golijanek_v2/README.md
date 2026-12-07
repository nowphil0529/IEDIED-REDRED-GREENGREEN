# V0: Golijanek(2023) 오리피스 CFD 검증 (v2, 2026-11-06)

Golijanek-Jędrzejczyk & Mrowiec, *Scientific Reports* 13, 15411 (2023)의 원통형 오리피스 실험을 ANSYS Fluent로 다시 계산해 유량계수 C를 비교한 기록이다. 작업자 시스템이 생기기 전에 한 노트북(nowphil0529, `C:\cfdwork\ied_v2`)에서 직접 돌렸다. 이 폴더는 그 원본 폴더를 같은 구조로 옮긴 것이다.

**설계변수, 설정, 메시, 수렴, 결과를 한 번에 정리한 문서: [VALIDATION_SUMMARY.md](VALIDATION_SUMMARY.md)**

[MIDTERM_SUMMARY.md](../../docs/MIDTERM_SUMMARY.md) 4.1절의 V1~V4와 겹친다. 무엇이 끝났고 무엇이 남았는지는 아래 "검증 항목과의 관계"에 정리했다.

## 1. 해석 조건

| 항목 | 값 |
|---|---|
| 형상 | D 50 mm, d 25 mm (β = 0.5), 오리피스 길이 25 mm (L/d = 1), 샤프 입구 |
| 모델 | 2D 축대칭, 비압축, 층류, 정상 (SIMPLE). 에너지식 없음 |
| 영역 | 상류 30D, 하류 20D (확인용 하류 50D 1케이스) |
| 경계 | 속도 입구(완전발달 포물선, 확인용 균일 2케이스), 압력 출구 0 Pa |
| 비교량 | 코너 탭 차압 Δp → C (논문 Eq. 1) |
| 계산점 | 논문 Table 1 중 12점 (Re_D 121~921) |
| 도구 | Workbench(SpaceClaim, Meshing) + Fluent 2026 R1 내부 Python 저널 |

## 2. 결과 요약

| 항목 | 값 |
|---|---|
| C 오차 (CFD − 실험) | +0.64 ~ +2.10 %, 평균 +1.25 % |
| ±2 % 안 | 12점 중 10점 (S3_1 +2.04 %, S1_1 +2.10 %가 밖) |
| 고 Re 평탄 구간 C | 0.809 (논문 0.8036, +0.7 %) |
| 격자 3단계 S3_4 (Re 372) | C 0.7821 / 0.7830 / 0.7827 (coarse/medium/fine), 반폭 0.11 % |
| 격자 3단계 S1_9 (Re 921) | C 0.8075 / 0.8142 / 0.8174, 반폭 **1.2 %** (격자 불확도로 사용) |
| 정상해 수렴 | Re_D 약 500 이상 5점은 정상 SIMPLE이 진동 → 마지막 구간 평균값 사용 |
| 비정상 확인 (S1_9, Re 921) | 시간 평균 Δp가 정상 평균과 −0.01 % 차이 |
| 하류 20D → 50D (S1_9) | Δp −0.02 % |
| 포물선 → 균일 입구 | S3_4 −0.01 %, S1_9 +0.75 % (Δp) |

점별 값은 [06_results/results.csv](06_results/results.csv), 격자·비정상 확인은 [06_results/verify.json](06_results/verify.json)에 있다.

## 3. 검증 항목과의 관계

| 검증 | 이 폴더 | 남은 것 |
|---|---|---|
| V1 방법 검증 (36점) | 12점 완료 | 나머지 24점 |
| V2 격자 수렴 (GCI) | 3단계 격자 2점(S3_4, S1_9). 반폭 비교만 했고 GCI 공식은 미적용. S1_9는 격자가 세밀할수록 C가 계속 올라감 | Celik 절차로 GCI 계산, 고 Re 격자 확인 |
| V3 정상 가정 | Re 921 비정상 1회 (Δt 0.002 s, 1000 스텝) | 시간 해상도 확인 (감사 문서 Major 항목) |
| V4 영역 길이 | 하류 50D 1케이스 | 상류 길이 변경 |

## 4. 주의 (감사에서 찾은 것)

[08_audit/CFD_Analysis_Explanation.md](08_audit/CFD_Analysis_Explanation.md)와 [08_audit/CFD_Actual_Setup_Audit.xlsx](08_audit/CFD_Actual_Setup_Audit.xlsx)는 2026-11-14에 실제 Case 파일 설정을 하나씩 대조한 결과다.

- 보고서(07_report)에는 초기화가 Hybrid라고 적혀 있지만, 실제 Case는 **Standard(모두 0에서 시작)**다.
- 진동한 Case의 continuity 잔차는 10⁻²~10⁻¹ 수준이다. 보고서의 "10⁻²~10⁻⁴"보다 크다.
- 고 Re 정상해 미수렴, 출구 역류, 격자 독립성 방법, 비정상 시간 해상도가 Major 항목으로 남아 있다.

## 5. 폴더

| 폴더 | 내용 |
|---|---|
| `00_paper/` | 논문 그림 판독, 데이터 정리표(`review_table.csv`), 페이지 이미지 |
| `01_handcalc/` | 입구 길이·입구 속도 분포 손계산 |
| `02_geometry/` | SpaceClaim 형상(.scdocx), 도메인 그림 |
| `03_mesh/` | 격자 3단계 그림 (메시 파일 .msh는 올리지 않음) |
| `04_setup/` | 반복 수 설정 |
| `05_solve/` | 케이스별 질량유량(`*_massflow.txt`), 탭 압력 이력(`hist_*.out`), 요약(`summary.jsonl`, `dp_table.json`, `transient.json`) |
| `06_results/` | 결과표, 그림, 축·벽 분포 CSV(`csv/*_axis.csv`, `*_wall.csv`), 3D 후처리 그림 |
| `07_report/` | 보고서 HTML(`index.html`), PDF 2종 |
| `08_audit/` | 실제 설정 감사 문서·엑셀 |
| `manual/` | 교수님 발표용 설정 매뉴얼(`site/manual.html`)과 화면 캡처 자동화 스크립트 |
| `scripts/` | 형상·메시·Fluent 실행·후처리·보고서 생성 스크립트 |

## 6. 올리지 않은 것 (원래 노트북에만 있음)

- Fluent Case/Data(`05_solve/*.cas.h5`, `*.dat.h5`, 약 160 MB), 메시(`*.msh`), Workbench 프로젝트(`wb/`)
- 전체 유동장 CSV(`06_results/csv/*_field.csv`, 약 230 MB)
- 원본 화면 캡처(`shots/`, `manual/shots/`, 약 45 MB). 보고서·매뉴얼에 쓴 그림은 `07_report/img/`, `manual/site/img/`에 들어 있다
- Fluent 로그(`logs/`, `*.trn`)

스크립트 안의 경로는 원래 위치(`C:\cfdwork\ied_v2`) 기준이다. 다시 돌리려면 경로를 바꿔야 한다.
