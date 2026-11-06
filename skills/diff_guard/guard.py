"""
Pre-Submission Diff Guard and Sanitizer.
Deterministically audits and sanitizes uncommitted git changes before submit_patch().
Reverts forbidden test file modifications and cleans up temporary reproduction scripts.
"""

import subprocess
import sys
from pathlib import Path


def run_git(cmd: list[str]) -> str:
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.stdout.strip()


def sanitize_diff():
    print("=" * 65)
    print("GemmaDev-Sentinel Pre-Submission Diff Guard")
    print("=" * 65)

    # 1. Clean up known temporary reproduction files
    temp_files = [
        "reproduce_issue.py",
        "reproduce.py",
        "repro.py",
        "temp_test.py",
        "test_patch.py",
    ]
    cleaned_temp = []
    for tf in temp_files:
        p = Path(tf)
        if p.exists():
            p.unlink()
            cleaned_temp.append(tf)

    if cleaned_temp:
        print(f"  [CLEANUP] Removed temporary reproduction files: {cleaned_temp}")

    # 2. Check for modified test files and auto-revert them
    diff_files = run_git(["git", "diff", "--name-only", "HEAD"]).splitlines()
    reverted_tests = []
    for f in diff_files:
        f_clean = f.strip().replace("\\", "/")
        # If the file is under tests/ or ends in test.py / _test.py
        if (
            f_clean.startswith("tests/")
            or f_clean.startswith("test/")
            or f_clean.endswith("_test.py")
            or f_clean.endswith("test.py")
        ):
            # Auto-revert to protect against disqualification
            subprocess.run(["git", "checkout", "--", f], capture_output=True)
            reverted_tests.append(f)

    if reverted_tests:
        print(f"  [GUARD ACTIVATED] Reverted forbidden test modifications: {reverted_tests}")

    # 3. Final Diff Audit
    remaining_files = run_git(["git", "diff", "--name-only", "HEAD"]).splitlines()
    raw_diff = run_git(["git", "diff", "HEAD"])
    diff_size = len(raw_diff.encode("utf-8"))

    print("\n[DIFF AUDIT REPORT]")
    print(f"  Modified Source Files: {len(remaining_files)}")
    for rf in remaining_files:
        print(f"    -> {rf}")
    print(f"  Total Patch Size:      {diff_size} bytes")

    if not remaining_files or diff_size == 0:
        print("\n[FAILED] Diff is EMPTY! You must implement source changes before submitting.")
        sys.exit(1)

    print("\n[VERDICT: PASSED] Diff is clean, sanitized, and safe for submit_patch().")
    print("=" * 65)
    sys.exit(0)


if __name__ == "__main__":
    sanitize_diff()