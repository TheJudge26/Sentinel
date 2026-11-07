"""
Inspect tasks from data/tasks.jsonl.
Usage:
    python sentinel_cli.py task 0             # View the first task
    python sentinel_cli.py task --repo fastapi # View first fastapi task
    python sentinel_cli.py list               # List all available task IDs & repos
"""

import json
import sys
from pathlib import Path

# Fix Windows console UTF-8 encoding
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT = Path(__file__).resolve().parent.parent
TASKS_FILE = ROOT / "data" / "tasks.jsonl"
if not TASKS_FILE.exists():
    TASKS_FILE = ROOT / "tasks.jsonl"


def load_tasks():
    if not TASKS_FILE.exists():
        print(f"Error: {TASKS_FILE} not found! Please place tasks.jsonl in data/ or root.")
        sys.exit(1)
    tasks = []
    with open(TASKS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                tasks.append(json.loads(line))
    return tasks


def show_task(task):
    print("=" * 70)
    print(f"Instance ID:    {task.get('instance_id')}")
    print(f"Repository:     {task.get('repo')}")
    print(f"Base Commit:    {task.get('base_commit')}")
    print("=" * 70)
    print("\n[PROBLEM STATEMENT]")
    print(task.get("problem_statement", "").strip())
    
    if task.get("hints_text"):
        print("\n[HINTS]")
        print(task.get("hints_text").strip())

    print("\n" + "=" * 70)
    patch = task.get("patch", "")
    print(f"[REFERENCE PATCH] ({len(patch.splitlines())} lines)")
    print("\n".join(patch.splitlines()[:20]))
    if len(patch.splitlines()) > 20:
        print("... (truncated)")


def main():
    tasks = load_tasks()
    args = sys.argv[1:]

    if not args or args[0] == "--help":
        print(f"Loaded {len(tasks)} tasks.")
        print("Usage:")
        print("  python sentinel_cli.py task <index>         (e.g. python sentinel_cli.py task 0)")
        print("  python sentinel_cli.py list                 (Lists all task IDs and repos)")
        print("  python sentinel_cli.py task --repo <name>   (e.g. python sentinel_cli.py task --repo fastapi)")
        return

    if args[0] == "--list":
        print(f"Total tasks: {len(tasks)}\n")
        for i, t in enumerate(tasks):
            print(f"[{i:3d}] {t.get('instance_id', 'unknown'):<25} | {t.get('repo', 'unknown')}")
        return

    if args[0] == "--repo" and len(args) > 1:
        query = args[1].lower()
        matched = [t for t in tasks if query in t.get("repo", "").lower()]
        if not matched:
            print(f"No tasks found matching repo: {query}")
            return
        print(f"Found {len(matched)} matching tasks. Showing first match:\n")
        show_task(matched[0])
        return

    try:
        idx = int(args[0])
        if 0 <= idx < len(tasks):
            show_task(tasks[idx])
        else:
            print(f"Index out of range. Must be between 0 and {len(tasks) - 1}.")
    except ValueError:
        print("Invalid argument. Use an integer index or --list.")


if __name__ == "__main__":
    main()
