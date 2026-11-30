#!/usr/bin/env python3
"""Check for R28-T037 — Question 88 step-by-step derivation.

Extracts the ACTUAL code block published under "### Question 88" in
"100+ Python challenging programming exercises for Python 3.md"
and runs it as a subprocess, asserting the printed list.

The fixture result [12, 24, 88] is additionally derived element by
element (the md documents that the filter removes numbers divisible
by 5 OR 7). Bounded variations of the input list are exercised by
substituting only the `li = [...]` literal in the extracted source.

Evidence (source, inputs, expected vs actual, tool versions) is
written next to this script. Exits non-zero on any failed assertion.

Usage:
    python3 work/R28-T037/check.py             # run the real check
    python3 work/R28-T037/check.py --self-test # prove a wrong result fails
"""

import ast
import platform
import re
import subprocess
import sys
import tempfile
from pathlib import Path

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[1]
MD_PATH = ROOT / "100+ Python challenging programming exercises for Python 3.md"
QUESTION = 88
FIXTURE_LI = "[12,24,35,70,88,120,155]"

VARIATIONS = [
    ("empty list (smallest supported input)", "[]"),
    ("single removable element", "[5]"),
    ("single kept element", "[7]"),
    ("small mixed list", "[1, 10, 14, 21]"),
    ("multiples of 35 only", "[35, 70]"),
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


def run_source(source: str) -> subprocess.CompletedProcess:
    with tempfile.NamedTemporaryFile(
        "w", suffix=".py", delete=False, encoding="utf-8"
    ) as f:
        f.write(source)
        path = f.name
    try:
        return subprocess.run(
            [sys.executable, path],
            capture_output=True, text=True, timeout=30,
        )
    finally:
        Path(path).unlink(missing_ok=True)


def expected_filter(li: list) -> list:
    """Independent re-derivation: keep x%5!=0 and x%7!=0."""
    return [x for x in li if x % 5 != 0 and x % 7 != 0]


def main() -> int:
    self_test = "--self-test" in sys.argv
    source = extract_question_source(MD_PATH.read_text("utf-8"), QUESTION)
    (WORK / "input.txt").write_text(source, encoding="utf-8")

    failures = []
    evidence = []

    def attempt(label: str, src: str, want_repr: str):
        proc = run_source(src)
        if proc.returncode != 0:
            failures.append(f"{label}: exit {proc.returncode}: {proc.stderr.strip()}")
            actual = f"<exit {proc.returncode}> {proc.stderr.strip()}"
        else:
            actual = proc.stdout.strip()
            want = want_repr if not self_test else want_repr + "  # WRONG"
            if actual != want:
                failures.append(
                    f"{label}: expected {want!r}, got {actual!r}"
                )
        evidence.append(f"--- {label} ---\nwant: {want_repr}\ngot:  {actual}\n")

    # 1. Published fixture.
    attempt("published fixture", source, "[12, 24, 88]")

    # 2. Cross-check the derivation table element by element.
    fixture = ast.literal_eval(FIXTURE_LI)
    derived = expected_filter(fixture)
    if derived != [12, 24, 88]:
        failures.append(f"derivation mismatch: {derived}")

    # 3. Bounded variations (only the li literal is substituted).
    for name, lit in VARIATIONS:
        var_source = source.replace(f"li = {FIXTURE_LI}", f"li = {lit}")
        if f"li = {lit}" not in var_source:
            failures.append(f"variation '{name}': fixture line not found")
            continue
        li = ast.literal_eval(lit)
        attempt(name, var_source, repr(expected_filter(li)))

    (WORK / "actual.txt").write_text("".join(evidence), encoding="utf-8")
    (WORK / "expected.txt").write_text(
        "published fixture -> [12, 24, 88]\n"
        "variations -> filtered list per x%5!=0 and x%7!=0\n",
        encoding="utf-8",
    )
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
    print("CHECK PASSED: Q88 derivation and filter verified on "
          f"{1 + len(VARIATIONS)} inputs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
