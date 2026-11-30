import inspect
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MD = REPO / "100+ Python challenging programming exercises for Python 3.md"

# 1. Extract Question 24's code from the real article (no retyped copy)
text = MD.read_text(encoding="utf-8")
section = re.search(r"### Question 24\n(.*?)(?=\n### Question 25)", text, re.S)
assert section, "Question 24 not found"
block = re.search(r"```python\n(.*?)```", section.group(1), re.S)
assert block, "No python code block in Question 24"
code = block.group(1)
assert "print(square(2))" in code, "published example call not found"


def run(src):
    # Hidden state: PYTHONOPTIMIZE=2 would strip square's docstring. Remove it
    # from a COPY of the environment, so this process's own settings never change.
    env = {k: v for k, v in os.environ.items() if k != "PYTHONOPTIMIZE"}
    # check=True makes this script fail if the code crashes
    return subprocess.run([sys.executable, "-c", src], capture_output=True,
                          text=True, check=True, env=env).stdout


# 2. Property/type for the no-input part: each built-in doc is a non-empty str
for obj in (abs, int, input):
    assert isinstance(obj.__doc__, str) and obj.__doc__, f"{obj} has no doc string"
# The same interpreter produces the child's output, so compare with its own docs
BUILTIN_DOCS = "".join(f"{obj.__doc__}\n" for obj in (abs, int, input))

# 3. Fixture: the published example, split into its three parts
EXPECTED_SQUARE_2 = "4\n"
EXPECTED_DOC = ("Return the square value of the input number.\n\n"
                "The input number must be integer.")
out = run(code)
assert out.startswith(BUILTIN_DOCS), "built-in docs differ from this interpreter's"
rest = out[len(BUILTIN_DOCS):]
assert rest.startswith(EXPECTED_SQUARE_2), "square(2) printed an unexpected value"
printed_doc = rest[len(EXPECTED_SQUARE_2):]
assert printed_doc.endswith("\n"), "docstring line not terminated"
# cleandoc removes the indentation, so this passes on Python 3.12 and 3.13+
assert inspect.cleandoc(printed_doc) == EXPECTED_DOC, "square docstring differs"

# 4. Reproducible: a second run prints exactly the same
assert run(code) == out, "output changed between runs"

# 5. Smallest supported input: square(0) prints "0" plus a newline
SMALLEST_EXPECTED = "0\n"
assert run(code + "\nprint(square(0))\n") == out + SMALLEST_EXPECTED, \
    "smallest case failed"

# 6. Property/type: square returns an int and has a str docstring
run(code + "\nassert type(square(0)) is int and type(square.__doc__) is str\n")

print("All checks passed")
