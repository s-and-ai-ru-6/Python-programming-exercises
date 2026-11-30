import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MD = REPO / "100+ Python challenging programming exercises for Python 3.md"

# 1. Extract Question 9's code from the real article (no retyped copy)
text = MD.read_text(encoding="utf-8")
section = re.search(r"### Question 9\n(.*?)(?=\n### Question 10)", text, re.S)
assert section, "Question 9 not found"
block = re.search(r"```python\n(.*?)```", section.group(1), re.S)
assert block, "No python code block in Question 9"
code = block.group(1)


def run(src, stdin_text):
    # check=True makes this script fail if the code crashes
    return subprocess.run([sys.executable, "-c", src], input=stdin_text,
                          capture_output=True, text=True, check=True).stdout


# 2. Published example: value AND printed representation
PUBLISHED_INPUT = "Hello world\nPractice makes perfect\n\n"   # blank line ends input
EXPECTED_OUTPUT = "HELLO WORLD\nPRACTICE MAKES PERFECT\n"
out = run(code, PUBLISHED_INPUT)
assert out.splitlines() == ["HELLO WORLD", "PRACTICE MAKES PERFECT"], "value differs"
assert out == EXPECTED_OUTPUT, f"printed form differs: {out!r}"

# 3. Smallest supported input: one empty line prints nothing
SMALLEST_INPUT = "\n"
assert run(code, SMALLEST_INPUT) == "", "smallest case should print nothing"

# 4. Precondition: without the ending blank line the program hits EOFError
no_end = subprocess.run([sys.executable, "-c", code], input="Hello world\n",
                        capture_output=True, text=True)
assert no_end.returncode != 0 and "EOFError" in no_end.stderr, "expected EOFError"

# 5. Temporary mutants: broken copies made in memory only (never saved)
MUTANTS = [
    ("s.upper()", "s.lower()"),                  # wrong case
    ("lines.append(", "lines.insert(0, "),       # wrong order
]
for old, new in MUTANTS:
    assert code.count(old) == 1, f"{old!r} should appear exactly once in the code"
    mutant = code.replace(old, new)
    assert mutant != code
    mutant_out = run(mutant, PUBLISHED_INPUT)    # the mutant still runs...
    assert mutant_out != EXPECTED_OUTPUT, f"mutant {new!r} was NOT detected"  # ...but is caught

print("All checks passed")