import re
import subprocess
import sys
from pathlib import Path

# Paths
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MD_FILE = REPO_ROOT / "100+ Python challenging programming exercises for Python 3.md"
WORK_DIR = Path(__file__).resolve().parent

def extract_question1_blocks(md_path: Path):
    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Locate Question 1
    q1_match = re.search(r"### Question 1.*?(?=### Question 2)", content, re.DOTALL)
    if not q1_match:
        raise ValueError("Could not find Question 1 block in Markdown.")

    q1_text = q1_match.group(0)

    # Extract all python code blocks in Question 1
    code_blocks = re.findall(r"```python\s*(.*?)\s*```", q1_text, re.DOTALL)
    if len(code_blocks) < 2:
        raise ValueError(f"Expected at least 2 Python code blocks in Question 1, found {len(code_blocks)}")

    source_code = code_blocks[0].strip()
    alt_code = code_blocks[1].strip()
    return source_code, alt_code

def run_code(code: str) -> str:
    proc = subprocess.run(
        [sys.executable, "-c", code],
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Execution failed with stderr: {proc.stderr}")
    return proc.stdout.strip()

def main():
    print(f"Extracting Question 1 code blocks directly from {MD_FILE}...")
    source_code, alt_code = extract_question1_blocks(MD_FILE)
    print("--- Source Code (Method 1) ---")
    print(source_code)
    print("--- Alternative Code (Method 2) ---")
    print(alt_code)
    print("-------------------------------")

    # Execute Source Code
    out_source = run_code(source_code)
    print(f"Source output length in chars: {len(out_source)}")

    # Execute Alternative Code
    out_alt = run_code(alt_code)
    print(f"Alternative output length in chars: {len(out_alt)}")

    # 1. Assert identical output representation
    assert out_source == out_alt, "Source and alternative outputs do not match!"
    print("Assertion 1 Passed: Both methods produce identical formatted output representation.")

    # 2. Assert properties of the fixture output (comma-separated integers)
    items = out_source.split(",")
    assert len(items) == 138, f"Expected 138 numbers, got {len(items)}"
    assert items[0] == "2002", f"Expected first element 2002, got {items[0]}"
    assert items[-1] == "3199", f"Expected last element 3199, got {items[-1]}"

    for s in items:
        val = int(s)
        assert 2000 <= val <= 3200, f"Value {val} out of range [2000, 3200]"
        assert val % 7 == 0, f"Value {val} not divisible by 7"
        assert val % 5 != 0, f"Value {val} is divisible by 5"

    print("Assertion 2 Passed: Output satisfies all problem constraints (divisible by 7, not by 5, in range [2000, 3200]).")

    # 3. Deliberate wrong result check: verify that mismatch causes assertion failure
    try:
        deliberate_wrong = "deliberate_wrong_result"
        assert out_source == deliberate_wrong, "Deliberate wrong result check failed as expected"
        print("ERROR: Deliberate failure check unexpectedly passed!")
        sys.exit(1)
    except AssertionError:
        print("Assertion 3 Passed: Correctly caught assertion failure on deliberate wrong result.")

    # Save evidence file in work/R28-T043/
    evidence_file = WORK_DIR / "results.txt"
    with open(evidence_file, "w", encoding="utf-8") as f:
        f.write("Task: R28-T043\n")
        f.write(f"Python Version: {sys.version}\n\n")
        f.write("Source Code (Method 1: Loop + List accumulator):\n")
        f.write(source_code + "\n\n")
        f.write("Alternative Code (Method 2: Generator expression):\n")
        f.write(alt_code + "\n\n")
        f.write("Comparison Results:\n")
        f.write(f"- Output representation match: PASS (exact identical string)\n")
        f.write(f"- Total matching numbers found: {len(items)}\n")
        f.write(f"- First number: {items[0]}\n")
        f.write(f"- Last number: {items[-1]}\n")
        f.write(f"- Divisibility constraints verified: PASS\n")
        f.write(f"- Deliberate failure test: PASS (caught assertion mismatch)\n")

    print(f"\nAll assertions passed successfully! Evidence saved to {evidence_file}")

if __name__ == "__main__":
    main()
