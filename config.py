import os
from pathlib import Path
import yaml

def load_yaml(path: str) -> dict:
    file_path = Path(path)
    if not file_path.exists():
        return {}
    with file_path.open(encoding="utf-8") as stream:
        data = yaml.safe_load(stream) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Configuration must be a YAML mapping: {path}")
    return data

def github_token() -> str:
    return os.environ.get("GITHUB_TOKEN", "")
