---
name: code_skeletonizer
description: Compresses multi-thousand-line Python source files into a structural outline with function signatures, docstrings, and line ranges.
---

# Code Skeletonizer Skill

Use this skill whenever a target Python file exceeds 150 lines, or when you need to understand the architecture of a module before modifying it.

## When to Use
- When `read_file` returns `is_truncated: true`.
- When an issue mentions a class or method in a large file (>200 lines).
- Before reading code blindly, to locate the exact `start_line` and `end_line` of target functions.

## Execution Procedure
Run the skeletonizer via `run_command`:
```bash
python3 skills/code_skeletonizer/skeletonize.py <relative_file_path>
```

## Example Output
```text
# Skeleton outline of: models.py (850 total lines)
# Format: [start_line - end_line] signature

[L  45-L 120] class RequestModel(BaseModel):
    """Encapsulates client payload validation."""
    [L  60-L  85] def validate_headers(self, headers: dict) -> bool: ...
    [L  90-L 118] def parse_body(self) -> dict: ...

[L 130-L 210] def dispatch_request(req: RequestModel, timeout: int = 30) -> Response: ...
```

## Next Action
Once you have the skeleton outline, identify the exact line numbers (e.g. `[L90-L118]`) and call `read_file` on ONLY that slice:
`read_file(filepath="models.py", start_line=90, end_line=118)`