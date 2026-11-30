#!/usr/bin/env python3
"""Focused check for Question 21 (R28-T057)."""

import json
import pathlib
import re
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC_PATH = REPO_ROOT / "100+ Python challenging programming exercises for Python 3.md"
OUT_PATH = pathlib.Path(__file__).resolve().parent / "results.json"


def extract_question_solution(md_text: str, question_num: int) -> str:
    pattern = rf"### Question {question_num}\b.*?\n```python\n(.*?)```"
    match = re.search(pattern, md_text, re.DOTALL)
    if not match:
        raise AssertionError(f"Could not extract Solution code block for Question {question_num}")
    return match.group(1)


def run_python_with_stdin(code: str, stdin_data: str) -> str:
    proc = subprocess.run(
        [sys.executable, "-c", code],
        input=stdin_data,
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout


def main() -> None:
    md_text = DOC_PATH.read_text(encoding="utf-8")
    code = extract_question_solution(md_text, 21)

    published_input = "UP 5\nDOWN 3\nLEFT 3\nRIGHT 2\n\n"
    actual_published = run_python_with_stdin(code, published_input)
    assert actual_published == "2\n", f"Expected '2\\n', got {actual_published!r}"
    assert int(actual_published.strip()) == 2

    smallest_input = "UP 1\n\n"
    actual_smallest = run_python_with_stdin(code, smallest_input)
    assert actual_smallest == "1\n", f"Expected '1\\n', got {actual_smallest!r}"
    assert int(actual_smallest.strip()) == 1

    results = {
        "task_id": "R28-T057",
        "question": 21,
        "python_version": sys.version,
        "cases": [
            {
                "name": "published_example",
                "input": published_input,
                "expected_stdout": "2\n",
                "actual_stdout": actual_published,
                "expected_value": 2,
                "actual_value": int(actual_published.strip()),
            },
            {
                "name": "smallest_supported_input",
                "input": smallest_input,
                "expected_stdout": "1\n",
                "actual_stdout": actual_smallest,
                "expected_value": 1,
                "actual_value": int(actual_smallest.strip()),
            },
        ],
        "status": "PASS",
    }
    OUT_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print("R28-T057 check PASSED")


if __name__ == "__main__":
    main()
