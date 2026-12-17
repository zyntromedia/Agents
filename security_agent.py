from dolaai.core.agent_runtime import BaseAgent
from dolaai.core.models import ReviewContext, AgentResult
from dolaai.security.secret_scanner import SecretScanner

class SecurityAgent(BaseAgent):
    name = "security"

    def __init__(self):
        self.scanner = SecretScanner()

    async def run(self, context: ReviewContext) -> AgentResult:
        findings = []
        for item in context.changed_files:
            patch = item.get("patch") or ""
            findings.extend(self.scanner.scan_text(
                patch, path=item.get("filename", "unknown")
            ))
        return AgentResult(agent=self.name, findings=findings)
