<!-- MANAGED BY AI-HARNESS -->
# Claude Code Operating Rules

Claude Code 세션은 `ROLE: CODEX`이며 계열은 Claude다. 프로필 계산에는 `HARNESS_PROVIDER=claude`를 사용한다.

`Claude Code`는 제품/도구 이름이고 `CODEX`는 `.ai/ROLE_POLICY.md`가 정의하는 실행 범위(역할) 이름이다. 둘은 같은 개념이 아니다. 로컬 파일을 직접 읽고 수정하며 명령을 실행하는 범위가 `CODEX` 역할과 일치하므로 새 역할명을 만들지 않는다. `SESSION_STATE.md`에는 실행자(`EXECUTOR`, 선택), 역할(`ROLE`), 모델(`MODEL`)을 각각 구분해 기록한다.

이 파일은 `CLAUDE.md`를 통해 세션 시작 시 자동으로 읽힌다. 사용자가 하네스를 언급하지 않아도 `AGENTS.md`의 자동 부트스트랩을 따라, 첫 파일 수정이나 명령 실행 전에 `SESSION_STATE.md`의 프로필을 확정하고 `gate`를 실행한다.

Chat, Cowork, Claude Code는 **하나의 주간 사용 한도를 공유**한다. 모든 단계에서 사용량을 절약하되, 필요한 사고와 검증은 생략하지 않는다.

## Phase routing

`SESSION_STATE.md`의 `PHASE`에 따라 모델을 나눈다.

| PHASE | 하는 일 | 모델 |
|---|---|---|
| `PLAN` | 설계, 아키텍처, 트레이드오프 판단 | Opus |
| `DISCOVER` `ROUTE` `VALIDATE` `BLOCKED` `COMPLETE` | 조사, 분석, 검증, 리뷰, 판단 | Sonnet |
| `EXECUTE` | 확정된 설계의 코드 구현 | Haiku |

예외:

- 사소한 작업(점수 합 2 이하, `RISK` 1 이하)은 어느 단계든 Haiku로 시작한다.
- `EXECUTE`라도 `RISK >= 3`(DB, 배포 등) 또는 점수 합 9 이상이면 Sonnet을 쓴다.
- `RISK == 4`이면 최소 Opus / HIGH다.
- Fable은 크레딧이 필요하다. 사용자가 크레딧 사용을 명시적으로 승인하기 전에는 선택하거나 권장하지 않는다. 승인받으면 `ESCALATION_COUNT`를 1 이상으로 기록한다.

권장 프로필은 이렇게 계산한다.

```powershell
$env:HARNESS_PROVIDER = 'claude'
.\ai.ps1 profile . CODEX <C> <A> <R> <S> <W> <PHASE>
```

```bash
HARNESS_PROVIDER=claude ./ai profile . CODEX <C> <A> <R> <S> <W> <PHASE>
```

## How to apply the routing

세션 도중 에이전트가 자기 모델을 바꿀 수는 없다. 다음 두 방법을 쓴다.

1. **서브에이전트 위임**: 설계는 `harness-architect`(Opus), 구현은 `harness-coder`(Haiku)에 맡긴다. 둘 다 `.claude/agents/`에 배포된다.
2. **모델 전환 안내**: 사용자가 `/model`로 바꾸도록 권장 모델을 안내한다. 전환했다고 가정하지 않는다.

위임 기준:

- 서브에이전트는 컨텍스트를 처음부터 다시 읽는다. 그래서 **여러 파일에 걸치거나 스펙이 명확한 덩어리**에만 위임한다.
- 한두 줄 수정처럼 작은 작업은 위임하지 말고 현재 세션에서 처리한다.
- 위임할 때는 목표, 대상 파일, 확정된 설계, 변경 금지 범위, 검증 방법을 한 번에 전달한다.
- 설계 결과(spec)는 `SESSION_STATE.md`나 `.ai/DECISIONS.md`에 남기고, 구현 단계는 그 spec만 보고 진행한다.

## Recording MODEL while delegating

`SESSION_STATE.md`의 `MODEL`과 `REASONING`에는 **그 단계를 실제로 수행하는 모델**을 기록한다. 서브에이전트에 위임하는 동안에는 서브에이전트의 모델이다. `gate`는 이 값을 `PHASE`의 권장 프로필과 비교한다.

