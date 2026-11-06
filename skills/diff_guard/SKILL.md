---
name: diff_guard
description: Deterministic Git diff sanitizer that automatically reverts accidental test modifications, purges temporary reproduction files, and validates non-empty patch size.
---

# Pre-Submission Diff Guard Skill

Always run this skill immediately before calling `submit_patch()`.

## Procedure
Run the guard via `run_command`:
```bash
python3 skills/diff_guard/guard.py
```

## Behavior
- **Auto-Purge:** Automatically deletes `reproduce_issue.py` and other temporary scripts so they never appear in the final git patch.
- **Auto-Revert:** Automatically reverts any accidental modifications to `tests/` files, protecting you from automatic disqualification.
- **Exit Code:**
  - Exits with `0` (Success) when the diff is clean and non-empty.
  - Exits with `1` (Failure) if no source files were modified.

## Next Action
Once `guard.py` prints `[VERDICT: PASSED]`, call `submit_patch()` immediately!
