from dolaai.core.models import AgentResult, Finding, Severity

class ReportAgent:
    def build(self, repository: str, pull_number: int,
              results: list[AgentResult]) -> dict:
        findings = [f for result in results for f in result.findings]
        errors = [e for result in results for e in result.errors]
        counts = {level.value: sum(f.severity == level for f in findings)
                  for level in Severity}
        return {
            "schema_version": "1.0.0", "repository": repository,
            "pull_number": pull_number, "status": "failed" if errors else "completed",
            "summary": {"agents": len(results), "findings": len(findings),
                        "errors": len(errors), "severity": counts},
            "findings": [f.model_dump(mode="json") for f in findings],
            "errors": errors
        }
