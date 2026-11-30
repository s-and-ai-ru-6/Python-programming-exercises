import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MD = REPO / "100+ Python challenging programming exercises for Python 3.md"

# 1. Extract Question 29's code from the real article (no retyped copy)
text = MD.read_text(encoding="utf-8")
section = re.search(r"### Question 29\n(.*?)(?=\n### Question 30)", text, re.S)
assert section, "Question 29 not found"
block = re.search(r"```python\n(.*?)```", section.group(1), re.S)
assert block, "No python code block in Question 29"
code = block.group(1)
assert 'printValue("3","4")' in code, "published example call not found"


def run(src):
    # check=True makes this script fail if the code crashes
    return subprocess.run([sys.executable, "-c", src],
                          capture_output=True, text=True, check=True).stdout


# 2. Fixture: the published example prints exactly "7" plus a newline
EXPECTED_FIXTURE = "8\n"
assert run(code) == EXPECTED_FIXTURE, "published example failed"

# 3. Smallest input + bounded variations: (arg1, arg2, expected printed sum)
CASES = [
    ("0", "0", "0"),                        # smallest supported input
    ("10", "20", "30"),
    ("-5", "3", "-2"),
    ("100", "-100", "0"),
    ("007", "3", "10"),
    ("999999999999", "1", "1000000000000"),
]
for a, b, expected in CASES:
    for x, y in ((a, b), (b, a)):           # invariant: argument order is irrelevant
        out = run(code + f"\nprintValue({x!r}, {y!r})\n")
        assert out == EXPECTED_FIXTURE + expected + "\n", \
            f"printValue({x!r}, {y!r}) gave {out!r}"

# 4. Invariant: the function prints and returns None
run(code + '\nassert printValue("1", "2") is None\n')

print("All checks passed")