import json
import os
import re
import sys
from pathlib import Path

import httpx

REVIEW_JSON_SCHEMA: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": ["summary", "score", "findings"],
    "properties": {
        "summary": {"type": "string"},
        "score": {"type": "integer"},
        "findings": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["path", "line", "severity", "category", "title", "suggestion"],
                "properties": {
                    "path": {"type": "string"},
                    "line": {"type": ["integer", "null"]},
                    "severity": {
                        "type": "string",
                        "enum": ["info", "low", "medium", "high", "critical"],
                    },
                    "category": {"type": "string"},
                    "title": {"type": "string"},
                    "suggestion": {"type": "string"},
                },
            },
        },
    },
}

IGNORED_PATH_PATTERNS = (
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "poetry.lock",
    "Cargo.lock",
    "dist/",
    "build/",
)


def filter_and_truncate_diff(diff_text: str, max_chars: int = 36_000) -> str:
    """ตัด file diff ที่ไม่จำเป็นและจำกัดความยาวรวมก่อนส่งให้ LLM."""
    chunks = re.split(r"(?=^diff --git )", diff_text, flags=re.MULTILINE)
    kept: list[str] = []
    total_len = 0

    for chunk in chunks:
        if not chunk.strip():
            continue
        first_line = chunk.splitlines()[0]
        if any(pat in first_line for pat in IGNORED_PATH_PATTERNS):
            continue
        if total_len + len(chunk) > max_chars:
            remaining = max(0, max_chars - total_len)
            if remaining > 200:
                kept.append(chunk[:remaining] + "\n... [DIFF TRUNCATED]")
            break
        kept.append(chunk)
        total_len += len(chunk)

    return "\n".join(kept)


def load_team_rules(rules_dir: str = ".dola", max_chars: int = 8_000) -> str:
    base = Path(rules_dir)
    if not base.exists() or not base.is_dir():
        return ""
    parts: list[str] = []
    used = 0
    for path in sorted(base.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".md", ".txt", ".json", ".yaml", ".yml"}:
            continue
        content = path.read_text(encoding="utf-8", errors="ignore").strip()
        if not content:
            continue
        block = f"### Rule File: {path.as_posix()}\n{content}\n"
        if used + len(block) > max_chars:
            break
        parts.append(block)
        used += len(block)
    return "\n".join(parts)


def call_llm_for_review(
    diff_text: str,
    team_rules: str,
    api_key: str,
    base_url: str,
    model: str,
) -> str:
    system_prompt = (
        "You are Dola AI, a strict senior software engineer and security-minded PR reviewer. "
        "Review ONLY the provided git diff. Identify concrete bugs, security vulnerabilities, "
        "edge cases, and violations of team rules. Avoid nitpicking formatting already handled by linters. "
        "Set `line` to the exact added line number in the new file when known, or null if not certain. "
        "Respond strictly in JSON matching the required schema."
    )

    user_content_parts = []
    if team_rules:
        user_content_parts.append(f"## Team Context & Rules\n{team_rules}")
    user_content_parts.append(f"## Pull Request Diff\n```diff\n{diff_text}\n```")

    endpoint = f"{base_url.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "temperature": 0.1,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": "\n\n".join(user_content_parts)},
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "pr_review_result",
                "strict": True,
                "schema": REVIEW_JSON_SCHEMA,
            },
        },
    }

    with httpx.Client(timeout=90.0) as client:
        resp = client.post(endpoint, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()

    return data["choices"][0]["message"]["content"]


def main() -> int:
    diff_path = os.environ.get("PR_DIFF_FILE", "/tmp/pr.diff")
    diff_text = Path(diff_path).read_text(encoding="utf-8", errors="ignore")
    if not diff_text.strip():
        print(json.dumps({"summary": "ไม่มีการเปลี่ยนแปลงโค้ดใน diff", "score": 100, "findings": []}))
        return 0

    filtered_diff = filter_and_truncate_diff(diff_text)
    team_rules = load_team_rules(os.environ.get("DOLA_RULES_DIR", ".dola"))

    raw_json = call_llm_for_review(
        diff_text=filtered_diff,
        team_rules=team_rules,
        api_key=os.environ["LLM_API_KEY"],
        base_url=os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1"),
        model=os.environ.get("LLM_MODEL", "gpt-4.1-mini"),
    )
    print(raw_json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
