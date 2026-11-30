import ast
import random
import re
import subprocess
import sys
from pathlib import Path

# Paths
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MD_FILE = REPO_ROOT / "100+ Python challenging programming exercises for Python 3.md"
WORK_DIR = Path(__file__).resolve().parent

def extract_question78_code_blocks(md_path: Path):
    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    q78_match = re.search(r"### Question 78.*?(?=### Question 79)", content, re.DOTALL)
    if not q78_match:
        raise ValueError("Could not find Question 78 block in Markdown.")

    q78_text = q78_match.group(0)
    code_blocks = re.findall(r"```python\s*(.*?)\s*```", q78_text, re.DOTALL)
    if len(code_blocks) < 2:
        raise ValueError(f"Expected at least 2 Python code blocks in Question 78, found {len(code_blocks)}")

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

def check_invariant(sample_list, expected_k, population_range):
    # Invariant 1: Type is list
    assert isinstance(sample_list, list), f"Expected list type, got {type(sample_list)}"
    # Invariant 2: Length equals sample size k
    assert len(sample_list) == expected_k, f"Expected length {expected_k}, got {len(sample_list)}"
    # Invariant 3: Elements are unique (sampled without replacement)
    assert len(set(sample_list)) == expected_k, f"Duplicate elements detected: {sample_list}"
    # Invariant 4: Bounded domain - all elements are within the population range
    for x in sample_list:
        assert x in population_range, f"Element {x} outside domain {population_range}"

def main():
    print(f"Loading Question 78 from {MD_FILE}...")
    solution_code, smallest_code = extract_question78_code_blocks(MD_FILE)
    print("--- Published Solution Code ---")
    print(solution_code)
    print("--- Smallest Supported Input Code ---")
    print(smallest_code)
    print("-------------------------------")

    # 1. Execute Published Solution (k = 5)
    out_solution = run_code_string(solution_code)
    print(f"Published Solution output: {out_solution}")
    res_solution = ast.literal_eval(out_solution)
    check_invariant(res_solution, 5, range(100))
    print("Test 1 (Published Solution k=5): Invariant verified successfully.")

    # 2. Execute Smallest Supported Input (k = 0)
    out_smallest = run_code_string(smallest_code)
    print(f"Smallest Input output: {out_smallest}")
    res_smallest = ast.literal_eval(out_smallest)
    check_invariant(res_smallest, 0, range(100))
    assert res_smallest == [], f"Expected empty list [], got {res_smallest}"
    print("Test 2 (Smallest Boundary Input k=0): Invariant verified successfully.")

    # 3. Test Bounded Variations (k = 1, 2, 10, 50, 100)
    variations = [1, 2, 10, 50, 100]
    variation_results = []
    for k in variations:
        var_code = f"import random\nprint(random.sample(range(100), {k}))"
        out_var = run_code_string(var_code)
        res_var = ast.literal_eval(out_var)
        check_invariant(res_var, k, range(100))
        variation_results.append((k, len(res_var), res_var[:3] if k > 3 else res_var))
        print(f"Variation k={k}: Invariant verified (sample sample: {res_var[:3]}...).")

    # 4. Deliberate failure check: verify that invariant failure triggers AssertionError
    try:
        # Deliberately violate uniqueness / length invariant
        check_invariant([1, 1, 2], 3, range(100))
        print("ERROR: Deliberate failure check unexpectedly passed!")
        sys.exit(1)
    except AssertionError:
        print("Test 4 (Deliberate failure assertion): Correctly caught invalid invariant state.")

    # Save evidence file
    evidence_file = WORK_DIR / "results.txt"
    with open(evidence_file, "w", encoding="utf-8") as f:
        f.write("Task: R28-T044\n")
        f.write(f"Python Version: {sys.version}\n\n")
        f.write("Published Solution Code:\n" + solution_code + "\n\n")
        f.write(f"Published Solution Output (k=5): {out_solution}\n")
        f.write("Smallest Supported Input Code (k=0):\n" + smallest_code + "\n\n")
        f.write(f"Smallest Supported Input Output: {out_smallest}\n\n")
        f.write("Tested Bounded Variations on domain range(100):\n")
        for k, length, sample in variation_results:
            f.write(f" - k={k}: length={length}, unique={length}, sample={sample}\n")
        f.write("\nInvariant Assertions (Type, Length, Uniqueness, Domain): ALL PASSED\n")
        f.write("Deliberate Wrong Result Test: PASSED (caught assertion mismatch)\n")

    print(f"\nAll assertions passed successfully! Evidence saved to {evidence_file}")

if __name__ == "__main__":
    main()
