import argparse
import os
from pathlib import Path
from .utils_chunking import chunk_markdown, chunk_python
from .utils_indexing import bm25, tf_idf
from .data_models import MinimalSource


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


def index_data(max_chunk_size: int) -> None:
    if not(0 < max_chunk_size <= 2000):
        raise ValueError("max chunk size must be between 1-2000")
    dirs = read_repo('./data/raw/vllm-0.10.1')

    for dir in dirs:
        file_ext = dir.name.rsplit('.', 1)[1]
        chunks = []

        if file_ext == 'py':
            chunks = chunk_python(dir, max_chunk_size)
        else:
            chunks = chunk_markdown(dir, max_chunk_size)
        minimal_sources = [ 
            MinimalSource(
                file_path=str(dir),
                first_character_index=chunk[1],
                last_character_index=chunk[2]
            ) for chunk in chunks
        ]
        print(minimal_sources)
