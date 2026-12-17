from dolaai.github.client import GitHubClient

class PullRequestService:
    def __init__(self, client: GitHubClient):
        self.client = client

    async def get(self, repository: str, number: int) -> dict:
        self._validate(repository, number)
        owner, repo = repository.split("/", 1)
        return await self.client.get(f"/repos/{owner}/{repo}/pulls/{number}")

    async def files(self, repository: str, number: int) -> list[dict]:
        self._validate(repository, number)
        owner, repo = repository.split("/", 1)
        data = await self.client.get(f"/repos/{owner}/{repo}/pulls/{number}/files")
        return data

    @staticmethod
    def _validate(repository: str, number: int):
        if repository.count("/") != 1 or any(not p for p in repository.split("/")):
            raise ValueError("repository must be OWNER/REPO")
        if number < 1:
            raise ValueError("pull request number must be positive")
