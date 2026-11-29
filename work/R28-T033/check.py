from pathlib import Path
import re
import subprocess
import sys


article = Path(__file__).resolve().parents[2] / '100+ Python challenging programming exercises for Python 3.md'
source = article.read_text(encoding="utf-8")
section = re.search(r"^### Question 41\s*\n(.*?)(?=^### Question \d+|\Z)",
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

expected = "(1, 4, 9, 16, 25, 36, 49, 64, 81, 100, 121, 144, 169, 196, 225, 256, 289, 324, 361, 400)\n"
capture = """import builtins


def print(value):
    assert type(value) is tuple
    assert value == tuple(i ** 2 for i in range(1, 21))
    builtins.print(value)


"""
check("published no-input list method", 0, expected, before=capture)
check("no-input generator method", 1, expected, before=capture)
