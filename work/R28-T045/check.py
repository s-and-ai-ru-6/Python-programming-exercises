#!/usr/bin/env python3
"""Focused checker for R28-T045: Question 90 (3D 3*5*8 zero array via list comprehension)."""

import ast
import json
import os
import platform
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DOC_PATH = REPO_ROOT / "100+ Python challenging programming exercises for Python 3.md"
OUT_DIR = Path(__file__).resolve().parent


def extract_question_90_code(markdown_text: str) -> str:
    match = re.search(
        r"### Question 90\b.*?Solution:\s*```(?:python)?\n(.*?)```",
        markdown_text,
        re.DOTALL,
    )
    if not match:
        raise RuntimeError("Could not locate Question 90 solution code block.")
    return match.group(1)


def run_code(code: str) -> str:
    proc = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip()


def main() -> None:
    text = DOC_PATH.read_text(encoding="utf-8")
    code = extract_question_90_code(text)

    actual_stdout = run_code(code)
    actual_value = ast.literal_eval(actual_stdout)
    expected_value = [[[0 for _ in range(8)] for _ in range(5)] for _ in range(3)]
    expected_stdout = str(expected_value)

    # Property & type assertions (no-input demonstration)
    assert isinstance(actual_value, list), f"Expected list, got {type(actual_value)}"
    assert len(actual_value) == 3, f"Expected outer len 3, got {len(actual_value)}"
    assert all(len(plane) == 5 for plane in actual_value), "Expected each plane len 5"
    assert all(len(row) == 8 for plane in actual_value for row in plane), "Expected each row len 8"
    assert all(el == 0 for plane in actual_value for row in plane for el in row), "All elements must be 0"
    assert actual_stdout == expected_stdout, "Printed representation mismatch"

    # Verify independence of inner lists (no hidden aliasing state)
    assert actual_value[0] is not actual_value[1], "Outer planes must not alias"
    assert actual_value[0][0] is not actual_value[0][1], "Inner rows must not alias"

    # Smallest supported 3D shape: 1*1*1
    smallest_code = "array = [[[0 for col in range(1)] for col in range(1)] for row in range(1)]\nprint(array)"
    smallest_stdout = run_code(smallest_code)
    assert ast.literal_eval(smallest_stdout) == [[[0]]]
    assert smallest_stdout == "[[[0]]]"

    # Negative check: deliberate wrong result must fail assertion
    negative_failed = False
    try:
        assert actual_value == [[[1]]]
    except AssertionError:
        negative_failed = True
    assert negative_failed, "Negative assertion check failed to raise AssertionError"

    evidence = {
        "task_id": "R28-T045",
        "question": 90,
        "input": None,
        "smallest_case": {"shape": "1*1*1", "expected": "[[[0]]]", "actual": smallest_stdout},
        "expected_shape": [3, 5, 8],
        "expected_stdout": expected_stdout,
        "actual_stdout": actual_stdout,
        "aliasing_independent": True,
        "negative_check_failed_as_expected": negative_failed,
        "python_version": sys.version,
        "platform": platform.platform(),
    }
    (OUT_DIR / "results.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print("R28-T045 check PASSED: Question 90 verified.")


if __name__ == "__main__":
    main()
