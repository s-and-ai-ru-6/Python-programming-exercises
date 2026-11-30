import re
import subprocess
import sys
from pathlib import Path

# Paths
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MD_FILE = REPO_ROOT / "100+ Python challenging programming exercises for Python 3.md"
WORK_DIR = Path(__file__).resolve().parent

def extract_solution_code(md_path: Path) -> str:
    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Locate Question 15
    q15_match = re.search(r"### Question 15.*?(?=### Question 16)", content, re.DOTALL)
    if not q15_match:
        raise ValueError("Could not find Question 15 block in Markdown.")

    q15_text = q15_match.group(0)

    # Extract code fence inside Question 15
    code_match = re.search(r"```python\s*(.*?)\s*```", q15_text, re.DOTALL)
    if not code_match:
        raise ValueError("Could not extract Python code block from Question 15.")

    return code_match.group(1).strip()

def run_code_with_input(code: str, user_input: str) -> str:
    proc = subprocess.run(
        [sys.executable, "-c", code],
        input=user_input,
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Execution failed with stderr: {proc.stderr}")
    return proc.stdout.strip()

def main():
    print(f"Loading solution directly from {MD_FILE}...")
    code = extract_solution_code(MD_FILE)
    print("Extracted solution code:\n" + code)
    print("-" * 40)

    results = []

    # 1. Test published example: input '9' -> expected '11106'
    out_9 = run_code_with_input(code, "9")
    print(f"Test 1 (Published example '9'): output = {out_9!r}")
    assert out_9 == "11106", f"Expected '11106', got {out_9!r}"
    assert int(out_9) == 11106, f"Expected integer value 11106, got {int(out_9)}"
    results.append(("9", "11106", out_9, "PASS"))

    # 2. Test smallest supported boundary case: input '0' -> expected '0'
    out_0 = run_code_with_input(code, "0")
    print(f"Test 2 (Smallest boundary input '0'): output = {out_0!r}")
    assert out_0 == "0", f"Expected '0', got {out_0!r}"
    assert int(out_0) == 0, f"Expected integer value 0, got {int(out_0)}"
    results.append(("0", "0", out_0, "PASS"))

    # 3. Deliberate failure check: verify that a wrong expected result causes assertion failure
    try:
        deliberate_wrong = "99999"
        assert out_9 == deliberate_wrong, "Deliberate wrong result check failed as expected"
        print("ERROR: Deliberate failure check unexpectedly passed!")
        sys.exit(1)
    except AssertionError:
        print("Test 3 (Deliberate failure assertion): Correctly caught mismatch for deliberate wrong result.")

    # Save evidence file in work/R28-T042/
    evidence_file = WORK_DIR / "results.txt"
    with open(evidence_file, "w", encoding="utf-8") as f:
        f.write("Task: R28-T042\n")
        f.write(f"Python Version: {sys.version}\n")
        f.write("Extracted Solution Code:\n")
        f.write(code + "\n\n")
        f.write("Execution Results:\n")
        for inp, expected, actual, status in results:
            f.write(f"Input: {inp} | Expected: {expected} | Actual: {actual} | Status: {status}\n")
        f.write("\nDeliberate Wrong Result Test: PASSED (caught assertion mismatch)\n")

    print(f"\nAll assertions passed successfully! Evidence saved to {evidence_file}")

if __name__ == "__main__":
    main()
