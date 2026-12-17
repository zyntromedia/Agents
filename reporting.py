import json
from pathlib import Path
from datetime import datetime, timezone

class ReportWriter:
    def __init__(self, root: str = "reports"):
        self.root = Path(root)
        (self.root / "json").mkdir(parents=True, exist_ok=True)
        (self.root / "history").mkdir(parents=True, exist_ok=True)

    def write(self, report: dict) -> Path:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        name = f"review-{report['pull_number']}-{stamp}.json"
        path = self.root / "json" / name
        serialized = json.dumps(report, indent=2, ensure_ascii=False) + "\\n"
        path.write_text(serialized, encoding="utf-8")
        with (self.root / "history" / "reviews.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(report, ensure_ascii=False) + "\\n")
        return path
