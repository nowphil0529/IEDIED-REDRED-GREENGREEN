# IED 수업 과제: ANSYS Fluent 실습 기록 (2026-10-30 ~ 11-04)

IED 프로젝트를 시작하기 전에 수업 과제(Lecture 05, 06)를 PyFluent 스크립트로 풀었다. 그 기록이다. 원래 위치는 한 노트북의 `Desktop\2026-2\IED\ansys_analysis\`이고, 여기로 옮겨 정리했다. 오리피스 CFD도 같은 방식(2D 축대칭, 직접 만든 사각 격자, 이론값과 비교)으로 하므로 출발점으로 쓴다.

## 한눈에 보기

| 과제 | 내용 | 결과 (이론값 대비) | 폴더 |
|---|---|---|---|
| Lecture 05 실습 | 원관 층류(공기, Re 13.7) x = 5 mm 속도 분포, 격자 20×10 대 80×40 | 손계산 포물선과 비교 그림 | `week05/run_20x10`, `run_80x40` |
| Lecture 05 과제 1 (Topic 2) | 같은 원관에서 단면 속도 분포, 입구 길이, **격자 5종 비교** | 입구 길이 5.0 → 12.4 → 15.6 → 15.8 → 16.0 mm로 수렴. 손계산 0.05·Re·D = 13.7 mm보다 약 17 % 길다(낮은 Re에서 근사식 한계). 완전 발달 벽 전단응력 오차 −0.02 % (160×80) | `week05/assignment1/` |
| Lecture 06 Problem 3 | 원관 난류(공기, Re 13,690), k-ε + Enhanced Wall Treatment, 500×20 격자 | Darcy f = 0.0315 (벽 마찰·압력 구배 두 방법이 일치). Moody 0.0285 대비 +10.6 % | `week06/problem3_turbulent_pipe/` |
| Lecture 06 과제 1 (Topic 3) | ① f 손계산(Re 1,000: 0.064, Re 10,000: 0.0309) ② Problem 3의 f ③ Couette 유동 벽에 걸리는 힘 | Couette 힘 2.1473×10⁻³ N, 손계산과 오차 10⁻⁷ % | `week06/assignment1_topic3.md`, `couette_assignment/`, `couette_baseline/` |
| MAPDL 동작 확인 | 외팔보 처짐 | 이론값과 오차 0.07 % | `test_beam.py` |

자세한 풀이는 각 폴더의 `answers.md`(week06은 `assignment1_topic3.md`)에 있다.

## 오리피스 CFD에 가져갈 교훈

- **격자:** 성긴 격자(Δx가 입구 길이와 비슷)에서는 입구 영역을 2~3개 점으로만 표현해 입구 길이를 짧게 잡는다. 20×10이 손계산과 가까웠던 것은 오차가 우연히 상쇄된 결과였다. 격자 수렴을 꼭 확인한다(V2 GCI).
- **모서리 특이점:** 입구 모서리의 벽 전단응력 최댓값은 격자를 촘촘히 할수록 계속 커지고 수렴하지 않는다. 오리피스 샤프 입구 모서리에서도 같은 일이 생기므로, 국소 최댓값 대신 Δp나 Cd 같은 적분량을 비교한다.
- **2D 힘과 Cf:** Fluent 2D의 힘은 Reference Depth에 비례한다. Cf를 구하려면 Reference Values(ρ, V)를 직접 설정해야 한다.
- **축대칭:** 축 방향 속도 필드 이름은 `axial-velocity`다(`x-velocity`가 아니다).
- **완전 발달 구간:** 관 전체 압력강하로 f를 구하면 입구 영역 때문에 커진다(0.0355 대 0.0315). 측정 구간을 입구와 출구에서 떨어뜨린다.
- 나머지 PyFluent 사용 시 주의점은 `cfd_lab/README.md`의 Notes에 있다.

## 폴더

| 경로 | 내용 |
|---|---|
| `cfd_lab/` | 열려 있는 Fluent GUI 세션 하나에 짧은 스크립트로 명령을 보내는 도구(대화형). 사용법은 `cfd_lab/README.md`. 원래 `ansys_analysis\.venv`의 파이썬으로 실행했다 |
| `cfd_lab/geometry/rect_axisym.py` | 사각 영역(축대칭·평면) 격자 생성기 |
| `week05/` | `make_mesh.py` → `run_fluent.py` → `compare_x5.py` (실습), `assignment1/` (과제, `plot_mesh_study.py`) |
| `week06/` | 과제 1 Topic 3, Problem 3, Couette 두 케이스 |
| `test_beam.py` | PyMAPDL 외팔보 검증 예제 |
| `ENV_NOTES.md` | 원래 작업 폴더의 Claude 메모(설치 경로, 알려진 문제). 경로는 원래 노트북 기준이다 |

## 저장소에 넣지 않은 것

- 해석 원본(`work/`의 .cas.h5, .dat.h5, .msh, .trn 저널): `.gitignore` 대상. 각 폴더의 `case.json`과 스크립트로 다시 만들 수 있다. `answers.md`에 적힌 `work/pipe.cas.h5` 같은 파일은 원래 노트북에만 있다.
- 강의 PDF(Lecture05, Lecture06): 공개 저장소라서 넣지 않았다.
- `cfd_lab/session/`(Fluent 세션 정보에 비밀번호가 들어 있다), MAPDL 임시 폴더 `run/`, week05와 같은 내용인 `backup/`.
