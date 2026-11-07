---
name: syntax_linter
description: Instant AST and bytecode syntax validator that detects syntax errors and indentation breaks in milliseconds without running slow test suites.
---

# Fast AST Syntax Linter Skill

Run this skill immediately after every `edit_file` call to confirm that your code modification is syntactically sound.

## When to Use
- Right after applying a patch with `edit_file`.
- Before executing slow `pytest` test runs.
- If a test run fails with ambiguous import or module errors.

## Execution
To check all uncommitted modified files in git:
```bash
python3 skills/syntax_linter/linter.py
```

To check a specific file:
```bash
python3 skills/syntax_linter/linter.py <relative_file_path>
```

## Output
- `[PASS]`: Syntax and bytecode compilation succeeded. Proceed to testing.
- `[FAIL]`: Displays exact line number and column where syntax or indentation broke. Use `edit_file` to fix immediately.
