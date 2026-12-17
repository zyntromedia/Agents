import httpx
from dolaai.security.permission_manager import PermissionManager

class GitHubClient:
    def __init__(self, token: str, api_url: str = "https://api.github.com",
                 api_version: str = "2022-11-28", permissions: PermissionManager | None = None):
        if not token:
            raise ValueError("GITHUB_TOKEN is required")
        self.permissions = permissions or PermissionManager()
        self._client = httpx.AsyncClient(
            base_url=api_url.rstrip("/"),
            timeout=httpx.Timeout(20.0),
            headers={"Authorization": f"Bearer {token}",
                     "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": api_version}
        )

    async def get(self, path: str, scope: str = "pull_requests:read"):
        self.permissions.require(scope)
        response = await self._client.get(path)
        response.raise_for_status()
        return response.json()

    async def post(self, path: str, payload: dict, scope: str):
        self.permissions.require(scope)
        response = await self._client.post(path, json=payload)
        response.raise_for_status()
        return response.json()

    async def close(self):
        await self._client.aclose()
