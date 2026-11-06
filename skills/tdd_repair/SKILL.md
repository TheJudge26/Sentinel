---
name: tdd_repair
description: Test-Driven Program Repair procedure for SWE-bench tasks. Guarantees bug reproduction, surgical patching, and zero test regression.
---

# Test-Driven Program Repair (TDD-Repair)

Follow this precise protocol when resolving software engineering issues in an unknown codebase.

## Step 1: Traceback Extraction & Target Isolation
1. Search the issue description for:
   - Module import paths (e.g. `fastapi.routing`, `requests.models`)
   - Function or class names (e.g. `prepare_release`, `parse_args`)
   - Error types (e.g. `KeyError`, `ValueError`, `TypeError`)
2. Call `search_similar_code(query="<symbol_name>")` to identify the candidate source files.
3. Call `get_code_neighbors(node="<dotted_symbol_path>")` to inspect the caller-callee hierarchy.
4. Read the target function using `read_file(filepath="...", start_line=..., end_line=...)`. Never read entire files.

## Step 2: Reproduction Script Synthesis
1. Write a minimal, isolated reproduction script at `/workspace/reproduce_issue.py` using `write_file`.
2. The script must:
   - Import the isolated function or class directly.
   - Invoke the function with the problematic inputs reported in the issue.
   - Assert expected behavior or catch expected exceptions.
3. Run the reproduction test:
   `run_command(command="python3 reproduce_issue.py")`
4. **Gate Check:**
   - If the script **fails** (exit code != 0 or AssertionError): Bug confirmed! Move to Step 3.
   - If the script **passes** (exit code 0): The test is invalid. Rewrite it until it faithfully triggers the bug.

## Step 3: Surgical Source Modification
1. Identify the exact lines to modify.
2. Call `edit_file` with:
   - `filepath`: The path to the source file under `/workspace`.
   - `old_string`: The exact original code snippet (preserve whitespace and indentation).
   - `new_string`: The minimal replacement implementing the fix.
3. Avoid formatting changes, refactoring, or renaming unrelated variables.

## Step 4: Verification & Teardown
1. Re-run `python3 reproduce_issue.py`.
   - If it exits with 0: The fix works!
   - If it fails: Inspect the traceback and make another targeted `edit_file` call (maximum 3 attempts).
2. **Mandatory Teardown:**
   Delete the reproduction script so it does NOT appear in the final git patch:
   `run_command(command="rm -f reproduce_issue.py")`
3. **Targeted Regression Check:**
   Run the repository's existing test file for that module:
   `run_command(command="pytest tests/test_<module>.py -k <test_name>")`
4. Call `submit_patch()`.