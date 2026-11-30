#!/usr/bin/env python3
"""Check for R28-T038 — Question 85 shuffle failure-case documentation.

Extracts the ACTUAL code block published under "### Question 85" in
"100+ Python challenging programming exercises for Python 3.md"
and runs it as a subprocess. Because shuffle() is nondeterministic,
the asserted contract is the permutation property documented in the
article: same length, same multiset of elements, still a list.

Also probes the documented misconception (`li = shuffle(li)` yields
None) and exercises bounded input variations.

Evidence (source, inputs, expected vs actual, tool versions) is
written next to this script. Exits non-zero on any failed assertion.

Usage:
    python3 work/R28-T038/check.py                  # real check
    python3 work/R28-T038/check.py --self-test           # wrong result fails
"""

import ast
import platform
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[1]
MD_PATH = ROOT / "100+ Python challenging programming exercises for Python 3.md"
QUESTION = 85
FIXTURE_LI = "[3,6,7,8]"

VARIATIONS = [
    ("empty list (smallest supported input)", "[]"),
    ("single element", "[3]"),
    ("two elements", "[1,2]"),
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


def check_permutation(source: str, li_literal: str, label: str,
                      runs: int, evidence: list, failures: list,
                      expect_len_delta: int = 0) -> None:
    """Run the published code `runs` times; assert permutation contract."""
    src = source.replace(f"li = {FIXTURE_LI}", f"li = {li_literal}")
    assert f"li = {li_literal}" in src, "fixture line not found"
    original = ast.literal_eval(li_literal)
    permutation_runs = 0
    for _ in range(runs):
        proc = run_source(src)
        if proc.returncode != 0:
            failures.append(f"{label}: exit {proc.returncode}: {proc.stderr.strip()}")
            continue
        try:
            value = ast.literal_eval(proc.stdout.strip())
        except (ValueError, SyntaxError):
            failures.append(f"{label}: stdout not a list literal: {proc.stdout!r}")
            continue
        want_len = len(original) + expect_len_delta
        if not isinstance(value, list) or len(value) != want_len:
            failures.append(f"{label}: {value!r} is not a list of len {want_len}")
        elif Counter(value) != Counter(original):
            failures.append(
                f"{label}: {value!r} is not a permutation of {original!r}"
            )
        else:
            permutation_runs += 1
    # Evidence is recorded canonically (sorted) because shuffle order is
    # intentionally nondeterministic; the permutation itself was asserted
    # above on every run.
    evidence.append(
        f"--- {label} (input {li_literal}, {runs} runs) ---\n"
        f"{permutation_runs}/{runs} runs printed a permutation; "
        f"sorted(output) == {sorted(original)} every time\n"
    )


def main() -> int:
    self_test = "--self-test" in sys.argv
    source = extract_question_source(MD_PATH.read_text("utf-8"), QUESTION)
    (WORK / "input.txt").write_text(source, encoding="utf-8")

    failures = []
    evidence = []

    # 1. Published fixture, run several times: permutation must always hold.
    check_permutation(source, FIXTURE_LI, "published fixture", 5,
                      evidence, failures,
                      expect_len_delta=1 if self_test else 0)

    # 2. Bounded variations.
    for name, lit in VARIATIONS:
        check_permutation(source, lit, name, 2, evidence, failures)

    # 3. Documented misconception probe: shuffle() returns None.
    probe = (
        "from random import shuffle\n"
        "li = [3,6,7,8]\n"
        "result = shuffle(li)\n"
        "print(repr(result))\n"
        "print(li)\n"
    )
    proc = run_source(probe)
    probe_out = proc.stdout.strip().splitlines()
    misconception_ok = (
        proc.returncode == 0
        and probe_out[:1] == ["None"]
        and len(probe_out) == 2
        and Counter(ast.literal_eval(probe_out[1])) == Counter([3, 6, 7, 8])
    )
    if not misconception_ok:
        failures.append(f"misconception probe failed: {proc.stdout!r} {proc.stderr!r}")
    shuffled = ast.literal_eval(probe_out[1]) if len(probe_out) == 2 else None
    evidence.append(
        "--- misconception probe: li = shuffle(li) ---\n"
        f"shuffle(li) returned: {probe_out[0] if probe_out else '<none>'}\n"
        f"li afterwards (sorted): {sorted(shuffled) if shuffled is not None else '?'}\n"
        "(shuffle returns None; li itself is permuted in place)\n"
    )

    (WORK / "actual.txt").write_text("".join(evidence), encoding="utf-8")
    (WORK / "expected.txt").write_text(
        "every run prints a permutation of the input list\n"
        "shuffle(li) returns None while li is shuffled in place\n",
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
    print("CHECK PASSED: Q85 shuffle permutation contract and "
          "None-return misconception verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
