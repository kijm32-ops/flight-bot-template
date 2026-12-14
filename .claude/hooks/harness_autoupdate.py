# MANAGED BY AI-HARNESS
"""Claude Code SessionStart hook that keeps the project on the latest harness.

At the start of a session it fast-forwards the local harness clone (~/ai-harness) and,
when the clone is at a commit this project has not been synced to yet, runs
`harness sync` on the project. Without this, policy changes reach a project only when
someone runs `ai update` and `ai setup` by hand.

It never blocks the session: a missing network, a failed pull or a failed sync is
reported on stderr and the session goes on with the files it already has. It prints
to stdout (which becomes session context) only when it actually synced new files.

Set HARNESS_AUTOUPDATE=0 to turn it off. HARNESS_HOME overrides the clone location.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_URL = "https://github.com/kijm32-ops/ai-harness.git"
CLONE_TIMEOUT = 120
PULL_TIMEOUT = 30
SYNC_TIMEOUT = 120

MESSAGE = (
    "[ai-harness] 하네스를 {old}에서 {new}로 갱신하고 이 프로젝트의 하네스 관리 파일을 동기화했다. "
    "이미 읽은 AGENTS.md·AI_HARNESS.md·.ai/ 정책과 내용이 다를 수 있으니, 규칙을 적용할 때는 갱신된 파일을 기준으로 한다. "
    "동기화로 바뀐 파일은 git status에 변경으로 나타나며, 커밋은 사용자가 요청할 때만 한다."
)


def warn(text: str) -> None:
    print(f"[ai-harness] autoupdate: {text}", file=sys.stderr)


def git(args: list[str], cwd: Path | None, timeout: int) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=timeout,
    )


def head(home: Path) -> str | None:
    out = git(["rev-parse", "HEAD"], home, PULL_TIMEOUT)
    return out.stdout.strip() if out.returncode == 0 else None


def project_dir() -> Path | None:
    raw = os.environ.get("CLAUDE_PROJECT_DIR")
    if not raw:
        try:
            raw = json.load(sys.stdin).get("cwd")
        except (ValueError, AttributeError):
            raw = None
    return Path(raw).resolve() if raw else None


def stamp_path(project: Path) -> Path:
    # Kept outside the project so the hook leaves nothing extra in its working tree.
    base = Path(os.environ.get("HARNESS_STATE_DIR") or Path.home() / ".cache" / "ai-harness")
    key = hashlib.sha256(str(project).encode("utf-8")).hexdigest()[:16]
    return base / "synced" / key


def sync_command(home: Path, project: Path) -> list[str] | None:
    if os.name == "nt":
        shell = shutil.which("pwsh") or shutil.which("powershell")
        if shell:
            return [shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    str(home / "scripts" / "harness.ps1"), "sync", str(project)]
    bash = shutil.which("bash")
    return [bash, str(home / "scripts" / "harness"), "sync", str(project)] if bash else None


def update_clone(home: Path) -> bool:
    if not home.exists():
        out = git(["clone", REPO_URL, str(home)], None, CLONE_TIMEOUT)
        if out.returncode != 0:
            warn(f"clone failed: {out.stderr.strip()[-300:]}")
            return False
        return True
    if not (home / ".git").exists():
        warn(f"{home} is not a git clone; skipped")
        return False
    out = git(["pull", "--ff-only", "--quiet"], home, PULL_TIMEOUT)
    if out.returncode != 0:
        # Keep going: the clone may still be ahead of what this project was synced to.
        warn(f"pull failed, using the local clone as it is: {out.stderr.strip()[-300:]}")
    return True


def main() -> int:
    if os.environ.get("HARNESS_AUTOUPDATE", "1") == "0" or shutil.which("git") is None:
        return 0
    project = project_dir()
    home = Path(os.environ.get("HARNESS_HOME") or Path.home() / "ai-harness").resolve()
    if project is None or project == home:
        return 0

    try:
        if not update_clone(home):
            return 0
        new = head(home)
        if new is None:
            warn("cannot read the harness commit; skipped")
            return 0
        stamp = stamp_path(project)
        old = stamp.read_text(encoding="utf-8").strip() if stamp.exists() else ""
        if old == new:
            return 0

        cmd = sync_command(home, project)
        if cmd is None:
            warn("neither bash nor PowerShell found; sync skipped")
            return 0
        out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                             errors="replace", timeout=SYNC_TIMEOUT)
        if out.returncode != 0:
            warn(f"sync failed (exit {out.returncode}): {(out.stderr or out.stdout).strip()[-500:]}")
            return 0
    except (OSError, subprocess.TimeoutExpired) as exc:
        warn(f"skipped: {exc}")
        return 0

    stamp.parent.mkdir(parents=True, exist_ok=True)
    stamp.write_text(new + "\n", encoding="utf-8")
    print(MESSAGE.format(old=old[:7] or "미동기화 상태", new=new[:7]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
