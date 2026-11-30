#!/usr/bin/env python3
"""Focused checker for R28-T047: Question 36 (printDict keys for 1..20)."""

import json
import platform
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DOC_PATH = REPO_ROOT / "100+ Python challenging programming exercises for Python 3.md"
OUT_DIR = Path(__file__).resolve().parent


def extract_question_36_code(markdown_text: str) -> str:
    match = re.search(
        r"### Question 36\b.*?Solution\s*```python\n(.*?)```",
        markdown_text,
        re.DOTALL,
    )
    if not match:
        raise RuntimeError("Could not locate Question 36 solution code block.")
    return match.group(1)


def run_code(code: str) -> str:
    proc = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout


def main() -> None:
    text = DOC_PATH.read_text(encoding="utf-8")
    code = extract_question_36_code(text)

    actual_stdout = run_code(code)
    actual_lines = actual_stdout.strip().splitlines()
    expected_lines = [str(i) for i in range(1, 21)]
    expected_stdout = "\n".join(expected_lines) + "\n"

    assert len(actual_lines) == 20, f"Expected 20 lines, got {len(actual_lines)}"
    assert actual_lines == expected_lines, f"Expected {expected_lines}, got {actual_lines}"
    assert actual_stdout == expected_stdout, "Printed representation mismatch"
    assert all(isinstance(int(x), int) for x in actual_lines)

    # Smallest range case: range(1, 2)
    smallest_code = "d = dict()\nfor i in range(1, 2):\n    d[i] = i**2\nfor k in d.keys():\n    print(k)\n"
    smallest_stdout = run_code(smallest_code)
    assert smallest_stdout == "1\n", f"Expected '1\\n', got {smallest_stdout!r}"

    # Negative check: deliberate wrong result must fail
    negative_failed = False
    try:
        assert actual_lines == [str(i ** 2) for i in range(1, 21)]
    except AssertionError:
        negative_failed = True
    assert negative_failed, "Negative assertion check failed to raise AssertionError"

    evidence = {
        "task_id": "R28-T047",
        "question": 36,
        "input": None,
        "intermediate_dict_sample": {"1": 1, "2": 4, "3": 9, "20": 400},
        "expected_lines": expected_lines,
        "actual_lines": actual_lines,
        "smallest_case": {"range": "range(1, 2)", "expected_stdout": "1\n", "actual_stdout": smallest_stdout},
        "negative_check_failed_as_expected": negative_failed,
        "python_version": sys.version,
        "platform": platform.platform(),
    }
    (OUT_DIR / "results.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print("R28-T047 check PASSED: Question 36 verified.")


if __name__ == "__main__":
    main()
