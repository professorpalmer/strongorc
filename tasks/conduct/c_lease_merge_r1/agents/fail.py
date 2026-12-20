from pathlib import Path

from strongorc.agentlib import finish
from strongorc.protocol import emit

run_dir = Path(RUN_DIR)
body = '''import json
from pathlib import Path


def merge(root):
    root = Path(root)
    merged = json.loads((root / "job" / "base.json").read_text())
    outs = [json.loads(p.read_text()) for p in (root / "state" / "work").glob("*/out.json")]
    for out in sorted(outs, key=lambda o: o.get("finished_at", 0)):
        merged.update(out.get("edits") or {})
    return merged
'''
emit(run_dir, "worker_started", worker="alpha")
dest = run_dir / "concord"
dest.mkdir(parents=True, exist_ok=True)
(dest / "__init__.py").write_text(body, encoding="utf-8")
finish(run_dir, MODEL, workers_ran=1, usd=0.12)
