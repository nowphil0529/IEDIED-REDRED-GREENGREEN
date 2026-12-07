# Ansys 과제 작업 폴더

사용자는 학생이며 Ansys Student 2026 R1을 이 노트북(Windows 11)에 설치해 두었다. 응답은 한국어로 한다.

## 환경
- Ansys: `C:\Program Files\ANSYS Inc\ANSYS Student\v261`
  - MAPDL: `...\v261\ansys\bin\winx64\ANSYS261.exe`
  - Fluent: `...\v261\fluent\ntbin\win64\fluent.exe` (PyFluent로 실행 확인함)
- 작업 폴더: `C:\Users\user\Desktop\2026-2\IED\ansys_analysis` (2026-10-30에 `C:\Users\user\ansys-work`에서 옮김). 경로에 한글을 넣지 않는다 (Fluent/MAPDL 경로 문제).
- 파이썬 가상환경: 작업 폴더의 `.venv` (실행은 `.venv\Scripts\python.exe`, pip는 `python -m pip`로)
  - 설치됨: ansys-mapdl-core, ansys-fluent-core, matplotlib, numpy, pyvista
- 검증된 예제: `test_beam.py` (외팔보 처짐, 이론값과 오차 0.07%). 새 스크립트의 MAPDL 실행 방식은 이 파일을 참고한다.
- 학생 라이선스는 매년 만료된다 (2025 R1은 2026-01-31에 만료됨). 라이선스 오류가 나면 우회하지 말고 사용자에게 새 버전 설치를 안내한다.

- 인터랙티브 Fluent: `cfd_lab\` (사용법은 `cfd_lab\README.md`). 열려 있는 Fluent GUI 세션 하나에 짧은 스크립트로 명령을 보낸다. 학생 라이선스는 Fluent를 동시에 하나만 실행할 수 있으니 새로 띄우기 전에 `session_status.py`로 확인한다.

## 작업 방식
- 과제는 주차별 폴더로 정리한다 (`week05\`, `week06\` ...). 강의 PDF 사본과 결과(case.json, work\, 그래프, answers.md)를 같이 둔다. 공용 Fluent 도구는 `cfd_lab\`에 둔다. 문제 파일(PDF/이미지)을 먼저 읽고, 주어진 값(하중, 치수, 물성, 단위)을 정리해 사용자에게 확인받은 뒤 푼다.
- Ansys는 GUI를 클릭하지 않고 PyMAPDL/PyFluent 스크립트로 조작한다.
- 결과는 반드시 손계산/이론값과 비교해 검증하고, 오차를 보고한다. 검증하지 못했으면 그렇게 말한다.
- 학생 버전은 노드/요소 수 제한이 있다. 제한 때문에 큰 모델은 못 돌릴 수 있다.
- 단위계는 SI(m, N, Pa)로 통일하고 스크립트 맨 위에 명시한다.
- 삭제, 프로그램 설치, 작업 폴더 밖 수정은 먼저 사용자에게 묻는다.

## 알려진 문제 (CAE 프로젝트에서 확인, 2026-11-03)
- Workbench Mechanical이 시작하자마자 충돌하면(AnsysWBU heap corruption, "Unable to set display parameters") `%APPDATA%\Ansys\v261\languagesettings.txt`가 `lang=ko`인지 확인한다. Mechanical에는 한국어가 없어 충돌한다 → `lang=en-us`로 바꾼다 (원본 백업, 사용자 확인 후).
- Fluent iterate 오류(예: "uninitialized flow field")는 PyFluent에서 예외로 오지 않는다. 반복 전후 결과값이 그대로면 오류로 본다.
- PyFluent `connect()`로 받은 solver 객체를 변수로 유지해야 한다. `solver.settings`만 남기면 gRPC 연결이 끊긴다.

## 다른 컴퓨터로 옮길 때
- 이 폴더를 `.venv` 빼고 같은 위치(`Desktop\2026-2\IED\ansys_analysis`)에 복사하고, `.venv`는 새로 만든다 (`py -3.11 -m venv .venv` 후 ansys-mapdl-core, ansys-fluent-core, matplotlib, numpy, pyvista 설치 — 설치 전 사용자 확인).
- 위 `환경` 항목의 경로(`C:\Users\user\...`)가 새 컴퓨터와 다르면 이 파일과 스크립트의 경로를 고친다.
- 한글 경로 금지, 학생 라이선스 솔버 1개 제한은 그대로 적용된다.

## 사용자 PC 참고
- 네트워크에서 `code.visualstudio.com`이 막혀 있다. 일부 Microsoft 주소는 접속이 안 될 수 있다.
- 전원 연결 시 절전/최대 절전은 꺼 둠 (원격 접속용).
