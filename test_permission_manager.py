import pytest
from dolaai.security.permission_manager import PermissionManager

def test_write_scope_denied_by_default():
    manager = PermissionManager()
    with pytest.raises(PermissionError):
        manager.require("pull_requests:write")
    assert manager.can_post_review() is False
