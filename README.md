# DolaAI v1.1

GitHub-native multi-agent PR review and repository security automation.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
pytest
```

Set `GITHUB_TOKEN` before invoking GitHub API integrations. Use a fine-grained token
restricted to the target repository. The runtime does not merge pull requests.

## Run a review

```bash
python -m dolaai --repo OWNER/REPO --pr 123
```

## Safety model

- Read-only GitHub API operations are the default.
- Posting a review is disabled unless `--post-review` is explicitly supplied.
- No merge, branch deletion, workflow dispatch, or repository mutation is implemented.
- Secret scanning reports only file/line and detector type; matched secret values are redacted.
- Reports may contain repository metadata. Store them as CI artifacts with appropriate access controls.

## Layout

The Python package lives in `dolaai/`; the requested top-level directories are preserved.
