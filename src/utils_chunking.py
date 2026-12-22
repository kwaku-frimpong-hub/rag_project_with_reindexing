import ast
from pathlib import Path
from .data_models import MinimalSource
import re


def chunk_python(f_path: Path) -> list[str]:
    source = f_path.read_text()
    lines = source.splitlines(keepends=True)
    chunks = []
    cursor = 0

    for node in ast.parse(source).body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue

        # A decorated function's chunk should include its decorators.
        start = min(
            [node.lineno] + [
                decorator.lineno for decorator in node.decorator_list
            ]
        ) - 1
        end = node.end_lineno

        preamble = "".join(lines[cursor:start]).strip()
        if preamble:
            chunks.append(preamble)

        chunks.append("".join(lines[start:end]).rstrip())
        cursor = end

    remainder = "".join(lines[cursor:]).strip()
    if remainder:
        chunks.append(remainder)

    return chunks


def chunk_markdown(
    f_path: Path,
    chunk_size: int = 2
) -> list[str]:
    rgx = re.compile(r"^#{1,3}[ \t]+")
    content = f_path.read_text()
    return rgx.split(content)
