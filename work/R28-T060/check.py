#!/usr/bin/env python3
"""Focused check for Question 89 (R28-T060), including mutant discrimination."""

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


def run_python(code: str) -> str:
    proc = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout


def main() -> None:
    md_text = DOC_PATH.read_text(encoding="utf-8")
    code = extract_question_solution(md_text, 89)

    # 1. Exact published example
    actual_stdout = run_python(code)
    assert actual_stdout == "[24, 70, 120]\n", f"Expected '[24, 70, 120]\\n', got {actual_stdout!r}"

    # 2. Smallest supported inputs using the extracted predicate
    smallest_two = run_python(
        code.replace("[12,24,35,70,88,120,155]", "[12, 24]")
    )
    assert smallest_two == "[24]\n", f"Expected '[24]\\n', got {smallest_two!r}"

    smallest_one = run_python(
        code.replace("[12,24,35,70,88,120,155]", "[12]")
    )
    assert smallest_one == "[]\n", f"Expected '[]\\n', got {smallest_one!r}"

    # 3. Temporary one-operation mutant (i%2!=0 -> i%2==0) must be distinguished
    mutant_code, count = re.subn(r"i\s*%\s*2\s*!=\s*0", "i%2==0", code, count=1)
    assert count == 1, "Failed to construct one-operation mutant"
    mutant_stdout = run_python(mutant_code)
    assert mutant_stdout != actual_stdout, "Mutant was not distinguished from correct solution"
    assert mutant_stdout == "[12, 35, 88, 155]\n", f"Unexpected mutant output: {mutant_stdout!r}"

    results = {
        "task_id": "R28-T060",
        "question": 89,
        "python_version": sys.version,
        "published_example_stdout": actual_stdout.strip(),
        "smallest_inputs": {
            "[12, 24]": smallest_two.strip(),
            "[12]": smallest_one.strip(),
        },
        "mutant": {
            "mutation": "i%2!=0 -> i%2==0",
            "mutant_stdout": mutant_stdout.strip(),
            "distinguished": True,
        },
        "status": "PASS",
    }
    OUT_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print("R28-T060 check PASSED")


if __name__ == "__main__":
    main()
