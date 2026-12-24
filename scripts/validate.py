#!/usr/bin/env python3
"""Deterministic validation gate for ai-config-reference.

Checks:
1. Instruction files under instructions/*.md are non-empty and <= 8000 characters.
2. Instruction files do not contain retired anti-patterns:
   - numeric message-count reset cutoffs (e.g., 200+ messages)
   - polling schedules to wait on child threads
   - per-turn interactive HTML status dashboards
3. JSON templates under settings/*.json parse cleanly.
4. Every non-.git text file in the repository passes the case-insensitive privacy gate
   (built-in encoded blocklist + optional local .privacy-blocklist + real Amp thread IDs).
"""

from __future__ import annotations

import base64
import json
import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MAX_INSTRUCTION_CHARS = 8000

REQUIRED_INSTRUCTIONS = [
    "instructions/puck.en.md",
    "instructions/puck.zh-CN.md",
    "instructions/global-agents.en.md",
    "instructions/global-agents.zh-CN.md",
]

# Built-in privacy blocklist stored as base64 so no restricted term appears
# in plaintext anywhere in the repository or git history.
BUILTIN_BLOCKLIST_B64 = [
    "dmVyaXRhcw==",      # rule-01
    "dmVyaXRhc3dpa2k=",  # rule-02
    "dG9wb3M=",          # rule-03
    "bWFncGll",          # rule-04
    "YWd5LXR1aQ==",      # rule-05
    "YWd5LWNsaQ==",      # rule-06
    "bm93bGVkZ2U=",      # rule-07
    "bm9ybWE=",          # rule-08
    "Y2Fub24=",          # rule-09
    "Y2xhdmlz",          # rule-10
    "bGVjdGlv",          # rule-11
    "Y2FyZG8=",          # rule-12
    "YW5pbXVz",          # rule-13
    "c3ltYmlvdGU=",      # rule-14
    "eXVyaS1tbzMz",      # rule-15
    "b3BzLWNvbnNvbGU=",  # rule-16
    "dC0wMWEyYQ==",      # rule-17
]

NEGATION_RE = re.compile(
    r"(?i)(?:\b(?:do not|don't|never|avoid|forbid|prohibit|no)\b|不为|不要|不得|禁止|严禁|不建|禁用|不维护|不生成)"
)

MESSAGE_THRESHOLD_RE = re.compile(
    r"(?i)(?:\b\d{2,4}\+?\s*(?:messages?|turns?)\b"
    r"|(?:超过|达到|满|>=|>)\s*\d{2,4}\s*(?:条消息|条对话|条|轮对话|轮)"
    r"|\d{2,4}\+?\s*(?:条消息|条对话|轮对话))"
)

POLLING_SCHEDULE_RE = re.compile(
    r"(?i)(?:(?:set_schedule|schedule|cron|定时|日程).{0,40}"
    r"(?:poll|wait(?:ing)?\s+on\s+(?:other\s+|child\s+|sub-?)?threads?|轮询|巡检.{0,12}线程|等(?:待)?.{0,12}线程)"
    r"|(?:poll|轮询).{0,40}(?:set_schedule|schedule|cron|定时|日程))"
)

HTML_DASHBOARD_RE = re.compile(
    r"(?i)(?:interactive\s+HTML\s+(?:status\s+)?(?:dashboard|board)"
    r"|HTML\s*(?:状态)?看板"
    r"|每轮.{0,16}HTML"
    r"|HTML.{0,16}每轮"
    r"|every\s+turn.{0,24}HTML)"
)

REAL_THREAD_ID_RE = re.compile(
    r"\bT-[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
)
PLACEHOLDER_THREAD_ID = "t-00000000-0000-0000-0000-000000000000"

SKIP_DIRS = {".git", "__pycache__"}


def iter_repo_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            files.append(Path(dirpath) / name)
    return files


def read_text_file(path: Path) -> str | None:
    raw = path.read_bytes()
    if b"\x00" in raw:
        return None
    return raw.decode("utf-8")


