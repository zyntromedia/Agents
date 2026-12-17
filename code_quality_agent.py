from dolaai.core.agent_runtime import BaseAgent
from dolaai.core.models import ReviewContext, AgentResult, Finding, Severity

class CodeQualityAgent(BaseAgent):
    name = "code_quality"

    async def run(self, context: ReviewContext) -> AgentResult:
        findings = []
        for item in context.changed_files:
            patch = item.get("patch") or ""
            if "TODO" in patch or "FIXME" in patch:
                findings.append(Finding(
                    agent=self.name, rule_id="QUALITY-TODO",
                    title="Unresolved TODO/FIXME in changed lines",
                    description="Confirm that the marker is intentional and tracked.",
                    severity=Severity.LOW, path=item.get("filename")
                ))
            if "print(" in patch and item.get("filename", "").endswith(".py"):
                findings.append(Finding(
                    agent=self.name, rule_id="QUALITY-PRINT",
                    title="Debug print detected",
                    description="Consider structured logging instead of print().",
                    severity=Severity.LOW, path=item.get("filename")
                ))
        return AgentResult(agent=self.name, findings=findings)
