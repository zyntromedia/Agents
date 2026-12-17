from dolaai.agents.report_agent import ReportAgent
from dolaai.core.models import AgentResult, Finding, Severity

def test_report_counts_severity():
    result = AgentResult(agent="security", findings=[
        Finding(agent="security", rule_id="X", title="T", description="D",
                severity=Severity.HIGH)
    ])
    report = ReportAgent().build("org/repo", 7, [result])
    assert report["summary"]["findings"] == 1
    assert report["summary"]["severity"]["high"] == 1
