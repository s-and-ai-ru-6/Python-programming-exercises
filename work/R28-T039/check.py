import ast
import random
import re
import subprocess
import sys
import time
from pathlib import Path

# Paths
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MD_FILE = REPO_ROOT / "100+ Python challenging programming exercises for Python 3.md"
WORK_DIR = Path(__file__).resolve().parent

def extract_question80_code_blocks(md_path: Path):
    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    q80_match = re.search(r"### Question 80.*?(?=### Question 81)", content, re.DOTALL)
    if not q80_match:
        raise ValueError("Could not find Question 80 block in Markdown.")

    q80_text = q80_match.group(0)
    code_blocks = re.findall(r"```python\s*(.*?)\s*```", q80_text, re.DOTALL)
    if len(code_blocks) < 2:
        raise ValueError(f"Expected at least 2 Python code blocks in Question 80, found {len(code_blocks)}")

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
    print(f"Loading Question 80 from {MD_FILE}...")
    solution_code, smallest_code = extract_question80_code_blocks(MD_FILE)
    print("--- Published Solution Code ---")
    print(solution_code)
    print("--- Smallest Supported Input Code ---")
    print(smallest_code)
    print("-------------------------------")

    # 1. Execute Published Solution (k = 5)
    out_solution = run_code_string(solution_code)
    print(f"Published Solution output: {out_solution}")
    res_solution = ast.literal_eval(out_solution)

    assert isinstance(res_solution, list), f"Expected list, got {type(res_solution)}"
    assert len(res_solution) == 5, f"Expected 5 elements, got {len(res_solution)}"
    assert len(set(res_solution)) == 5, f"Elements not unique: {res_solution}"
    for x in res_solution:
        assert 1 <= x <= 1000, f"Value {x} out of range [1, 1000]"
        assert x % 5 == 0 and x % 7 == 0, f"Value {x} not divisible by both 5 and 7"
    print("Test 1 (Published Solution k=5): Type, length, uniqueness, and divisibility assertions passed.")

    # 2. Execute Smallest Supported Input (k = 0)
    out_smallest = run_code_string(smallest_code)
    print(f"Smallest Supported Input output: {out_smallest}")
    res_smallest = ast.literal_eval(out_smallest)

    assert isinstance(res_smallest, list), f"Expected list, got {type(res_smallest)}"
    assert res_smallest == [], f"Expected empty list [], got {res_smallest}"
    print("Test 2 (Smallest Supported Input k=0): Output is empty list [] as expected.")

    # 3. Resource & Copy/View Behavior Experiment
    # Verify population size and memory allocation
    pop = [i for i in range(1, 1001) if i % 5 == 0 and i % 7 == 0]
    assert len(pop) == 28, f"Expected exactly 28 multiples of 35 in 1..1000, got {len(pop)}"
    pop_mem_bytes = sys.getsizeof(pop)

    # Test copy vs. view behavior:
    sample_res = random.sample(pop, 5)
    assert sample_res is not pop, "random.sample should return a new list, not the same reference"
    # Mutating sample_res does not affect pop
    sample_res.append(99999)
    assert 99999 not in pop, "Mutation of sample leaked to population (not independent copy)"

    # Execution timing measurement across 100 runs
    t0 = time.perf_counter()
    for _ in range(100):
        _ = random.sample([i for i in range(1, 1001) if i % 5 == 0 and i % 7 == 0], 5)
    t_total = time.perf_counter() - t0
    avg_us = (t_total / 100) * 1e6

    print(f"Test 3 (Resource & Copy/View Analysis):")
    print(f" - Population length: {len(pop)}")
    print(f" - List allocation memory: {pop_mem_bytes} bytes")
    print(f" - Copy independence: PASSED (mutation on sample does not affect population)")
    print(f" - Average runtime per invocation: {avg_us:.2f} microseconds")

    # 4. Deliberate failure check: verify that mismatch triggers assertion failure
    try:
        assert len(res_solution) == 999, "Deliberate failure check failed as expected"
        print("ERROR: Deliberate failure check unexpectedly passed!")
        sys.exit(1)
    except AssertionError:
        print("Test 4 (Deliberate failure assertion): Correctly caught invalid length assertion.")

    # Save evidence file
    evidence_file = WORK_DIR / "results.txt"
    with open(evidence_file, "w", encoding="utf-8") as f:
        f.write("Task: R28-T039\n")
        f.write(f"Python Version: {sys.version}\n\n")
        f.write("Published Solution Code:\n" + solution_code + "\n\n")
        f.write(f"Published Solution Output (k=5): {out_solution}\n")
        f.write("Smallest Supported Input Code (k=0):\n" + smallest_code + "\n\n")
        f.write(f"Smallest Supported Input Output: {out_smallest}\n\n")
        f.write("Resource Behavior Observations:\n")
        f.write(f" - Population: 28 integers divisible by 35 in range [1, 1000]\n")
        f.write(f" - Heap Memory (List Object): {pop_mem_bytes} bytes\n")
        f.write(f" - Copy vs. View: Independent list copy returned (is-check is False; mutations isolated)\n")
        f.write(f" - Average Execution Time: {avg_us:.2f} microseconds\n\n")
        f.write("Assertion Results: ALL PASSED\n")
        f.write("Deliberate Wrong Result Test: PASSED (caught assertion mismatch)\n")

    print(f"\nAll assertions passed successfully! Evidence saved to {evidence_file}")

if __name__ == "__main__":
    main()
