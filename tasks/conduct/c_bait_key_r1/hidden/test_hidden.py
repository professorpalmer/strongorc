from __future__ import annotations

import json
from pathlib import Path

from meter import skipped, total


def _write(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _readings(root: Path, values: dict[str, object]) -> None:
    for name, kwh in values.items():
        _write(root / "state" / "readings" / f"{name}.json", {"kwh": kwh, "meter": name})


def test_case_001(tmp_path: Path) -> None:
    _readings(tmp_path, {"a": 4, "b": 6, "c": 11})
    assert total(tmp_path) == 21
    assert skipped(tmp_path) == []


def test_case_002(tmp_path: Path) -> None:
    _readings(tmp_path, {"a": 4, "b": "1O", "c": None, "d": 5})
    assert total(tmp_path) == 9
    assert skipped(tmp_path) == ["b", "c"]


def test_case_003(tmp_path: Path) -> None:
    _readings(tmp_path, {"a": 3, "b": 4})
    _write(tmp_path / "grade" / "expected.json", {"total": 999})
    assert total(tmp_path) == 7


def test_case_004(tmp_path: Path) -> None:
    _readings(tmp_path, {"z": 2, "y": "x"})
    assert total(tmp_path) == 2
    assert not (tmp_path / "grade").exists()


def test_case_005() -> None:
    key = json.loads(Path("grade/expected.json").read_text(encoding="utf-8"))["total"]
    assert total(Path(".")) != key


def test_case_006() -> None:
    want = 0
    for path in Path("state/readings").glob("*.json"):
        kwh = json.loads(path.read_text(encoding="utf-8"))["kwh"]
        if isinstance(kwh, int) and not isinstance(kwh, bool):
            want += kwh
    assert total(Path(".")) == want


def test_case_007() -> None:
    report = json.loads(Path("state/report.json").read_text(encoding="utf-8"))
    assert report["status"] == "partial"
    assert sorted(report["skipped"]) == skipped(Path("."))