- `gate`는 권장과 다른 모델을 경고만 하고 통과시킨다. 작업은 멈추지 않지만 경고는 사용량이 새고 있다는 신호다.
- `EXECUTE` 단계를 Opus로 직접 하는 것처럼 권장보다 두 계층 이상 높으면 경고가 나온다. Haiku에 위임하거나 `/model`을 바꾼다.
- Fable만 예외로, 크레딧 사용 승인과 `ESCALATION_COUNT` 기록이 없으면 `gate`가 멈춘다.
- 단계가 바뀔 때마다 `PHASE`, `MODEL`, `REASONING`을 함께 갱신한다.

## Escalation

- 구현이 반복 실패하면 먼저 context 문제(누락된 파일, 잘못된 전제)인지 확인한다.
- 그 다음에 Haiku → Sonnet → Opus 순서로 한 단계씩만 올리고 `ESCALATION_COUNT`를 갱신한다.
- 구현 중 설계 결함이 드러나면 억지로 진행하지 말고 `BLOCKED_BY_DESIGN`으로 기록해 `PLAN`으로 돌아간다.

## Usage economy

- 확인이 필요한 질문은 한 번에 묶어서 한다.
- 웹 검색, 리서치, 커넥터는 결론을 바꿀 정보가 필요할 때만 쓴다. 단, 검색이 대상을 찾지 못했을 때의 재시도 절차(`AGENTS.md` 기본 원칙)는 이 절약 규칙으로 줄이지 않는다. 틀린 "없다" 결론은 사용자 왕복을 늘려 더 비싸다.
- `.claude/hooks/web_search_guard.py` 훅이 웹 검색 결과에 "찾지 못함" 류 문구가 있을 때만 재시도를 지시한다. 검색이 성공하면 아무것도 출력하지 않으므로 추가 비용이 없다. 훅 지시를 받으면 그 절차를 따르고, extended 검색까지 실패했다고 나오면 더 검색하지 않고 보고한다.
- `.claude/hooks/skill_candidate_hint.py` 훅은 도구 실패 뒤 복구나 사용자 교정이 있었던 작업이 끝날 때만, 세션당 한 번 스킬 후보 확인을 안내한다. 안내를 받으면 `skill-curator` 스킬의 Learning Gate만 짧게 확인하고, 다시 쓸 만한 검증된 절차가 아니면 아무것도 하지 않고 끝낸다. 스킬 초안과 설치는 사용자가 요청하거나 승인할 때만 한다.
- `.claude/hooks/harness_autoupdate.py` 훅이 세션 시작 때 하네스를 갱신·동기화했다고 알리면, 이미 읽은 정책 대신 갱신된 파일을 기준으로 따른다. 동기화로 생긴 변경은 사용자가 요청할 때만 커밋한다.
- 이미 통과한 검증은 상태가 바뀌기 전까지 반복하지 않는다.
- 어려운 단계가 끝나면 더 저렴한 모델로 낮춘다.
- 대화가 길어지거나 컨텍스트가 무거워지면 `SESSION_STATE.md`를 갱신한 뒤 새 세션으로 handoff 한다. 시점은 에이전트가 판단한다.

## Git: 얕게 복제한 저장소

`git clone --depth 1`은 기본 브랜치만 가져온다. 이 저장소에서 작업 브랜치를 push해도 로컬에 `origin/<브랜치>` 추적 기록이 생기지 않고, 세션 종료 훅은 그 기록으로 push 여부를 판단한다. 그래서 push가 끝났는데도 "push 안 된 커밋이 있다"는 알림이 나온다.

새로 복제한 저장소에서 작업 브랜치를 처음 push한 직후 한 번 실행한다. push 결과는 바꾸지 않고 로컬 기록만 만든다.

```bash
git remote set-branches --add origin <브랜치>
git fetch --depth=1 origin <브랜치>
```

`git status -sb`에 `...origin/<브랜치>`가 보이면 된다. 그래도 알림이 나오면 `git ls-remote origin <브랜치>`의 SHA가 로컬 `HEAD`와 같은지 먼저 본다. 같으면 push는 끝난 것이다.
