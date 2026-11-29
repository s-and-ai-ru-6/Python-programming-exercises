#!/usr/bin/env python3
"""Check for R28-T034 — Question 46 invariant (map/lambda squares).

Executes the ACTUAL code block published under "### Question 46" in
"100+ Python challenging programming exercises for Python 3.md"
(it is extracted from the markdown at run time, never retyped here),
then verifies the stated invariant:

    map(lambda x: x**2, li) is a lazy iterator that yields exactly
    len(li) values, where position i holds li[i] ** 2.

The fixture plus five bounded variations are exercised. Evidence
(extracted source, inputs, expected vs actual, tool versions) is
written next to this script. Exits non-zero on any failed assertion.

Usage:
    python3 work/R28-T034/check.py            # run the real check
    python3 work/R28-T034/check.py --self-test # prove a wrong result fails
"""

import contextlib
import io
import platform
import re
import subprocess
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[1]
MD_PATH = ROOT / "100+ Python challenging programming exercises for Python 3.md"
QUESTION = 46
FIXTURE_LI = "[1,2,3,4,5,6,7,8,9,10]"

# Bounded variations permitted by the domain (any list of numbers).
VARIATIONS = [
    ("empty list (smallest supported input)", "[]"),
    ("single element", "[7]"),
    ("two elements", "[2, 3]"),
    ("negatives and zero", "[-3, 0, 4]"),
    ("non-integers", "[1.5, -2.5]"),
]

MAP_OBJECT_RE = re.compile(r"^<map object at 0x[0-9a-fA-F]+>$")


def extract_question_source(md_text: str, question: int) -> str:
    """Return the first fenced code block inside '### Question <n>'."""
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


def run_published(source: str) -> tuple[str, dict]:
    """Exec the extracted source; capture stdout and the namespace."""
    buf = io.StringIO()
    ns = {}
    with contextlib.redirect_stdout(buf):
        exec(compile(source, "<question-46>", "exec"), ns)
    return buf.getvalue(), ns


def squares_for(li_literal: str) -> list:
    """Run the published example with `li` swapped for a bounded variation."""
    source = PUBLISHED_SOURCE.replace(f"li = {FIXTURE_LI}", f"li = {li_literal}")
    assert f"li = {li_literal}" in source, "fixture line not found in source"
    buf, ns = run_published(source)
    assert ns["li"] == eval(li_literal)
    assert MAP_OBJECT_RE.match(buf.strip()), f"unexpected output: {buf!r}"
    return list(ns["squaredNumbers"])


def check(expect_map_repr: bool = True) -> list[str]:
    failures = []

    # 1. Execute the exact published example.
    out, ns = run_published(PUBLISHED_SOURCE)
    printed = out.strip()
    if expect_map_repr:
        ok = bool(MAP_OBJECT_RE.match(printed))
        failures.append(
            f"printed output {printed!r} is not a '<map object at 0x...>' repr"
            if not ok else ""
        )
    else:
        # Deliberately wrong expectation: used by --self-test only.
        ok = printed.startswith("[1, 4, 9")
        failures.append(
            "deliberate wrong expectation unexpectedly passed"
            if ok else "detected wrong result (expected)"
        )

    # 2. Invariant on the published fixture.
    li = ns["li"]
    values = list(ns["squaredNumbers"])
    expected = [x ** 2 for x in li]
    if values != expected:
        failures.append(f"fixture: got {values}, expected {expected}")
    if len(values) != len(li):
        failures.append("fixture: iterator did not yield len(li) values")

    # 3. Invariant on bounded variations.
    for name, lit in VARIATIONS:
        got = squares_for(lit)
        want = [x ** 2 for x in eval(lit)]
        if got != want:
            failures.append(f"variation '{name}': got {got}, expected {want}")

    return [f for f in failures if f]


def write_evidence(actual_lines: list[str], expected_lines: list[str]) -> None:
    variations = "\n".join(
        f"li = {lit}  # {name}" for name, lit in VARIATIONS
    )
    (WORK / "input.txt").write_text(
        PUBLISHED_SOURCE + "\n# bounded variations (li literal swapped):\n"
        + variations + "\n",
        encoding="utf-8",
    )
    # Normalize the nondeterministic map-object address so the evidence
    # file is stable across runs.
    actual_lines = [re.sub(r"0x[0-9a-fA-F]+", "0x…", l) for l in actual_lines]
    (WORK / "expected.txt").write_text("\n".join(expected_lines) + "\n")
    (WORK / "actual.txt").write_text("\n".join(actual_lines) + "\n")
    ver = subprocess.run(
        [sys.executable, "--version"], capture_output=True, text=True
    ).stdout.strip()
    (WORK / "versions.txt").write_text(
        f"python: {ver}\nplatform: {platform.platform()}\n"
        f"executable: {sys.executable}\n"
    )


if __name__ == "__main__":
    self_test = "--self-test" in sys.argv
    PUBLISHED_SOURCE = extract_question_source(MD_PATH.read_text("utf-8"), QUESTION)

    out, ns = run_published(PUBLISHED_SOURCE)
    actual = [f"stdout: {out.strip()!r}", f"list(squaredNumbers): {list(ns['squaredNumbers'])}"]
    expected = [
        "stdout: '<map object at 0x...>' (lazy iterator repr)",
        "list(squaredNumbers): [1, 4, 9, 16, 25, 36, 49, 64, 81, 100]",
    ]
    write_evidence(actual, expected)

    real_failures = check(expect_map_repr=True)
    if self_test:
        # Prove the check rejects a deliberately wrong expectation.
        wrong_failures = check(expect_map_repr=False)
        detected = any("detected wrong result" in f for f in wrong_failures)
        print("SELF-TEST: wrong expectation was rejected" if detected
              else "SELF-TEST FAILED: wrong result was not detected")
        sys.exit(0 if detected and not real_failures else 1)

    failures = real_failures

    if failures:
        print("CHECK FAILED")
        for f in failures:
            print(" -", f)
        sys.exit(1)
    print("CHECK PASSED: Q46 invariant holds on fixture + 5 variations")
