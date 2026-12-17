from dolaai.security.policy_validator import PolicyValidator

def test_blocks_protected_paths():
    blocked = PolicyValidator().validate_changed_paths(
        ["billing/invoice.py", "src/app.py", "config/.env.production"]
    )
    assert blocked == ["billing/invoice.py", "config/.env.production"]

def test_blocks_path_traversal():
    assert PolicyValidator().validate_changed_paths(["../secrets.txt"])
