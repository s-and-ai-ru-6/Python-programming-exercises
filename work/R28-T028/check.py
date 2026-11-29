from pathlib import Path
import re
import subprocess
import sys


article = Path(__file__).resolve().parents[2] / '100+ Python challenging programming exercises for Python 3.md'
source = article.read_text(encoding="utf-8")
section = re.search(r"^### Question 61\s*\n(.*?)(?=^### Question \d+|\Z)",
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

check("published Unicode literal", 0, "hello world!\n",
      after="assert type(unicodeString) is str\n")
check("empty Unicode literal", 1, "\n", after="assert type(empty) is str\n")
