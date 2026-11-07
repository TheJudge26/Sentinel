"""
GemmaDev-Sentinel Unified Command-Line Interface.
Unified control center for verification, benchmark inspection, task simulation,
SFT data preparation, syntax linting, and GitHub bot execution.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS_DIR = ROOT / "scripts"
INTEGRATIONS_DIR = ROOT / "integrations"


def print_banner():
    print("=" * 70)
    print("  GemmaDev-Sentinel: Unified Developer Agent CLI")
    print("  Google DeepMind Gemma 4 SWE-bench Architecture")
    print("=" * 70)


def print_help():
    print_banner()
    print("""
Available Commands:
  pack              Validate agent tree and build submission.zip for Kaggle
  task <id>         Inspect problem statement & ground-truth for task <id>
  list              List all 129 available benchmark tasks in tasks.jsonl
  sim <id>          Simulate full harness prompt injection for task <id>
  grade <id>        Grade reference or candidate patch against test_patch
  lint [file]       Run instant AST & syntax linter on modified files or [file]
  sft               Generate LoRA instruction dataset (data/sft_dataset.jsonl)
  bot <repo> <id>   Run the autonomous GitHub bot on <repo> Issue #<id>

Examples:
  python sentinel_cli.py pack
  python sentinel_cli.py task 0
  python sentinel_cli.py grade 0
  python sentinel_cli.py lint
  python sentinel_cli.py bot TheJudge26/Sentinel 1
""")


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ["-h", "--help"]:
        print_help()
        sys.exit(0)

    cmd = sys.argv[1].lower()

    if cmd == "pack":
        subprocess.run([sys.executable, str(SCRIPTS_DIR / "pack_and_verify.py")])

    elif cmd == "task":
        idx = sys.argv[2] if len(sys.argv) > 2 else "0"
        subprocess.run([sys.executable, str(SCRIPTS_DIR / "inspect_task.py"), idx])

    elif cmd == "list":
        subprocess.run([sys.executable, str(SCRIPTS_DIR / "inspect_task.py"), "--list"])

    elif cmd == "sim":
        idx = sys.argv[2] if len(sys.argv) > 2 else "0"
        subprocess.run([sys.executable, str(SCRIPTS_DIR / "simulate_agent.py"), idx])

    elif cmd == "grade":
        args = [sys.executable, str(SCRIPTS_DIR / "grade_patch.py")] + sys.argv[2:]
        subprocess.run(args)

    elif cmd == "lint":
        args = [sys.executable, str(ROOT / "skills" / "syntax_linter" / "linter.py")] + sys.argv[2:]
        subprocess.run(args)

    elif cmd == "sft":
        subprocess.run([sys.executable, str(SCRIPTS_DIR / "prepare_sft_data.py")])

    elif cmd == "bot":
        if len(sys.argv) < 4:
            print("[ERROR] Usage: python sentinel_cli.py bot <owner/repo> <issue_number>")
            sys.exit(1)
        args = [sys.executable, str(INTEGRATIONS_DIR / "github_bot.py")] + sys.argv[2:]
        subprocess.run(args)

    else:
        print(f"[ERROR] Unknown command: {cmd}")
        print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
