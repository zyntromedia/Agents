from dolaai.security.secret_scanner import SecretScanner

def test_detects_github_token_without_echoing_secret():
    secret = "ghp_" + "A" *  30
    findings = SecretScanner().scan_text(f"+TOKEN={secret}", "x.py")
    assert len(findings) == 1
    assert findings[0].severity == "critical"
    assert secret not in findings[0].description
