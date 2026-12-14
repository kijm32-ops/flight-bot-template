# Skill Candidates

작업에서 얻은 교훈 중 재사용 가치가 있어 보이는 것만 기록한다. 기록 기준과 심사 절차는 `skill-curator` 스킬(`.claude/skills/skill-curator/SKILL.md`)을 따른다.

- 기록만으로 스킬이 생기지 않는다. `skill-review` → `skill-draft` → 사용자 승인 → `skill-approve` 순서로만 `.claude/skills/`에 설치된다.
- 실제 작업에서 일어난 사례만 쓴다. 자격정보, 개인 데이터, 비공개 URL·IP는 쓰지 않는다.
- `Classification`이 `SKILL_CANDIDATE`가 아니면 `Slug`부터 아래 필드는 비워도 된다.
- 여러 줄 값은 다음 줄을 두 칸 들여 쓴다.

형식(코드 블록 안의 예시는 심사 대상이 아니다):

```text
## SC-001 짧은 제목

- Status: CANDIDATE
- Date: YYYY-MM-DD
- Classification: DISCARD | PROJECT_FACT | CALIBRATION | SKILL_CANDIDATE
- Occurrences: 1
- Slug: kebab-case-name
- Trigger: 언제 이 절차를 쓰는가. 스킬 description이 되므로 사용자가 쓸 법한 표현으로 쓴다.
- Inputs: 필요한 입력과 선행조건
- Procedure: 1) ...
  2) ...
- Validation: 성공을 확인하는 방법
- Failure handling: 실패 시 중단 또는 fallback 조건
- Stop condition: 끝났다고 판단하는 조건
- Exclusions: 이 절차를 쓰면 안 되는 경우
- Evidence: 실제로 검증된 근거(커밋, 테스트, 명령 결과). 절차 없이 실패·재탐색한 사례와 절차대로 통과한 결과를 함께 쓴다.
- Existing checked: 확인한 기존 정본(PROJECT, DECISIONS, calibration, skills, core)과 부족했던 점
```

<!-- 아래에 후보를 추가한다. -->
