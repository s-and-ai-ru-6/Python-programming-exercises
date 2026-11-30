import ast
import re
import subprocess
import sys
from pathlib import Path

# Paths
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MD_FILE = REPO_ROOT / "100+ Python challenging programming exercises for Python 3.md"
WORK_DIR = Path(__file__).resolve().parent

def extract_question93_code_blocks(md_path: Path):
    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    q93_match = re.search(r"### Question 93.*?(?=### Question 94)", content, re.DOTALL)
    if not q93_match:
        raise ValueError("Could not find Question 93 block in Markdown.")

    q93_text = q93_match.group(0)
    code_blocks = re.findall(r"```python\s*(.*?)\s*```", q93_text, re.DOTALL)
    if len(code_blocks) < 2:
        raise ValueError(f"Expected at least 2 Python code blocks in Question 93, found {len(code_blocks)}")

    solution_code = code_blocks[0].strip()
    smallest_code = code_blocks[1].strip()
    return solution_code, smallest_code

def run_code_string(code_str: str) -> str:
    proc = subprocess.run(
        [sys.executable, "-c", code_str],
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Execution failed with stderr: {proc.stderr}")
    return proc.stdout.strip()

def main():
    print(f"Loading Question 93 from {MD_FILE}...")
    solution_code, smallest_code = extract_question93_code_blocks(MD_FILE)
    print("--- Published Solution Code ---")
    print(solution_code)
    print("--- Smallest Supported Input Code ---")
    print(smallest_code)
    print("-------------------------------")

    # 1. Execute Published Solution
    out_solution = run_code_string(solution_code)
    print(f"Published Solution output: {out_solution}")
    res_solution = ast.literal_eval(out_solution)

    assert isinstance(res_solution, list), f"Expected list, got {type(res_solution)}"
    assert res_solution == [35], f"Expected [35], got {res_solution}"
    assert len(res_solution) == 1, f"Expected 1 element, got {len(res_solution)}"
    print("Test 1 (Published Solution): Exact output representation [35] verified.")

    # 2. Execute Smallest Supported Input (empty sets)
    out_smallest = run_code_string(smallest_code)
    print(f"Smallest Supported Input output: {out_smallest}")
    res_smallest = ast.literal_eval(out_smallest)

    assert isinstance(res_smallest, list), f"Expected list, got {type(res_smallest)}"
    assert res_smallest == [], f"Expected empty list [], got {res_smallest}"
    print("Test 2 (Smallest Boundary Input): Empty list [] verified.")

    # 3. Mutant Regression Protection Test
    # One-operation mutant: replace '&=' (intersection) with '|=' (union)
    mutant_code = solution_code.replace("&=", "|=")
    assert mutant_code != solution_code, "Failed to create mutant"
    print("--- Created Temporary One-Operation Mutant (&= replaced with |=) ---")
    print(mutant_code)

    out_mutant = run_code_string(mutant_code)
    res_mutant = ast.literal_eval(out_mutant)
    print(f"Mutant output: {out_mutant}")

    # The test must distinguish the correct example from the mutant:
    # Correct is [35] (length 1), mutant is union containing 11 elements
    assert res_mutant != res_solution, "Mutant unexpectedly produced same result as correct code!"
    assert len(res_mutant) == 11, f"Expected mutant union size 11, got {len(res_mutant)}"
    print("Test 3 (Mutant Discrimination): Correctly distinguished mutant (length 11) from valid solution (length 1).")

    # 4. Deliberate failure assertion test
    try:
        assert res_solution == [999], "Deliberate failure check failed as expected"
        print("ERROR: Deliberate failure check unexpectedly passed!")
        sys.exit(1)
    except AssertionError:
        print("Test 4 (Deliberate failure assertion): Correctly caught assertion mismatch.")

    # Save evidence file in work/R28-T040/
    evidence_file = WORK_DIR / "results.txt"
    with open(evidence_file, "w", encoding="utf-8") as f:
        f.write("Task: R28-T040\n")
        f.write(f"Python Version: {sys.version}\n\n")
        f.write("Published Solution Code:\n" + solution_code + "\n\n")
        f.write(f"Published Solution Output: {out_solution}\n")
        f.write("Smallest Supported Input Code:\n" + smallest_code + "\n\n")
        f.write(f"Smallest Supported Input Output: {out_smallest}\n\n")
        f.write("One-Operation Mutant Analysis:\n")
        f.write(" - Mutant Operation: replaced '&=' with '|=' (set intersection to set union)\n")
        f.write(f" - Mutant Output: {out_mutant}\n")
        f.write(f" - Distinction: Correct solution has 1 element ([35]), mutant has 11 elements\n")
        f.write(" - Mutant Caught and Rejected: PASS\n\n")
        f.write("Assertion Results: ALL PASSED\n")
        f.write("Deliberate Wrong Result Test: PASSED (caught assertion mismatch)\n")

    print(f"\nAll assertions passed successfully! Evidence saved to {evidence_file}")

if __name__ == "__main__":
    main()
