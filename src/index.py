import argparse
import os
from pathlib import Path
from .utils_chunking import chunk_markdown, chunk_python
from .utils_indexing import bm25, tf_idf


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
