from dolaai.github.client import GitHubClient
from dolaai.security.permission_manager import PermissionManager

class ReviewService:
    def __init__(self, client: GitHubClient, permissions: PermissionManager):
        self.client, self.permissions = client, permissions

    async def create_review(self, repository: str, number: int, body: str,
                            event: str = "COMMENT"):
        if not self.permissions.can_post_review():
            raise PermissionError("Posting reviews is disabled by policy")
        if event not in {"COMMENT", "APPROVE", "REQUEST_CHANGES"}:
            raise ValueError("Unsupported review event")
        owner, repo = repository.split("/", 1)
        return await self.client.post(
            f"/repos/{owner}/{repo}/pulls/{number}/reviews",
            {"body": body, "event": event}, "pull_requests:write"
        )
