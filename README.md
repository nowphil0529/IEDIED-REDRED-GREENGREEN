# IEDIED-REDRED-GREENGREEN

IED 프로젝트(쇼크업소버 오리피스 유동, 주로 ANSYS Fluent)의 해석을 노트북 여러 대에서 무인으로 나눠 돌리고, 결과를 이 저장소에 모은다. 운영 방식은 [CAECAE-1](https://github.com/nowphil0529/CAECAE-1)과 같다.

- **기말 평가계획서 (채점 기준, 해야 할 일, 일정, 12/12 마감): [docs/FINAL_PLAN.md](docs/FINAL_PLAN.md)**
- **연구 내용 (중간발표까지의 스토리라인, 참고문헌, 남은 검증): [docs/MIDTERM_SUMMARY.md](docs/MIDTERM_SUMMARY.md)**
- **Golijanek(2023) 오리피스 CFD 검증 v2 (12점, 작업자 시스템 이전): [results/V0_golijanek_v2/](results/V0_golijanek_v2/README.md)**
- **Golijanek 검증 케이스별 정리 (점마다 폴더, CAECAE-1 형식): [ANSYS분석결과/](ANSYS분석결과/README.md)**
- 작업자 설치·사용: [docs/WORKER_GUIDE.md](docs/WORKER_GUIDE.md)
- 시스템 설계: [docs/SYSTEM_DESIGN.md](docs/SYSTEM_DESIGN.md)
- 교훈 모음(CAECAE-1에서 가져옴): [docs/LESSONS.md](docs/LESSONS.md), [docs/caecae/](docs/caecae/)

## 폴더

| 폴더 | 내용 |
|---|---|
| `system/` | 작업자 스크립트(PowerShell). CAECAE-1과 같고, 저장소 이름과 설치 경로만 `system/common.ps1` 맨 위에서 다르다 |
| `scripts/<실험 id>/` | 해석 스크립트(메시, PyFluent, 작업 실행용 `run_*_job.ps1`) |
| `jobs_src/<실험 id>/` | 대기열에 넣을 작업 파일(*.json) |
| `results/<작업 id>/` | 작업자가 올린 결과(result.json, CSV, 그림, 로그) |
| `ANSYS분석결과/<작업ID>_<경우>/` | 케이스별로 정리한 결과(README 정보표, CSV, 그림). 지금은 Golijanek 검증(V0)만 |
| `docs/` | 계획, 근거, 교훈 |
| `templates/` | 작업 틀과 시험 작업 (`fluent_pipe/` = Fluent 작업 기본 틀) |
| `queue` 브랜치 | 작업 상태와 현황판(`STATUS.md`). 작업자가 자동으로 관리한다 |

## 규칙

- 해석 원본 파일(.cas/.dat/.h5, .msh, .rst, wb_project 등)은 올리지 않는다(`.gitignore`). 각 노트북의 `C:\cfdwork\ied-worker\work\<작업 id>\`에 남는다.
- 비밀번호나 서버 정보 파일(server_info.txt 등)은 올리지 않는다.
- 결과는 작업 id별 폴더에 쓴다. 다른 사람의 결과 폴더는 건드리지 않는다.
- 원격이 자주 바뀐다(작업자 자동 커밋). push 전에는 항상 `git pull --rebase`를 한다.
