import argparse
import os
from pathlib import Path
from .utils_chunking import chunk_markdown, chunk_python
from .utils_indexing import bm25, tf_idf
from .data_models import MinimalSource
import json
import re
from collections import Counter

TOKEN_PATTERN = re.compile(r"\w+(?:[-']\w+)*")

def tokenize(text: str) -> list[str]:
    return TOKEN_PATTERN.findall(text.casefold().replace("’", "'"))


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
    processed_chunks = Path('./data/processed/chunks.json')
    processed_inverted_tree = Path('./data/processed/index_tree.json')
    chunk_id = 0
    db_chunks, db_invt_tree = {}, {}

    processed_chunks.parent.mkdir(parents=True, exist_ok=True)
    processed_inverted_tree.parent.mkdir(parents=True, exist_ok=True)

    try:
        with processed_chunks.open('r', encoding='utf-8') as fh:
            db_chunks = json.load(fh)
    except Exception as e:
        ...

    try:
        with processed_inverted_tree.open('r', encoding='utf-8') as fh:
            db_invt_tree = json.load(fh)
    except Exception as e:
        ...

    for dir in dirs:
        file_ext = dir.name.rsplit('.', 1)[1]
        chunks = []

        if file_ext == 'py':
            chunks = chunk_python(dir, max_chunk_size)
        else:
            chunks = chunk_markdown(dir, max_chunk_size)
    
        for chunk in chunks:
            tokens = tokenize(chunk[0])
            db_chunks[chunk_id] = {
                "len": len(tokens), 
                "chunk": chunk[0], 
                "id": chunk_id,
                "file_path": str(dir),
                "start_i": chunk[1],
                "end_i": chunk[2]
            }

            mp = Counter(tokens)
            for token, count in mp.items():
                db_invt_tree[token] = db_invt_tree.get(token, {})
                db_invt_tree[token][chunk_id] = count
            chunk_id += 1

    processed_chunks.write_text(json.dumps(db_chunks, indent=4))
    processed_inverted_tree.write_text(json.dumps(db_invt_tree, indent=4))
