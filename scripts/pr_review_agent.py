import json
import os
import re
import sys
from typing import Literal

import httpx
from pydantic import BaseModel, Field, ValidationError

Severity = Literal["info", "low", "medium", "high", "critical"]


class Finding(BaseModel):
    path: str = Field(..., min_length=1)
    line: int | None = Field(default=None, ge=1)
    severity: Severity = "medium"
    category: str = "general"
    title: str = Field(..., min_length=1)
    suggestion: str = Field(..., min_length=1)


class ReviewPayload(BaseModel):
    summary: str = Field(..., min_length=1)
    score: int = Field(default=80, ge=0, le=100)
    findings: list[Finding] = Field(default_factory=list)


def _github_headers(token: str, accept: str = "application/vnd.github+json") -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": accept,
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "dola-ai-pr-reviewer/1.0",
    }


def fetch_pr_info_and_diff(
    client: httpx.Client,
    owner: str,
    repo: str,
    pr_number: int,
    token: str,
) -> tuple[str, str]:
    base_url = f"[https://api.github.com/repos/](https://api.github.com/repos/){owner}/{repo}/pulls/{pr_number}"

    pr_resp = client.get(base_url, headers=_github_headers(token))
    pr_resp.raise_for_status()
    head_sha: str = pr_resp.json()["head"]["sha"]

    diff_resp = client.get(
        base_url,
        headers=_github_headers(token, accept="application/vnd.github.diff"),
    )
    diff_resp.raise_for_status()
    return head_sha, diff_resp.text


def extract_added_lines_by_file(diff_text: str) -> dict[str, set[int]]:
    """เก็บเลขบรรทัดฝั่งไฟล์ใหม่ (+) ในแต่ละ hunk เพื่อตรวจความถูกต้องของ line comment."""
    valid_lines: dict[str, set[int]] = {}
    current_file: str | None = None
    new_line_cursor: int = 0

    file_header_re = re.compile(r"^\+\+\+ b/(.+)$")
    hunk_header_re = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")

    for raw_line in diff_text.splitlines():
        file_match = file_header_re.match(raw_line)
        if file_match:
            current_file = file_match.group(1).strip()
            valid_lines.setdefault(current_file, set())
            continue

        hunk_match = hunk_header_re.match(raw_line)
        if hunk_match and current_file is not None:
            new_line_cursor = int(hunk_match.group(1))
            continue

        if current_file is None or new_line_cursor == 0:
            continue

        if raw_line.startswith("+") and not raw_line.startswith("+++"):
            valid_lines[current_file].add(new_line_cursor)
            new_line_cursor += 1
        elif raw_line.startswith("-") and not raw_line.startswith("---"):
            # บรรทัดที่ถูกลบไม่ได้เพิ่มเลขบรรทัดฝั่งไฟล์ใหม่
            pass
        else:
            # context line
            new_line_cursor += 1

    return valid_lines


def _strip_code_fences(raw_text: str) -> str:
    cleaned = raw_text.strip()
    fenced = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", cleaned, re.IGNORECASE)
    if fenced:
        return fenced.group(1).strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        return cleaned[start : end + 1]
    return cleaned


def parse_ai_review_json(raw_ai_output: str) -> ReviewPayload:
    """แปลงและตรวจสอบ JSON output จาก AI ให้เป็น ReviewPayload ที่ปลอดภัย."""
    candidate = _strip_code_fences
