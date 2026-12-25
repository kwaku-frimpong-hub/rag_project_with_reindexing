import logging
import os
from pathlib import Path

from .data_models import SourceChunk
from .utils_chunking import chunk_markdown, chunk_python

LOGGER = logging.getLogger(__name__)


def read_repo(f_path: str) -> list[Path]:
    dirs = [
        Path(f_path).joinpath(d) for d in os.listdir(f_path)
    ]
    res: list[Path] = []
    while dirs:
        cur_dir = dirs.pop()

        if not cur_dir.is_file():
            content = [Path(cur_dir).joinpath(d) for d in os.listdir(cur_dir)]
            dirs.extend(content)
            continue

        ext = cur_dir.name.rsplit('.', 1)
        if len(ext) == 2 and ext[1] in ['py', 'md']:
            res.append(cur_dir)
    return res


def index_data(max_chunk_size: int = 2000) -> list[SourceChunk]:
    """Chunk the raw corpus; index persistence follows in milestone 2."""
    if not 1 <= max_chunk_size <= 2000:
        raise ValueError("max chunk size must be between 1 and 2000")

    chunks: list[SourceChunk] = []
    for path in read_repo("data/raw"):
        try:
            if path.suffix == ".py":
                chunks.extend(chunk_python(path, max_chunk_size))
            else:
                chunks.extend(chunk_markdown(path, max_chunk_size))
        except (OSError, UnicodeError) as error:
            LOGGER.warning("Skipping unreadable source %s: %s", path, error)
    return chunks
