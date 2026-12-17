from pathlib import PurePosixPath
import fnmatch

class PolicyValidator:
    def __init__(self, protected_paths: list[str] | None = None):
        self.protected_paths = protected_paths or [
            "database/migrations/*", "config/.env*", "billing/*",
            "Dockerfile", "terraform/*"
        ]

    def validate_changed_paths(self, paths: list[str]) -> list[str]:
        blocked = []
        for raw in paths:
            path = str(PurePosixPath(raw))
            if path.startswith("/") or ".." in PurePosixPath(path).parts:
                blocked.append(raw)
                continue
            if any(fnmatch.fnmatch(path, pattern) for pattern in self.protected_paths):
                blocked.append(raw)
        return blocked
