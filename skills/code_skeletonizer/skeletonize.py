"""
AST-based Python Code Skeletonizer.
Compresses multi-thousand-line Python source files into a compact structural outline
containing only classes, function signatures, docstrings, and exact line numbers.
"""

import ast
import sys
from pathlib import Path


def format_docstring(doc: str, indent: str) -> str:
    if not doc:
        return ""
    first_line = doc.strip().splitlines()[0]
    return f'{indent}    """{first_line}"""\n'


def format_args(args: ast.arguments) -> str:
    params = []
    for arg in args.posonlyargs + args.args:
        ann = f": {ast.unparse(arg.annotation)}" if arg.annotation else ""
        params.append(f"{arg.arg}{ann}")
    if args.vararg:
        params.append(f"*{args.vararg.arg}")
    for arg in args.kwonlyargs:
        ann = f": {ast.unparse(arg.annotation)}" if arg.annotation else ""
        params.append(f"{arg.arg}{ann}")
    if args.kwarg:
        params.append(f"**{args.kwarg.arg}")
    return ", ".join(params)


def skeletonize(filepath: Path) -> str:
    if not filepath.exists():
        return f"[ERROR] File not found: {filepath}"

    try:
        source = filepath.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(filepath))
    except Exception as e:
        return f"[ERROR] Failed to parse AST: {e}"

    lines = []
    lines.append(f"# Skeleton outline of: {filepath.name} ({len(source.splitlines())} total lines)")
    lines.append(f"# Format: [start_line - end_line] signature\n")

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            bases = f"({', '.join(ast.unparse(b) for b in node.bases)})" if node.bases else ""
            lines.append(f"[L{node.lineno:4d}-L{node.end_lineno:4d}] class {node.name}{bases}:")
            doc = ast.get_docstring(node)
            if doc:
                lines.append(format_docstring(doc, "    "))
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    prefix = "async def" if isinstance(item, ast.AsyncFunctionDef) else "def"
                    ret = f" -> {ast.unparse(item.returns)}" if item.returns else ""
                    args_str = format_args(item.args)
                    lines.append(f"    [L{item.lineno:4d}-L{item.end_lineno:4d}] {prefix} {item.name}({args_str}){ret}: ...")
            lines.append("")

        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
            ret = f" -> {ast.unparse(node.returns)}" if node.returns else ""
            args_str = format_args(node.args)
            lines.append(f"[L{node.lineno:4d}-L{node.end_lineno:4d}] {prefix} {node.name}({args_str}){ret}: ...")
            doc = ast.get_docstring(node)
            if doc:
                lines.append(format_docstring(doc, ""))
            lines.append("")

    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python skeletonize.py <path_to_python_file>")
        sys.exit(1)

    target_path = Path(sys.argv[1])
    print(skeletonize(target_path))