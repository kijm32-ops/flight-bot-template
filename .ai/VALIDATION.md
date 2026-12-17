# Validation

프로젝트에 맞게 아래 명령을 실제 명령으로 교체한다.
확인하지 않은 명령은 임의로 작성하지 않는다.

## Pre-check

- `git status`
- placeholder 검사: `<REQUIRED:`

## Backend

- <REQUIRED:BACKEND_VALIDATION_OR_NONE>

## Frontend

- <REQUIRED:FRONTEND_VALIDATION_OR_NONE>

## Database

- <REQUIRED:DATABASE_VALIDATION_OR_NONE>

## Behavioral verification (when behavior changes)

프로젝트에 실제 실행 가능한 검증 경로가 있다면 해당 명령, 테스트 또는 수동 재현 절차를 기록한다. 확인하지 않은 명령이나 실행 경로를 만들어 넣지 않는다.

- 검증 대상: 변경된 사용자 관찰 동작, 진입점 및 영향을 받는 주요 호출자/의존 기능
- 재현 절차: 실제 사용 가능한 명령/경로, 입력 조건, 기대되는 관찰 결과
- 실행 결과: `PASS` / `FAIL` / `NOT_MEASURED` 중 하나와 관찰 증거(실제 로그, 테스트 결과, 화면 확인 등)를 완료 보고에 기록
- 실행 환경이 없어 확인하지 못한 경우에는 `NOT_MEASURED`와 제약을 명시하며 `PASS`로 보고하지 않음
- lint, build, Harness `verify`의 통과를 실제 기능 검증의 대체 증거로 사용하지 않음
- 문서 작업 등 기능 변화가 없는 변경에는 불필요한 앱 실행 검증을 요구하지 않음

## Final

- `git diff --check`
- `git diff`
- 예상 외 파일 변경 여부 확인
