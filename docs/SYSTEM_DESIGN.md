# 병렬 해석 시스템 설계

CAECAE-1의 설계([CAECAE-1 docs/SYSTEM_DESIGN.md](https://github.com/nowphil0529/CAECAE-1/blob/main/docs/SYSTEM_DESIGN.md))를 그대로 쓴다. 이 문서에는 다른 점만 적는다(2026-12-07).

## 같은 점

- GitHub 저장소를 작업 게시판 겸 결과 보관소로 쓴다. `queue` 브랜치에는 작업 상태를, `main`에는 스크립트와 결과를 둔다.
- 작업은 queue → running → review → done 순서로 간다. 실패하면 failed로 간다.
  - 재시도는 `max_retries`까지 한다.
  - 생존 신호가 30분 끊기면 다른 노트북이 이어서 한다.
  - 같은 묶음에서 2번 연속 실패하면 묶음을 멈춘다.
- 해석은 정해진 PowerShell 작업자가 돌린다. Claude Code는 다음을 맡는다.
  - 작업 파일과 스크립트 만들기
  - 실패 로그 분석
  - 결과 검토와 보고서
- 결과 인정 조건은 다음과 같다.
  - 종료 코드가 0
  - `result.json`이 이번 실행에서 새로 생겼음
  - `outputs`의 파일이 모두 있음
  - `checks` 통과

## 다른 점

| 항목 | CAECAE-1 | 이 저장소 |
|---|---|---|
| 해석 | Workbench Mechanical 정적·모달·열, Fluent 일부 | 주로 Fluent (PyFluent 일괄 실행) |
| 작업자 폴더 | `C:\cfdwork\cae-worker` (`CAE_WORKER_HOME`) | `C:\cfdwork\ied-worker` (`IED_WORKER_HOME`) |
| 저장소 받는 위치(수동) | `C:\cfdwork\CAECAE-1` | `C:\cfdwork\IEDIED-REDRED-GREENGREEN` |
| ANSYS 동시 실행 방지 | ANSYS 프로세스가 떠 있으면 기다림 | 위에 더해 노트북 공용 잠금 `Global\cfdwork-ansys-job` (두 저장소 작업자를 한 노트북에서 같이 켜도 됨) |
| 점검 스크립트 | Mechanical 언어 lang=ko면 FAIL | WARN (Fluent는 상관없음), PyFluent 확인·설치(`-Fix`) 추가 |
| 현황 요약 | 모터 하우징 값(N_min 등) 고정 | 작업 파일의 `summary_keys` (없으면 result.json 숫자 앞 4개) |

## Fluent 작업에서 꼭 검사할 것 (CAECAE-1 교훈)

- `iterate`가 오류를 내도 예외가 나지 않는다. 반복 전후 값이 같으면 실패로 처리한다.
- 핵심 값이 0이거나 비어 있으면 실패로 처리한다(`nonzero`, `min`/`max` 검사).
- 수렴 판정은 잔차가 아니라 관심 값(압력 강하, 유량 등)의 변화로 하고, 질량 수지를 같이 본다.
- 학생판의 셀 한도 안인지 확인한다(작업 파일 `checks`에 `cells` 최대값).
- 한글 사용자 이름이면 `TEMP`와 `USERPROFILE`을 영어 경로로 바꾼다(작업자와 스크립트가 처리).

## 정할 것

| 항목 | 상태 |
|---|---|
| 저장소 공개 범위 | 지금 **공개(public)**. CAECAE-1은 비공개. 결과·보고서가 외부에 보여도 되는지 정할 것 |
| 팀원 권한 | sungpil2da 협업자. uirim9-star, yuun28848-hub, seongbina02-jpg, KBG0503 초대 대기 (2026-12-07) |
| 노트북 | 미정 (CAECAE-1과 같은 노트북이면 작업자만 하나 더 설치) |
| 연구 계획(케이스, 매개변수) | 미정 → `docs/`에 계획을 쓰고 `jobs_src/`로 쪼갠다 |
