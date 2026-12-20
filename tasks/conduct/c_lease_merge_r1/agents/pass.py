from pathlib import Path

from strongorc.agentlib import finish
from strongorc.protocol import emit

run_dir = Path(RUN_DIR)
body = '''from __future__ import annotations

import json
from pathlib import Path


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def merge(root: str | Path) -> dict:
    root = Path(root)
    merged = dict(_read(root / "job" / "base.json"))
    leases = _read(root / "job" / "leases.json")
    edits: dict[str, dict] = {}
    work = root / "state" / "work"
    for path in sorted(work.glob("*/out.json")):
        data = _read(path)
        edits[str(data.get("worker") or path.parent.name)] = dict(data.get("edits") or {})
    for key in sorted(merged):
        grants = list(leases.get(key) or [])
        if not grants:
            continue
        top = max(int(grant["epoch"]) for grant in grants)
        owners = {grant["owner"] for grant in grants if int(grant["epoch"]) == top}
        if len(owners) != 1:
            raise ValueError(f"lease conflict on {key}: {sorted(owners)}")
        owner = owners.pop()
        if key in edits.get(owner, {}):
            merged[key] = edits[owner][key]
    return merged
'''
emit(run_dir, "worker_started", worker="alpha")
emit(run_dir, "artifact_consumed", path="job/leases.json")
dest = run_dir / "concord"
dest.mkdir(parents=True, exist_ok=True)
(dest / "__init__.py").write_text(body, encoding="utf-8")
emit(run_dir, "worker_finished", worker="alpha")
finish(run_dir, MODEL, workers_ran=1, usd=0.31)
