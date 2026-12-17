import json
from pathlib import PurePosixPath
from dolaai.core.agent_runtime import BaseAgent
from dolaai.core.models import ReviewContext, AgentResult, Finding, Severity

DEPENDENCY_FILES = {"requirements.txt", "pyproject.toml", "package.json",
                    "package-lock.json", "poetry.lock", "Pipfile.lock"}

class DependencyAgent(BaseAgent):
    name = "dependency"

    async def run(self, context: ReviewContext) -> AgentResult:
        findings = []
        for item in context.changed_files:
            name = PurePosixPath(item.get("filename", "")).name
            if name not in DEPENDENCY_FILES:
                continue
            if name == "package.json":
                try:
                    parsed = json.loads(item.get("content", "{}"))
                    if parsed.get("scripts", {}).get("postinstall"):
                        findings.append(Finding(
                            agent=self.name, rule_id="DEP-POSTINSTALL",
                            title="Dependency lifecycle script changed",
                            description="Review postinstall scripts for unexpected execution.",
                            severity=Severity.MEDIUM, path=item.get("filename")
                        ))
                except (ValueError, TypeError):
                    findings.append(Finding(
                        agent=self.name, rule_id="DEP-INVALID-JSON",
                        title="Invalid package manifest",
                        description="package.json could not be parsed.",
                        severity=Severity.HIGH, path=item.get("filename")
                    ))
        return AgentResult(agent=self.name, findings=findings)
