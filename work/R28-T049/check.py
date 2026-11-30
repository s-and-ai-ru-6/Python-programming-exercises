#!/usr/bin/env python3
"""Focused checker for R28-T049: Question 59 (extract company name from email + resource behavior)."""

import json
import platform
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DOC_PATH = REPO_ROOT / "100+ Python challenging programming exercises for Python 3.md"
OUT_DIR = Path(__file__).resolve().parent


def extract_question_59_code(markdown_text: str) -> str:
    match = re.search(
        r"### Question 59\b.*?Solution:\s*```python\n(.*?)```",
        markdown_text,
        re.DOTALL,
    )
    if not match:
        raise RuntimeError("Could not locate Question 59 solution code block.")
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
    code = extract_question_59_code(text)

    # Published example
    pub_stdout = run_code(code, "john@google.com\n")
    pub_val = pub_stdout.rstrip("\n")
    assert pub_val == "google", f"Expected 'google', got {pub_val!r}"
    assert pub_stdout == "google\n", f"Expected printed 'google\\n', got {pub_stdout!r}"

    # Smallest supported input
    small_stdout = run_code(code, "a@b.com\n")
    small_val = small_stdout.rstrip("\n")
    assert small_val == "b", f"Expected 'b', got {small_val!r}"
    assert small_stdout == "b\n", f"Expected printed 'b\\n', got {small_stdout!r}"

    # Resource / copy-vs-view experiment
    pat = r"(\w+)@(\w+)\.(com)"
    observations = []
    for k in (1, 6, 1000):
        company = "x" * k
        email = f"u@{company}.com"
        m = re.match(pat, email)
        assert m is not None
        g2 = m.group(2)
        assert g2 == company
        observations.append({
            "company_len": k,
            "is_new_str_object": g2 is not email,
            "sizeof_input_bytes": sys.getsizeof(email),
            "sizeof_group2_bytes": sys.getsizeof(g2),
        })

    # Negative check: deliberate wrong result must fail
    negative_failed = False
    try:
        assert pub_val == "john"
    except AssertionError:
        negative_failed = True
    assert negative_failed, "Negative assertion check failed to raise AssertionError"

    evidence = {
        "task_id": "R28-T049",
        "question": 59,
        "published_case": {
            "input": "john@google.com",
            "expected_value": "google",
            "expected_stdout": "google\n",
            "actual_stdout": pub_stdout,
        },
        "smallest_case": {
            "input": "a@b.com",
            "expected_value": "b",
            "expected_stdout": "b\n",
            "actual_stdout": small_stdout,
        },
        "resource_observations": observations,
        "negative_check_failed_as_expected": negative_failed,
        "python_version": sys.version,
        "platform": platform.platform(),
    }
    (OUT_DIR / "results.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print("R28-T049 check PASSED: Question 59 verified.")


if __name__ == "__main__":
    main()
