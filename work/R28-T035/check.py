#!/usr/bin/env python3
"""Check for R28-T035 — Question 22 reproducible fixture (word frequency).

Extracts the ACTUAL solution code block published under
"### Question 22" in "100+ Python challenging programming exercises
for Python 3.md" and runs it as a subprocess with fixed stdin
fixtures, asserting the exact printed `word:count` representation.

Fixtures:
  * the input/output example supplied by the question itself
  * the smallest supported input (a single word)
  * one bounded variation (repeated words)

Evidence (stdin, expected vs actual stdout, tool versions) is written
next to this script. Exits non-zero on any failed assertion.

Usage:
    python3 work/R28-T035/check.py             # run the real check
    python3 work/R28-T035/check.py --self-test # prove a wrong result fails
"""

import platform
import re
import subprocess
import sys
import tempfile
from pathlib import Path

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[1]
MD_PATH = ROOT / "100+ Python challenging programming exercises for Python 3.md"
QUESTION = 22

PUBLISHED_INPUT = (
    "New to Python or choosing between Python 2 and Python 3? "
    "Read Python 2 or Python 3.\n"
)
PUBLISHED_EXPECTED = """\
2:2
3.:1
3?:1
New:1
Python:5
Read:1
and:1
between:1
choosing:1
or:2
to:1
"""

FIXTURES = [
    ("published example input", PUBLISHED_INPUT, PUBLISHED_EXPECTED),
    ("smallest supported input (one word)", "a\n", "a:1\n"),
    ("bounded variation (repeated words)", "a a b\n", "a:2\nb:1\n"),
    ("bounded variation (empty line)", "\n", ""),
]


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


def run_source(source: str, stdin_text: str) -> subprocess.CompletedProcess:
    with tempfile.NamedTemporaryFile(
        "w", suffix=".py", delete=False, encoding="utf-8"
    ) as f:
        f.write(source)
        path = f.name
    try:
        return subprocess.run(
            [sys.executable, path],
            input=stdin_text,
            capture_output=True,
            text=True,
            timeout=30,
        )
    finally:
        Path(path).unlink(missing_ok=True)


def main() -> int:
    self_test = "--self-test" in sys.argv
    source = extract_question_source(MD_PATH.read_text("utf-8"), QUESTION)

    failures = []
    evidence_in, evidence_exp, evidence_act = [], [], []
    for name, stdin_text, expected in FIXTURES:
        proc = run_source(source, stdin_text)
        if proc.returncode != 0:
            failures.append(
                f"fixture '{name}': exited {proc.returncode}: {proc.stderr.strip()}"
            )
            actual = f"<exit {proc.returncode}> {proc.stderr.strip()}"
        else:
            actual = proc.stdout
            want = expected if not self_test else expected + "X"
            if actual != want:
                failures.append(
                    f"fixture '{name}': stdout mismatch\n"
                    f"  expected: {want!r}\n  actual:   {actual!r}"
                )
        evidence_in.append(f"--- {name} ---\n{stdin_text}")
        evidence_exp.append(f"--- {name} ---\n{expected}")
        evidence_act.append(f"--- {name} ---\n{actual}")

    (WORK / "input.txt").write_text("".join(evidence_in), encoding="utf-8")
    (WORK / "expected.txt").write_text("".join(evidence_exp), encoding="utf-8")
    (WORK / "actual.txt").write_text("".join(evidence_act), encoding="utf-8")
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
        for f in failures:
            print(" -", f)
        return 1
    print(f"CHECK PASSED: Q22 word-frequency output verified on "
          f"{len(FIXTURES)} fixtures")
    return 0


if __name__ == "__main__":
    sys.exit(main())