def load_privacy_rules(root: Path) -> list[tuple[str, str]]:
    rules: list[tuple[str, str]] = []
    for idx, encoded in enumerate(BUILTIN_BLOCKLIST_B64, start=1):
        term = base64.b64decode(encoded).decode("utf-8").strip().lower()
        if term:
            rules.append((f"builtin-{idx:02d}", term))

    extra_paths: list[Path] = [root / ".privacy-blocklist"]
    env_path = os.environ.get("PRIVACY_BLOCKLIST_FILE", "").strip()
    if env_path:
        extra_paths.append(Path(env_path))

    for extra in extra_paths:
        if extra.is_file():
            for line_no, raw_line in enumerate(extra.read_text(encoding="utf-8").splitlines(), start=1):
                entry = raw_line.strip().lower()
                if entry and not entry.startswith("#"):
                    rules.append((f"{extra.name}:{line_no}", entry))
    return rules


def check_instructions(root: Path, errors: list[str]) -> list[str]:
    summary: list[str] = []
    for rel in REQUIRED_INSTRUCTIONS:
        if not (root / rel).is_file():
            errors.append(f"[instructions] missing required file: {rel}")

    inst_dir = root / "instructions"
    if not inst_dir.is_dir():
        errors.append("[instructions] missing instructions/ directory")
        return summary

    for path in sorted(inst_dir.glob("*.md")):
        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"[instructions] {rel}: invalid UTF-8 ({exc})")
            continue

        char_count = len(text)
        summary.append(f"  - {rel}: {char_count}/{MAX_INSTRUCTION_CHARS} chars")

        if not text.strip():
            errors.append(f"[instructions] {rel}: file is empty")
        if char_count > MAX_INSTRUCTION_CHARS:
            errors.append(
                f"[instructions] {rel}: {char_count} chars exceeds limit of {MAX_INSTRUCTION_CHARS}"
            )

        for line_no, line in enumerate(text.splitlines(), start=1):
            if MESSAGE_THRESHOLD_RE.search(line):
                errors.append(
                    f"[anti-pattern:message-threshold] {rel}:{line_no}: numeric message/turn threshold detected"
                )
            if POLLING_SCHEDULE_RE.search(line) and not NEGATION_RE.search(line):
                errors.append(
                    f"[anti-pattern:polling-schedule] {rel}:{line_no}: polling schedule for threads detected"
                )
            if HTML_DASHBOARD_RE.search(line) and not NEGATION_RE.search(line):
                errors.append(
                    f"[anti-pattern:html-dashboard] {rel}:{line_no}: per-turn HTML dashboard rule detected"
                )
    return summary


def check_settings_json(root: Path, errors: list[str]) -> int:
    settings_dir = root / "settings"
    if not settings_dir.is_dir():
        return 0
    count = 0
    for path in sorted(settings_dir.glob("*.json")):
        rel = path.relative_to(root).as_posix()
        count += 1
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            errors.append(f"[json] {rel}: invalid JSON ({exc})")
    return count


def check_privacy(root: Path, errors: list[str]) -> tuple[int, int]:
    rules = load_privacy_rules(root)
    scanned = 0
    for path in iter_repo_files(root):
        if path.name == ".privacy-blocklist":
            continue
        rel = path.relative_to(root).as_posix()
        try:
            text = read_text_file(path)
        except UnicodeDecodeError as exc:
            errors.append(f"[encoding] {rel}: unreadable UTF-8 text ({exc})")
            continue
        if text is None:
            continue

        scanned += 1
        for line_no, line in enumerate(text.splitlines(), start=1):
            lowered = line.lower()
            for rule_id, term in rules:
                if term in lowered:
                    errors.append(
                        f"[privacy:{rule_id}] {rel}:{line_no}: restricted identifier matched"
                    )
            for match in REAL_THREAD_ID_RE.finditer(line):
                if match.group(0).lower() != PLACEHOLDER_THREAD_ID:
                    errors.append(
                        f"[privacy:thread-id] {rel}:{line_no}: non-placeholder Amp thread ID detected"
                    )
    return scanned, len(rules)


def main() -> int:
    errors: list[str] = []

    inst_summary = check_instructions(REPO_ROOT, errors)
    json_count = check_settings_json(REPO_ROOT, errors)
    scanned_files, rule_count = check_privacy(REPO_ROOT, errors)

    print("Validation summary:")
    print("Instructions checked:")
    for item in inst_summary:
        print(item)
    print(f"JSON settings validated: {json_count}")
    print(f"Privacy gate scanned: {scanned_files} files against {rule_count} rules (+ thread-ID check)")

    if errors:
        print(f"\nFAILED with {len(errors)} error(s):", file=sys.stderr)
        for err in errors:
            print(f"  * {err}", file=sys.stderr)
        return 1

    print("\nOK: all validation gates passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
