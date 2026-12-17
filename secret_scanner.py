import re
from dolaai.core.models import Finding, Severity

PATTERNS = {
    "GENERIC_PRIVATE_KEY": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "GITHUB_TOKEN": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    "AWS_ACCESS_KEY": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "GENERIC_API_KEY": re.compile(
        r"""(?i)\b(api[_-]?key|secret|token)\s*[:=]\s*['"][A-Za-z0-9_./+=-]{16,}['"]"""
    ),
}

class SecretScanner:
    def scan_text(self, text: str, path: str = "unknown") -> list[Finding]:
        findings = []
        for line_no, line in enumerate(text.splitlines(), start=1):
            for rule, pattern in PATTERNS.items():
                if pattern.search(line):
                    findings.append(Finding(
                        agent="security", rule_id=rule, title="Potential secret detected",
                        description="A credential-like value was detected and redacted.",
                        severity=Severity.CRITICAL, path=path, line=line_no,
                        recommendation="Revoke/rotate the credential if real; remove it from source."
                    ))
                    break
        return findings
