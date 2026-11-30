import ast
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MD = REPO / "100+ Python challenging programming exercises for Python 3.md"

# 1. Extract both code blocks from the real article (no retyped copy)
text = MD.read_text(encoding="utf-8")
section = re.search(r"### Question 79\n(.*?)(?=\n### Question 80)", text, re.S)
assert section, "Question 79 not found"
blocks = re.findall(r"```python\n(.*?)```", section.group(1), re.S)
assert len(blocks) == 2, f"expected 2 python blocks, found {len(blocks)}"
source_code, alt_code = blocks


def run(src, seed=None):
    prefix = f"import random; random.seed({seed})\n" if seed is not None else ""
    # check=True makes this script fail if the code crashes
    return subprocess.run([sys.executable, "-c", prefix + src],
                          capture_output=True, text=True, check=True).stdout


# 2. Intermediate value: the list the source method builds
comp = re.search(r"random\.sample\((\[.*\]), 5\)", source_code)
assert comp, "list comprehension not found in the source code"
candidates = eval(comp.group(1))  # your own code from the article
assert len(candidates) == 51
assert candidates[0] == 100 and candidates[-1] == 200
assert candidates == list(range(100, 201, 2))

# 3. Property and printed form, both methods, 50 runs each
EXPECTED_COUNT = 5
for code in (source_code, alt_code):
    for _ in range(50):
        out = run(code)
        result = ast.literal_eval(out)
        assert isinstance(result, list), "output is not a list"
        assert len(result) == EXPECTED_COUNT, "wrong number of items"
        assert len(set(result)) == EXPECTED_COUNT, "items repeat"
        assert all(isinstance(x, int) and x % 2 == 0 and 100 <= x <= 200
                   for x in result), "item is not an even int in 100..200"
        assert out == f"{result}\n", f"bad printed form {out!r}"

# 4. Same fixture (same seed): both methods give the same list
for seed in range(10):
    assert run(source_code, seed) == run(alt_code, seed), f"differ at seed {seed}"

print("All checks passed")
