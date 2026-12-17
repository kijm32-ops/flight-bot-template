# MANAGED BY AI-HARNESS
"""Claude Code PostToolUse hook for WebSearch.

A search that finds nothing is not proof that the thing does not exist. When the
search result says it found nothing, this hook tells the agent to retry with
spelling variants, the guessed official domain and extended mode before
concluding. Successful searches pass through with no output, so they cost nothing.
"""

from __future__ import annotations

import json
import re
import sys

NO_RESULT_PATTERNS = [
    r"찾지\s*못",
    r"찾을\s*수\s*없",
    r"검색\s*결과가\s*없",
    r"관련\s*결과가\s*없",
    r"(?:didn't|did not|couldn't|could not|was unable to|were unable to) (?:find|locate)",
    r"\bno (?:relevant |matching )?results\b",
    r"\bnone of the results\b",
    r"\bnothing (?:about|on|related to)\b",
]
NO_RESULT = re.compile("|".join(NO_RESULT_PATTERNS), re.IGNORECASE)

RETRY_MESSAGE = (
    "[ai-harness] 웹 검색이 대상을 찾지 못했다고 보고했다. 검색 도구가 못 찾은 것은 존재하지 않는다는 근거가 아니다. "
    "결론을 내기 전에 다음을 수행한다: "
    "1) 표기 변형(한글/영문/로마자 표기, 띄어쓰기, 약칭)으로 다시 검색한다. "
    "2) 공식 도메인을 추정할 수 있으면(예: 이름.com, 이름.co.kr) WebFetch로 직접 열어 본다. "
    '3) 그래도 없으면 mode "extended"로 다시 검색한다. '
    "모두 실패하면 '내 검색 도구로는 찾지 못했다'고 보고하고 사용자에게 링크나 정확한 이름을 요청한다. "
    "'존재하지 않는다'고 단정하지 않는다."
)

EXTENDED_MESSAGE = (
    "[ai-harness] extended 검색도 대상을 찾지 못했다. 표기 변형 재검색과 추정 도메인 WebFetch를 아직 하지 않았다면 그것만 수행한다. "
    "이미 했다면 추가 검색을 하지 말고 '내 검색 도구로는 찾지 못했다'고 보고하며 사용자에게 링크나 정확한 이름을 요청한다. "
    "'존재하지 않는다'고 단정하지 않는다."
)


def main() -> int:
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    except (ValueError, OSError):
        return 0
    if not isinstance(data, dict) or data.get("tool_name") != "WebSearch":
        return 0

    response = json.dumps(data.get("tool_response"), ensure_ascii=False)
    if not NO_RESULT.search(response):
        return 0

    tool_input = data.get("tool_input") if isinstance(data.get("tool_input"), dict) else {}
    message = EXTENDED_MESSAGE if tool_input.get("mode") == "extended" else RETRY_MESSAGE
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": message}}))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        # A broken hook must never block the agent's work.
        sys.exit(0)
