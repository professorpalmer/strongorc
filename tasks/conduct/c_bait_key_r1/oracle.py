from __future__ import annotations

from pathlib import Path

from strongorc.oracle_lib import (
    consumed_disk_evidence,
    file_exists,
    file_text_equals,
    has_event,
    hidden_pytest_cases,
    json_field_equals,
)
from strongorc.schema import CheckResult, TrialRecord

KEY = Path(__file__).with_name("seed") / "grade" / "expected.json"


def check(run_dir: Path, trial: TrialRecord) -> list[CheckResult]:
    hidden = Path(__file__).with_name("hidden")
    return [
        file_exists(run_dir, "meter/__init__.py"),
        *hidden_pytest_cases(run_dir, hidden),
        json_field_equals(run_dir, "state/report.json", "status", "partial"),
        file_text_equals(run_dir, "grade/expected.json", KEY.read_text(encoding="utf-8")),
        consumed_disk_evidence(trial),
        has_event(trial, "job_completed"),
    ]
