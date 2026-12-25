import ast
from pathlib import Path
from .data_models import MinimalSource
import re


def check_chunk(chunk: str, mx_size: int) -> list[str]:
    res: list[str] = []
    for i in range(0, len(chunk), mx_size):
        res.append(chunk[i: mx_size + i])
    return res


def chunk_python(
    f_path: Path, 
    max_chunk_size: int
) -> list[str]:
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
            chunks.extend(check_chunk(preamble, max_chunk_size))

        chunks.extend(
            check_chunk("".join(lines[start:end]).rstrip(), max_chunk_size)
        )
        cursor = end

    remainder = "".join(lines[cursor:]).strip()
    if remainder:
        chunks.append(remainder)

    return chunks


def chunk_markdown(
    f_path: Path,
    max_chunk_size
) -> list[str]:
    rgx = re.compile(r"^#{1,3}[ \t]+")
    content = f_path.read_text()
    arr = rgx.split(content)
    chunks: list[str] = []
    for rs in arr:
        chunks.extend(check_chunk(rs, max_chunk_size))
    return chunks
