from enum import StrEnum
from pydantic import BaseModel, Field
from typing import Any

class Severity(StrEnum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class Finding(BaseModel):
    agent: str
    rule_id: str
    title: str
    description: str
    severity: Severity = Severity.INFO
    path: str | None = None
    line: int | None = None
    recommendation: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

class ReviewContext(BaseModel):
    repository: str
    pull_number: int
    title: str = ""
    body: str = ""
    base_sha: str = ""
    head_sha: str = ""
    changed_files: list[dict[str, Any]] = Field(default_factory=list)
    patch_text: str = ""

class AgentResult(BaseModel):
    agent: str
    status: str = "completed"
    findings: list[Finding] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
