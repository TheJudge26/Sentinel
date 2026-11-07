"""
Instant AST & Syntax Linter.
Validates Python source files for syntax errors, indentation faults,
and unclosed brackets in milliseconds before running slow test suites.
"""

import ast
import py_compile
import subprocess
import sys
from pathlib import Path


def check_syntax(filepath: Path) -> tuple[bool, str]:
    if not filepath.exists():
        return False, f"File not found: {filepath}"

    if not filepath.suffix == ".py":
        return True, "Skipped (non-Python file)"

    # 1. AST Parse Check
    try:
        source = filepath.read_text(encoding="utf-8")
        ast.parse(source, filename=str(filepath))
    except SyntaxError as e:
        return False, f"SyntaxError at line {e.lineno}, col {e.offset}: {e.msg}\n  Line: {e.text.strip() if e.text else ''}"
    except Exception as e:
        return False, f"AST Parse Error: {e}"

    # 2. Bytecode Compilation Check
    try:
        py_compile.compile(str(filepath), doraise=True)
    except py_compile.PyCompileError as e:
        return False, f"Compile Error: {e}"

    return True, "OK"


def lint_modified_files():
    print("=" * 65)
    print("GemmaDev-Sentinel Fast AST & Syntax Linter")
    print("=" * 65)

    # Get modified files from git diff
    try:
        res = subprocess.run(["git", "diff", "--name-only", "HEAD"], capture_output=True, text=True)
        files = [f.strip() for f in res.stdout.splitlines() if f.strip().endswith(".py")]
    except Exception:
        files = []

    if not files:
        print("[INFO] No uncommitted Python files found in git diff.")
        sys.exit(0)

    all_passed = True
    for f in files:
        p = Path(f)
        passed, msg = check_syntax(p)
        if passed:
            print(f"  [PASS] {f}: Syntax valid.")
        else:
            print(f"  [FAIL] {f}:\n    -> {msg}")
            all_passed = False

    print("=" * 65)
    if not all_passed:
        print("[VERDICT: REJECTED] Syntax errors detected! Fix them before running tests.")
        sys.exit(1)

    print("[VERDICT: PASSED] All modified files are syntactically valid!")
    sys.exit(0)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        target = Path(sys.argv[1])
        ok, message = check_syntax(target)
        if ok:
            print(f"[PASS] {target}: Syntax valid.")
            sys.exit(0)
        else:
            print(f"[FAIL] {target}:\n  -> {message}")
            sys.exit(1)
    else:
        lint_modified_files()
