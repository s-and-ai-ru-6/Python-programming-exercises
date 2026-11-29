from pathlib import Path
import re
import subprocess
import sys


article = Path(__file__).resolve().parents[2] / '100+ Python challenging programming exercises for Python 3.md'
source = article.read_text(encoding="utf-8")
section = re.search(r"^### Question 66\s*\n(.*?)(?=^### Question \d+|\Z)",
                    source, re.MULTILINE | re.DOTALL).group(1)
examples = re.findall(r"^```python[ \t]*\n(.*?)^```[ \t]*$", section,
                      re.MULTILINE | re.DOTALL)


def check(label, example, expected, stdin="", before="", after=""):
    result = subprocess.run(
        [sys.executable, "-c", before + examples[example] + after],
        input=stdin, capture_output=True, encoding="utf-8",
    )
    print(f"{label} | stdin={stdin!r} | expected={expected!r} | actual={result.stdout!r}")
    if result.returncode:
        print(result.stderr, file=sys.stderr, end="")
        raise SystemExit(result.returncode)
    if result.stdout != expected:
        raise SystemExit(f"Unexpected stdout for {label}")


print(sys.version.splitlines()[0])

profile = """import sys

calls = depth = max_depth = 0


def count_f(frame, event, arg):
    global calls, depth, max_depth
    if frame.f_code.co_name == "f":
        if event == "call":
            calls += 1
            depth += 1
            max_depth = max(depth, max_depth)
        elif event == "return":
            depth -= 1


sys.setprofile(count_f)
"""
for n, value, calls, depth in [(0, 0, 1, 1), (3, 2, 5, 3), (7, 13, 41, 7)]:
    after = (
        "sys.setprofile(None)\n"
        f"assert (calls, max_depth) == ({calls}, {depth}), (calls, max_depth)\n"
        f"assert type(f(n)) is int and f(n) == {value}\n"
        "print(f'calls={calls} max_depth={max_depth}')\n"
    )
    check(f"Fibonacci index {n}", 0, f"{value}\ncalls={calls} max_depth={depth}\n",
          stdin=f"{n}\n", before=profile, after=after)
