from dolaai.github.client import GitHubClient

class CommentService:
    def __init__(self, client: GitHubClient):
        self.client = client

    async def create_issue_comment(self, repository: str, number: int, body: str):
        owner, repo = repository.split("/", 1)
        return await self.client.post(
            f"/repos/{owner}/{repo}/issues/{number}/comments",
            {"body": body}, "issues:write"
        )
