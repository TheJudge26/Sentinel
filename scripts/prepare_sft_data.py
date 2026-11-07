"""
GemmaDev-Sentinel SFT Data Generator.
Transforms benchmark tasks from data/tasks.jsonl into instruction-tuning conversation
trajectories formatted for Gemma 4 SFT / LoRA training.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS_FILE = ROOT / "data" / "tasks.jsonl"
if not TASKS_FILE.exists():
    TASKS_FILE = ROOT / "tasks.jsonl"

DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_FILE = DATA_DIR / "sft_dataset.jsonl"


def build_system_message() -> str:
    return (
        "You are GemmaDev-Sentinel, an autonomous software engineering agent. "
        "Your task is to analyze repository issues, isolate affected files, "
        "and generate clean, minimal unified git patches that resolve the problem without regressions."
    )


def extract_files_from_patch(patch_str: str) -> list[str]:
    files = []
    for line in patch_str.splitlines():
        if line.startswith("--- a/") or line.startswith("+++ b/"):
            fn = line[6:].strip()
            if fn not in files and fn != "/dev/null":
                files.append(fn)
    return files


def format_task_trajectory(task: dict) -> dict:
    repo = task.get("repo", "unknown")
    problem = task.get("problem_statement", "").strip()
    patch = task.get("patch", "").strip()
    target_files = extract_files_from_patch(patch)

    user_prompt = f"""Repository: {repo}

Problem Statement:
{problem}

Target files requiring modification:
{', '.join(target_files) if target_files else 'Locate target files.'}

Generate the exact unified git diff patch resolving this issue.
"""

    assistant_response = f"""### Analysis
The reported issue was investigated. The root cause was isolated to `{', '.join(target_files)}`.
A surgical modification resolves the failure condition while ensuring compatibility.

### Unified Patch
```diff
{patch}
```
"""

    return {
        "instance_id": task.get("instance_id"),
        "messages": [
            {"role": "system", "content": build_system_message()},
            {"role": "user", "content": user_prompt},
            {"role": "assistant", "content": assistant_response},
        ],
    }


def main():
    if not TASKS_FILE.exists():
        print(f"[ERROR] {TASKS_FILE} not found!")
        return

    count = 0
    with open(TASKS_FILE, "r", encoding="utf-8") as f_in, open(
        OUTPUT_FILE, "w", encoding="utf-8"
    ) as f_out:
        for line in f_in:
            if line.strip():
                task = json.loads(line)
                trajectory = format_task_trajectory(task)
                f_out.write(json.dumps(trajectory) + "\n")
                count += 1

    print("=" * 60)
    print(f"[SUCCESS] Converted {count} tasks into SFT trajectories!")
    print(f"Output File: {OUTPUT_FILE} ({OUTPUT_FILE.stat().st_size / 1024:.1f} KB)")
    print("=" * 60)


if __name__ == "__main__":
    main()
