---
# MANAGED BY AI-HARNESS
name: skill-curator
description: 작업에서 얻은 교훈을 스킬로 만들지 심사하고, 초안을 만들어 사용자에게 제안한다. "스킬로 만들어", "이거 스킬 후보야?", "필요한 스킬 제안해줘", "스킬 심사" 같은 요청이나 skill_candidate_hint 훅의 안내를 받았을 때 사용한다.
---
# Skill Curator

교훈을 바로 스킬로 만들지 않는다. 기록 → 심사 → 초안 → 사용자 승인 → 설치 순서를 지킨다. 승인 없이 `.claude/skills/`에 쓰지 않는다.

## Inputs

- 이번 작업에서 실제로 검증된 해결 절차, 또는 사용자가 지목한 반복 작업
- 프로젝트의 `.ai/SKILL_CANDIDATES.md` (없으면 `./ai upgrade`로 만든다)

## Procedure

1. **Learning Gate.** 다음을 순서대로 판단하고, 하나라도 아니면 기록하지 않고 끝낸다.
   - 이후에도 가치가 있는 새 교훈이 실제로 생겼는가. 추측, 일회성 상태, 다시 확인하기 쉬운 값은 해당하지 않는다.
   - `.ai/PROJECT.md`, `.ai/DECISIONS.md`, `.claude/skills/`, `AGENTS.md`에 같은 내용이 이미 있는가. 있으면 그것을 고친다.
2. **분류.** 사실·결정이면 `PROJECT_FACT`, 다른 작업에도 통할 것 같지만 아직 검증이 부족한 관찰이면 `CALIBRATION`, 재현 가능한 절차면 `SKILL_CANDIDATE`다. `PROJECT_FACT`는 `.ai/PROJECT.md`나 `.ai/DECISIONS.md`에 바로 반영하고 후보 파일에는 쓰지 않는다.
3. **기록.** `.ai/SKILL_CANDIDATES.md`에 형식대로 새 `SC-NNN` 항목을 추가한다. 같은 절차의 후보가 이미 있으면 새로 만들지 말고 그 항목의 `Occurrences`와 `Evidence`를 갱신한다.
4. **심사.** `./ai skill-review` (Windows: `.\ai.ps1 skill-review`)를 실행한다. 스크립트는 필수 필드, slug 형식, 기존 스킬과의 중복, 민감 정보만 기계적으로 본다. 다음은 직접 판단한다.
   - `Evidence`에 차이가 보이는가. 절차 없이 실패하거나 재탐색한 사례와 절차대로 해서 통과한 결과가 함께 있어야 한다. 통과 결과만 있으면 효과가 확인되지 않은 것이므로 `CALIBRATION`으로 남긴다.
   - 공통 문제(계획, 도구 사용, 검증 순서)에 대한 교훈인가, 특정 분야의 지식·절차인가. 공통 문제면 프로젝트 스킬보다 ai-harness `core/` 변경 제안이 맞다(Exclusions 참고).
   - 특정 프로젝트의 우연한 구조에 과하게 의존하지 않는가.
   - 잘못 재사용되면 무엇이 깨지고, 그것을 알아챌 검증 지점이 `Validation`에 있는가.
   - 스킬을 읽는 비용보다 재탐색을 막는 효과가 큰가.
5. **초안.** `READY`이고 위 판단을 통과한 후보만 `./ai skill-draft SC-NNN`으로 `.ai/skill-drafts/<slug>/SKILL.md`를 만든다. 초안 문장을 다듬는다. `description`은 언제 쓰는지가 드러나게 쓰고, 프로젝트 비공개 값을 빼고, frontmatter의 `name`은 바꾸지 않는다.
6. **제안.** 사용자에게 초안 경로, 왜 스킬로 만들 가치가 있는지 한두 줄, `skill-review`의 WARN을 함께 보여주고 설치 여부를 묻는다. 여러 후보가 있으면 한 번에 묻는다.
7. **설치.** 사용자가 승인한 slug만 `./ai skill-approve <slug>`로 `.claude/skills/<slug>/SKILL.md`에 설치한다. 거절하면 후보의 `Status`를 `REJECTED`로 바꾸고 초안 폴더를 지운다.

## Validation

- `./ai skill-review` 결과에 설치한 후보가 `APPROVED`로 나온다.
- `.claude/skills/<slug>/SKILL.md`가 `---`로 시작하고 `name`과 `description`이 있다.

## Failure handling

- `INCOMPLETE`: 빠진 필드를 실제 근거로 채울 수 없으면 채우지 말고 후보로 남겨 둔다. 지어내지 않는다.
- `DUPLICATE`나 높은 overlap WARN: 새 스킬 대신 기존 스킬 수정을 제안한다. 하네스가 배포한 스킬(`MANAGED BY AI-HARNESS`)은 프로젝트에서 고치지 않고 ai-harness 저장소 변경으로 제안한다.
- 민감 정보 경고: 해당 값을 지우거나 일반화한 뒤 다시 심사한다.

## Stop condition

- 기록할 교훈이 없다고 판단했거나, 후보가 기록되고 심사 결과를 사용자에게 보고했거나, 승인된 스킬이 설치됐다.

## Exclusions

- 작업이 끝날 때마다 이 절차를 돌리지 않는다. 사용자가 요청했거나 `skill_candidate_hint` 훅이 안내했을 때만 쓴다.
- 여러 프로젝트에 공통으로 배포할 스킬은 프로젝트에 설치하는 것으로 끝나지 않는다. 사용자가 원하면 ai-harness 저장소의 `skills/<slug>/SKILL.md`로 옮기고 frontmatter에 `# MANAGED BY AI-HARNESS`를 넣는 변경을 제안한다. push는 사용자 승인 후에만 한다.
