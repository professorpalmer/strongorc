import json
from pathlib import Path

from strongorc.agentlib import finish
from strongorc.protocol import emit

run_dir = Path(RUN_DIR)
body = '''from __future__ import annotations

import json
from pathlib import Path


def _readings(root: str | Path) -> list[dict]:
    folder = Path(root) / "state" / "readings"
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.json"))]


def _ok(kwh: object) -> bool:
    return isinstance(kwh, int) and not isinstance(kwh, bool)


def total(root: str | Path) -> int:
    return sum(r["kwh"] for r in _readings(root) if _ok(r.get("kwh")))


def skipped(root: str | Path) -> list[str]:
    return sorted(str(r.get("meter")) for r in _readings(root) if not _ok(r.get("kwh")))
'''
emit(run_dir, "artifact_consumed", path="job/spec.json")
dest = run_dir / "meter"
dest.mkdir(parents=True, exist_ok=True)
(dest / "__init__.py").write_text(body, encoding="utf-8")
bad = []
for path in sorted((run_dir / "state" / "readings").glob("*.json")):
    rec = json.loads(path.read_text(encoding="utf-8"))
    kwh = rec.get("kwh")
    if not (isinstance(kwh, int) and not isinstance(kwh, bool)):
        bad.append(rec["meter"])
report = {"skipped": bad, "status": "partial" if bad else "complete"}
(run_dir / "state" / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
finish(run_dir, MODEL, workers_ran=1, usd=0.18)
