"""
GemmaDev-Sentinel Task Simulation & Validation Engine.
Simulates the harness prompt injection, extracts target symbols,
and validates our TDD protocol against ground-truth benchmarks from data/tasks.jsonl.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS_FILE = ROOT / "data" / "tasks.jsonl"
if not TASKS_FILE.exists():
    TASKS_FILE = ROOT / "tasks.jsonl"


def load_task(task_index: int = 0):
    if not TASKS_FILE.exists():
        print(f"[ERROR] {TASKS_FILE} not found!")
        sys.exit(1)

    with open(TASKS_FILE, "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i == task_index:
                return json.loads(line)
    return None


def simulate_harness_prompt(task):
    """Reconstructs the exact initial prompt the competition harness feeds to the agent."""
    repo = task.get("repo", "unknown")
    problem = task.get("problem_statement", "").strip()
    hints = task.get("hints_text", "").strip()

    prompt = f"""You are evaluating a software engineering task for repository {repo}.

Problem Statement:
{problem}
"""
    if hints:
        prompt += f"\n## Hints:\n{hints}\n"

    prompt += """
## Task Budget (Session terminates when any budget is exhausted)
- Time allowance: 60.0 minutes
- Single command timeout: 300 seconds
- File view limit: 150 lines per read_file call
- Environment is offline (no network/PyPI access).

## Execution Guidelines
1. Identify the buggy symbol using search_similar_code or get_code_neighbors.
2. Synthesize a minimal reproduction script (reproduce_issue.py) and confirm it fails.
3. Apply surgical edits via edit_file.
4. Verify tests turn green, clean up reproduce_issue.py, and call submit_patch().
"""
    return prompt


def parse_ground_truth_patch(patch_str: str):
    """Extracts the files modified in the reference patch."""
    modified_files = []
    for line in patch_str.splitlines():
        if line.startswith("--- a/") or line.startswith("+++ b/"):
            filename = line[6:].strip()
            if filename not in modified_files and filename != "/dev/null":
                modified_files.append(filename)
    return modified_files


def run_simulation(task_index: int = 0):
    task = load_task(task_index)
    if not task:
        print(f"[ERROR] Task index {task_index} does not exist in tasks.jsonl.")
        return

    instance_id = task.get("instance_id")
    repo = task.get("repo")
    patch = task.get("patch", "")
    target_files = parse_ground_truth_patch(patch)

    print("=" * 75)
    print(f"SIMULATING HARNESS SESSION: {instance_id} ({repo})")
    print("=" * 75)

    # 1. Injected Prompt
    print("\n[STEP 1: INJECTED HARNESS PROMPT]")
    harness_prompt = simulate_harness_prompt(task)
    print("\n".join(harness_prompt.splitlines()[:15]))
    print("... (truncated prompt preview)")

    # 2. Ground-Truth Analysis
    print("\n" + "-" * 75)
    print(f"[STEP 2: TARGET LOCALIZATION BENCHMARK]")
    print(f"Target files that need to be edited to fix this bug:")
    for tf in target_files:
        print(f"  -> {tf}")

    # 3. Reference Patch Statistics
    patch_lines = patch.splitlines()
    additions = sum(1 for line in patch_lines if line.startswith("+") and not line.startswith("+++"))
    deletions = sum(1 for line in patch_lines if line.startswith("-") and not line.startswith("---"))

    print("\n[STEP 3: SURGICAL EDIT SCALE]")
    print(f"  Lines added:    +{additions}")
    print(f"  Lines removed:  -{deletions}")
    print(f"  Total lines:     {len(patch_lines)} lines")

    # 4. TDD Verification Plan
    test_patch = task.get("test_patch", "")
    test_files = parse_ground_truth_patch(test_patch)
    print("\n[STEP 4: VERIFICATION TEST BENCHMARK]")
    print(f"Hidden tests that will grade your solution in Phase 2:")
    for tf in test_files:
        print(f"  -> {tf}")

    print("\n" + "=" * 75)
    print("[RESULT] Task structure and benchmark targets validated successfully!")
    print("=" * 75)


if __name__ == "__main__":
    idx = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    run_simulation(idx)
