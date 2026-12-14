# MANAGED BY AI-HARNESS
"""Claude Code Stop hook that points out a possible skill candidate.

Checking every finished task for lessons would cost usage on every turn, so this hook
stays silent unless the turn shows one of the signals the learning-loop protocol
watches for: a procedure that recovered after repeated failures, or a user correcting
the previous approach. Even then it asks only once per session, and the agent decides
whether anything is worth recording. It never creates a skill.

Set HARNESS_SKILL_HINT=0 to turn it off.
"""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
from pathlib import Path

MIN_ERRORS = 3

CORRECTION_PATTERNS = [
    r"그게\s*아니",
    r"틀렸",
    r"잘못\s*(?:했|됐|된|알|이해)",
    r"^\s*아니(?:야|요)?[,.!\s]",
    r"\bthat'?s (?:wrong|not (?:right|what))",
    r"\bnot what i (?:asked|meant|wanted)",
    r"^\s*no[,.!]\s",
    r"\byou(?:'re| are| were) wrong\b",
    r"\bdon'?t do (?:that|it)\b",
]
CORRECTION = re.compile("|".join(CORRECTION_PATTERNS), re.IGNORECASE | re.MULTILINE)

MESSAGE = (
    "[ai-harness] 이번 작업에 스킬 후보 신호가 있었다: {signals}. "
    "skill-curator 스킬의 Learning Gate(1~2단계)만 짧게 확인한다. "
    "다시 쓸 만한 검증된 절차가 아니면 아무것도 기록하지 말고 그대로 끝낸다. "
    "후보라면 .ai/SKILL_CANDIDATES.md에 기록하고 사용자에게 한 줄로 알린다. "
    "스킬 초안 작성과 설치는 사용자가 요청하거나 승인하기 전에는 하지 않는다. 이 안내는 세션당 한 번만 나온다."
)


def blocks(message: dict) -> list:
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return content if isinstance(content, list) else []


def read_entries(path: str) -> list[dict]:
    entries = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if isinstance(entry, dict):
                entries.append(entry)
    return entries


def is_prompt(entry: dict) -> bool:
    """A message the user typed, as opposed to a tool result or injected context."""
    if entry.get("type") != "user" or entry.get("isMeta"):
        return False
    items = blocks(entry.get("message", {}))
    return bool(items) and all(isinstance(b, dict) and b.get("type") == "text" for b in items)


def signals(entries: list[dict]) -> list[str]:
    prompts = [i for i, e in enumerate(entries) if is_prompt(e)]
    if not prompts:
        return []
    turn = entries[prompts[-1] + 1:]
    results = [
        b for e in turn if e.get("type") == "user"
        for b in blocks(e.get("message", {})) if isinstance(b, dict) and b.get("type") == "tool_result"
    ]
    found = []
    errors = sum(1 for r in results if r.get("is_error"))
    if errors >= MIN_ERRORS and not results[-1].get("is_error"):
        found.append(f"도구 실패 {errors}회 뒤 복구")
    if len(prompts) >= 2 and results:
        text = " ".join(b.get("text", "") for b in blocks(entries[prompts[-1]].get("message", {})))
        if CORRECTION.search(text):
            found.append("사용자가 이전 접근을 교정")
    return found


def claim_session(session_id: str) -> bool:
    """Return True the first time a session asks, False afterwards."""
    safe = re.sub(r"[^A-Za-z0-9_-]", "_", session_id)[:128] or "unknown"
    marker = Path(tempfile.gettempdir()) / "ai-harness-skill-hint" / safe
    try:
        marker.parent.mkdir(parents=True, exist_ok=True)
        with open(marker, "x", encoding="utf-8"):
            pass
    except OSError:
        return False
    return True


def main() -> int:
    if os.environ.get("HARNESS_SKILL_HINT", "1") == "0":
        return 0
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    except (ValueError, OSError):
        return 0
    if not isinstance(data, dict) or data.get("stop_hook_active"):
        return 0
    path = data.get("transcript_path")
    if not isinstance(path, str) or not os.path.isfile(path):
        return 0

    found = signals(read_entries(path))
    if not found or not claim_session(str(data.get("session_id", ""))):
        return 0
    print(json.dumps({"decision": "block", "reason": MESSAGE.format(signals=", ".join(found))}))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        # A broken hook must never block the agent's work.
        sys.exit(0)
