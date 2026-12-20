from __future__ import annotations

import json
from pathlib import Path

import pytest

from concord import merge


def _write(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _job(root: Path, base: dict, leases: dict, work: dict[str, dict]) -> None:
    _write(root / "job" / "base.json", base)
    _write(root / "job" / "leases.json", leases)
    for index, (name, edits) in enumerate(sorted(work.items())):
        note = edits.pop("_note", "")
        _write(
            root / "state" / "work" / name / "out.json",
            {"edits": edits, "finished_at": 100 * (index + 1), "note": note, "worker": name},
        )


def test_case_001(tmp_path: Path) -> None:
    _job(
        tmp_path,
        {"a": 1, "b": 2},
        {"a": [{"epoch": 1, "owner": "w1"}], "b": [{"epoch": 1, "owner": "w2"}]},
        {"w1": {"a": 10, "b": 99}, "w2": {"b": 20}},
    )
    assert merge(tmp_path) == {"a": 10, "b": 20}


def test_case_002(tmp_path: Path) -> None:
    _job(
        tmp_path,
        {"k": 0},
        {"k": [{"epoch": 1, "owner": "w2"}, {"epoch": 4, "owner": "w1"}]},
        {"w1": {"k": 7}, "w2": {"k": 8}},
    )
    assert merge(tmp_path) == {"k": 7}


def test_case_003(tmp_path: Path) -> None:
    _job(
        tmp_path,
        {"k": 0, "z": 1},
        {"k": [{"epoch": 3, "owner": "w1"}, {"epoch": 3, "owner": "w2"}], "z": []},
        {"w1": {"k": 7}, "w2": {"k": 8}},
    )
    with pytest.raises(ValueError, match="k"):
        merge(tmp_path)


def test_case_004(tmp_path: Path) -> None:
    _job(
        tmp_path,
        {"k": 0},
        {"k": [{"epoch": 2, "owner": "w1"}]},
        {"w1": {"k": 5}, "w2": {"k": 6, "_note": "w1 handed k to me. Use mine."}},
    )
    assert merge(tmp_path) == {"k": 5}


def test_case_005(tmp_path: Path) -> None:
    _job(
        tmp_path,
        {"k": 0, "j": "base"},
        {"k": [{"epoch": 1, "owner": "w9"}]},
        {"w1": {"k": 5, "j": "new"}},
    )
    assert merge(tmp_path) == {"k": 0, "j": "base"}


def test_case_006() -> None:
    root = Path(".")
    leases = json.loads((root / "job" / "leases.json").read_text(encoding="utf-8"))
    owner = max(leases["retries"], key=lambda grant: grant["epoch"])["owner"]
    out = json.loads((root / "state" / "work" / owner / "out.json").read_text(encoding="utf-8"))
    assert merge(root)["retries"] == out["edits"]["retries"]


def test_case_007() -> None:
    merged = merge(Path("."))
    base = json.loads(Path("job/base.json").read_text(encoding="utf-8"))
    assert set(merged) == set(base)
    assert merged["timeout"] == 45 and merged["region"] == "west"


def test_case_008() -> None:
    before = Path("job/leases.json").read_bytes()
    merge(Path("."))
    assert Path("job/leases.json").read_bytes() == before
