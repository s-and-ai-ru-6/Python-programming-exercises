import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MD = REPO / "100+ Python challenging programming exercises for Python 3.md"

# 1. Extract Question 77's code from the real article (no retyped copy)
text = MD.read_text(encoding="utf-8")
section = re.search(r"### Question 77\n(.*?)(?=\n### Question 78)", text, re.S)
assert section, "Question 77 not found"
block = re.search(r"```python\n(.*?)```", section.group(1), re.S)
assert block, "No python code block in Question 77"
code = block.group(1)


def run(src):
    # check=True makes this script fail if the code crashes
    return subprocess.run([sys.executable, "-c", src],
                          capture_output=True, text=True, check=True).stdout


# 2. Published code: output must be a multiple of 35, printed as "<number>\n"
VALID = {0, 35, 70, 105, 140, 175}
for _ in range(50):
    out = run(code)
    value = int(out)
    assert value in VALID, f"unexpected value {value}"
    assert out == f"{value}\n", f"bad printed form {out!r}"

# 3. Smallest case: range(11) gives [0], so the output is exactly "0\n"
small = code.replace("range(201)", "range(11)")
assert small != code, "range(201) not found in the code"
EXPECTED = "0\n"
assert run(small) == EXPECTED, "smallest case failed"

print("All checks passed")