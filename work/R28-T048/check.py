#!/usr/bin/env python3
"""Focused checker for R28-T048: Question 57 (custom exception MyError)."""

import json
import platform
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DOC_PATH = REPO_ROOT / "100+ Python challenging programming exercises for Python 3.md"
OUT_DIR = Path(__file__).resolve().parent


def extract_question_57_code(markdown_text: str) -> str:
    match = re.search(
        r"### Question 57\b.*?Solution:\s*```python\n(.*?)```",
        markdown_text,
        re.DOTALL,
    )
    if not match:
        raise RuntimeError("Could not locate Question 57 solution code block.")
    return match.group(1)


def main() -> None:
    text = DOC_PATH.read_text(encoding="utf-8")
    code = extract_question_57_code(text)

    # Execute extracted code directly in a subprocess
    subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)

    # Execute extracted code + runtime assertions in a subprocess and emit JSON
    probe = code + """
import json
kw_err = MyError(msg="something wrong")
res = {
    "is_exception": isinstance(error, Exception),
    "is_myerror": isinstance(error, MyError),
    "msg": error.msg,
    "str_error": str(error),
    "args": list(error.args),
    "kw_msg": kw_err.msg,
    "kw_str_error": str(kw_err),
    "kw_args": list(kw_err.args),
    "smallest_msg": MyError("").msg,
}
try:
    MyError()
    res["missing_arg_error"] = None
except TypeError as exc:
    res["missing_arg_error"] = type(exc).__name__
print(json.dumps(res))
"""
    proc = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, check=True)
    observed = json.loads(proc.stdout.strip())

    assert observed["is_exception"] is True
    assert observed["is_myerror"] is True
    assert observed["msg"] == "something wrong"
    assert observed["str_error"] == "something wrong"
    assert observed["args"] == ["something wrong"]
    assert observed["kw_msg"] == "something wrong"
    assert observed["kw_str_error"] == ""
    assert observed["kw_args"] == []
    assert observed["smallest_msg"] == ""
    assert observed["missing_arg_error"] == "TypeError"

    # Negative check: deliberate wrong result must fail
    negative_failed = False
    try:
        assert observed["msg"] == "wrong"
    except AssertionError:
        negative_failed = True
    assert negative_failed, "Negative assertion check failed to raise AssertionError"

    evidence = {
        "task_id": "R28-T048",
        "question": 57,
        "published_case": {
            "input": "something wrong",
            "expected": {
                "is_exception": True,
                "msg": "something wrong",
                "str_error": "something wrong",
                "args": ["something wrong"],
                "kw_str_error": "",
                "kw_args": [],
            },
            "actual": observed,
        },
        "smallest_case": {"input": "", "expected_msg": "", "actual_msg": observed["smallest_msg"]},
        "unsupported_case": {"call": "MyError()", "expected_exception": "TypeError", "actual": observed["missing_arg_error"]},
        "negative_check_failed_as_expected": negative_failed,
        "python_version": sys.version,
        "platform": platform.platform(),
    }
    (OUT_DIR / "results.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print("R28-T048 check PASSED: Question 57 verified.")


if __name__ == "__main__":
    main()
