from dataclasses import dataclass

@dataclass(frozen=True)
class PermissionPolicy:
    allowed_scopes: frozenset[str] = frozenset({"contents:read", "pull_requests:read"})
    allow_write_review: bool = False

class PermissionManager:
    def __init__(self, policy: PermissionPolicy | None = None):
        self.policy = policy or PermissionPolicy()

    def require(self, scope: str) -> None:
        if scope not in self.policy.allowed_scopes:
            raise PermissionError(f"GitHub scope not allowed: {scope}")

    def can_post_review(self) -> bool:
        return self.policy.allow_write_review
