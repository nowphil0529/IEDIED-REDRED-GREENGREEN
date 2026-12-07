# Claude Code 메모 (이 저장소)

- 이 저장소는 CAECAE-1과 같은 무인 병렬 해석 시스템이다. 처음 읽을 것: README.md, docs/SYSTEM_DESIGN.md, docs/WORKER_GUIDE.md, docs/LESSONS.md.
- 해석은 작업자(system/worker.ps1)가 돌린다. Claude는 작업 파일(jobs_src/)과 스크립트(scripts/)를 만들고, 결과(results/)를 검토한다.
- 새 Fluent 작업은 templates/fluent_pipe/의 형식을 따른다: 메시 → PyFluent 일괄 실행 → result.json(검사할 값) + summary.csv + notes.md. 결과가 이번 실행에서 새로 생겼는지, 값이 바뀌었는지, 0이 아닌지 검사한다.
- 작업을 넣기 전에 스크립트를 main에 push한다. push 전에는 항상 `git pull --rebase`.
- 해석 원본(.cas/.dat/.h5/.msh)과 server_info 파일은 커밋하지 않는다.
- 문서는 한국어로 쓴다. 스크립트 주석과 로그는 영어로 쓴다(Windows PowerShell 5.1 인코딩 문제). 한글이 든 .ps1은 UTF-8 BOM으로 저장한다.
