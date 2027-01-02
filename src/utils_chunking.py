import ast
import re
from itertools import accumulate
from pathlib import Path


# (text, first character index, last character index)
Chunk = tuple[str, int, int]

HEADING = re.compile(r"^#{1,3}[ \t]+")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)")


def check_chunk(
    source: str, start: int, end: int, max_size: int
) -> list[Chunk]:
    """Split source[start:end]. The input end is exclusive."""
    if max_size <= 0:
        raise ValueError("max_size must be positive")

    chunks = []
    for first in range(start, end, max_size):
        stop = min(first + max_size, end)
        chunks.append((source[first:stop], first, stop - 1))
    return chunks


def chunk_python(f_path: Path, max_chunk_size: int) -> list[Chunk]:
    with f_path.open(encoding="utf-8", newline="") as file:
        source = file.read()

    # Each entry gives the character offset at the start of a line.
    # The final entry is len(source).
    lines = re.findall(r"[^\r\n]*(?:\r\n|\r|\n)|[^\r\n]+$", source)
    offsets = list(accumulate(map(len, lines), initial=0))

    chunks: list[Chunk] = []
    cursor = 0

    for node in ast.parse(source).body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue

        first_line = min(
            [node.lineno] + [item.lineno for item in node.decorator_list]
        )
        start = offsets[first_line - 1]
        end = offsets[node.end_lineno]

        if source[cursor:start].strip():
            chunks.extend(check_chunk(source, cursor, start, max_chunk_size))

        chunks.extend(check_chunk(source, start, end, max_chunk_size))
        cursor = end

    if source[cursor:].strip():
        chunks.extend(check_chunk(source, cursor, len(source), max_chunk_size))

    return chunks


def chunk_markdown(f_path: Path, max_chunk_size: int) -> list[Chunk]:
    with f_path.open(encoding="utf-8", newline="") as file:
        source = file.read()

    chunks: list[Chunk] = []
    start = offset = 0
    open_fence: str | None = None

    for line in source.splitlines(keepends=True):
        fence = FENCE.match(line)
        if fence:
            marker, rest = fence.groups()
            if open_fence is None:
                open_fence = marker
            elif (
                marker[0] == open_fence[0]
                and len(marker) >= len(open_fence)
                and not rest.strip()
            ):
                open_fence = None
        elif open_fence is None and HEADING.match(line):
            chunks.extend(check_chunk(source, start, offset, max_chunk_size))
            start = offset

        offset += len(line)

    chunks.extend(check_chunk(source, start, len(source), max_chunk_size))
    return chunks
