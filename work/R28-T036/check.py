#!/usr/bin/env python3
"""Check for R28-T036 — Question 63 coding-cookie clarification.

Extracts the ACTUAL snippet published under "### Question 63" in
"100+ Python challenging programming exercises for Python 3.md",
executes it (it is comment-only, so the asserted property is the
stated one: the file carries a valid PEP 263 UTF-8 coding cookie),
and verifies:

  * the snippet runs cleanly under python3
  * a `coding[:=]...` cookie appears on line 1 or 2 (PEP 263)
  * tokenize.detect_encoding reports 'utf-8' for the snippet bytes

Evidence (source, expected vs actual, tool versions) is written next
to this script. Exits non-zero on any failed assertion.

Usage:
    python3 work/R28-T036/check.py             # run the real check
    python3 work/R28-T036/check.py --self-test # prove a wrong result fails
"""

import io
import platform
import re
import subprocess
import sys
import tempfile
import tokenize
from pathlib import Path

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[1]
MD_PATH = ROOT / "100+ Python challenging programming exercises for Python 3.md"
QUESTION = 63

CODING_RE = re.compile(r"coding[:=]\s*([-\w.]+)")


def extract_question_source(md_text: str, question: int) -> str:
    section = re.search(
        rf"^### Question {question}\b.*?(?=^### Question |\Z)",
        md_text,
        re.S | re.M,
    )
    if not section:
        raise AssertionError(f"Question {question} section not found")
    block = re.search(r"```\w*\n(.*?)```", section.group(0), re.S)
    if not block:
        raise AssertionError(f"No code block found for Question {question}")
    return block.group(1)


def main() -> int:
    self_test = "--self-test" in sys.argv
    source = extract_question_source(MD_PATH.read_text("utf-8"), QUESTION)
    (WORK / "input.txt").write_text(source, encoding="utf-8")

    failures = []

    # 1. Execute the actual published snippet.
    with tempfile.NamedTemporaryFile(
        "w", suffix=".py", delete=False, encoding="utf-8"
    ) as f:
        f.write(source)
        path = f.name
    try:
        proc = subprocess.run(
            [sys.executable, path], capture_output=True, text=True, timeout=30
        )
    finally:
        Path(path).unlink(missing_ok=True)
    actual_run = f"exit={proc.returncode} stdout={proc.stdout!r} stderr={proc.stderr!r}"
    if proc.returncode != 0:
        failures.append(f"snippet failed to execute: {actual_run}")

    # 2. Assert the stated property: a PEP 263 UTF-8 coding cookie.
    lines = source.splitlines()
    cookie_line = None
    for lineno, line in enumerate(lines[:2], start=1):
        if line.lstrip().startswith("#") and CODING_RE.search(line):
            cookie_line = (lineno, CODING_RE.search(line).group(1))
            break
    if cookie_line is None:
        failures.append("no coding cookie on line 1 or 2 (PEP 263)")
        detected_encoding = None
    else:
        lineno, enc = cookie_line
        if lineno > 2:
            failures.append(f"cookie on line {lineno}, PEP 263 allows only 1-2")

    # 3. tokenize.detect_encoding over the actual bytes.
    readline = io.BytesIO(source.encode("utf-8")).readline
    try:
        detected_encoding = tokenize.detect_encoding(readline)[0]
    except (SyntaxError, UnicodeDecodeError) as e:
        detected_encoding = f"error: {e}"
        failures.append(f"detect_encoding failed: {e}")

    want_encoding = "latin-1" if self_test else "utf-8"
    if detected_encoding != want_encoding:
        failures.append(
            f"detect_encoding={detected_encoding!r}, expected {want_encoding!r}"
        )

    expected = (
        "exit=0 stdout='' stderr=''\n"
        "coding cookie on line <=2\n"
        f"detect_encoding='utf-8'\n"
    )
    actual = (
        f"{actual_run}\n"
        f"coding cookie: {cookie_line}\n"
        f"detect_encoding={detected_encoding!r}\n"
    )
    (WORK / "expected.txt").write_text(expected, encoding="utf-8")
    (WORK / "actual.txt").write_text(actual, encoding="utf-8")
    ver = subprocess.run(
        [sys.executable, "--version"], capture_output=True, text=True
    ).stdout.strip()
    (WORK / "versions.txt").write_text(
        f"python: {ver}\nplatform: {platform.platform()}\n"
        f"executable: {sys.executable}\n"
    )

    if self_test:
        detected = bool(failures)
        print("SELF-TEST: wrong expectation was rejected" if detected
              else "SELF-TEST FAILED: wrong result was not detected")
        return 0 if detected else 1

    if failures:
        print("CHECK FAILED")
        for f_ in failures:
            print(" -", f_)
        return 1
    print("CHECK PASSED: Q63 snippet is a valid PEP 263 UTF-8 coding cookie")
    return 0


if __name__ == "__main__":
    sys.exit(main())
