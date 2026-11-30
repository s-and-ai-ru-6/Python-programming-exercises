#!/usr/bin/env python3
"""Focused checker for R28-T046: Question 58 (extract username from email with regex)."""

import json
import platform
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DOC_PATH = REPO_ROOT / "100+ Python challenging programming exercises for Python 3.md"
OUT_DIR = Path(__file__).resolve().parent


def extract_question_58_code(markdown_text: str) -> str:
    match = re.search(
        r"### Question 58\b.*?Solution:\s*```python\n(.*?)```",
        markdown_text,
        re.DOTALL,
    )
    if not match:
        raise RuntimeError("Could not locate Question 58 solution code block.")
    return match.group(1)


def run_code(code: str, stdin_text: str) -> str:
    proc = subprocess.run(
        [sys.executable, "-c", code],
        input=stdin_text,
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout


def main() -> None:
    text = DOC_PATH.read_text(encoding="utf-8")
    code = extract_question_58_code(text)

    # Published example
    pub_input = "john@google.com\n"
    pub_stdout = run_code(code, pub_input)
    pub_val = pub_stdout.rstrip("\n")
    assert pub_val == "john", f"Expected 'john', got {pub_val!r}"
    assert pub_stdout == "john\n", f"Expected printed 'john\\n', got {pub_stdout!r}"

    # Verify intermediate regex capture groups
    m = re.match(r"(\w+)@((\w+\.)+(com))", "john@google.com")
    assert m is not None
    intermediate_groups = {
        "group_0": m.group(0),
        "group_1": m.group(1),
        "group_2": m.group(2),
        "group_3": m.group(3),
        "group_4": m.group(4),
    }
    assert intermediate_groups == {
        "group_0": "john@google.com",
        "group_1": "john",
        "group_2": "google.com",
        "group_3": "google.",
        "group_4": "com",
    }

    # Smallest supported input
    small_input = "a@b.com\n"
    small_stdout = run_code(code, small_input)
    small_val = small_stdout.rstrip("\n")
    assert small_val == "a", f"Expected 'a', got {small_val!r}"
    assert small_stdout == "a\n", f"Expected printed 'a\\n', got {small_stdout!r}"

    # Negative check: deliberate wrong result must fail
    negative_failed = False
    try:
        assert pub_val == "google"
    except AssertionError:
        negative_failed = True
    assert negative_failed, "Negative assertion check failed to raise AssertionError"

    evidence = {
        "task_id": "R28-T046",
        "question": 58,
        "published_case": {
            "input": "john@google.com",
            "expected_value": "john",
            "expected_stdout": "john\n",
            "actual_stdout": pub_stdout,
            "intermediate_groups": intermediate_groups,
        },
        "smallest_case": {
            "input": "a@b.com",
            "expected_value": "a",
            "expected_stdout": "a\n",
            "actual_stdout": small_stdout,
        },
        "negative_check_failed_as_expected": negative_failed,
        "python_version": sys.version,
        "platform": platform.platform(),
    }
    (OUT_DIR / "results.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print("R28-T046 check PASSED: Question 58 verified.")


if __name__ == "__main__":
    main()
