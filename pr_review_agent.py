from dolaai.core.agent_runtime import BaseAgent
from dolaai.core.models import ReviewContext, AgentResult, Finding, Severity

class PRReviewAgent(BaseAgent):
    name = "pr_review"

    async def run(self, context: ReviewContext) -> AgentResult:
        findings = []
        if not context.changed_files:
            findings.append(Finding(
                agent=self.name, rule_id="PR-EMPTY-DIFF", title="No changed files found",
                description="The PR metadata contains no changed files.", severity=Severity.INFO
            ))
        for item in context.changed_files:
            patch = item.get("patch") or ""
            if len(patch) > 50_000:
                findings.append(Finding(
                    agent=self.name, rule_id="PR-LARGE-PATCH",
                    title="Large patch requires careful review",
                    description="A changed file has a patch larger than 50 KB.",
                    severity=Severity.MEDIUM, path=item.get("filename")
                ))
        return AgentResult(agent=self.name, findings=findings)
