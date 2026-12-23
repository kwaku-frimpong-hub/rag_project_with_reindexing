import argparse
import os
from pathlib import Path
import ast
import time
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


def token_chunks(chunks: list[str]):
    for chunk in chunks:
        if not chunk:
            continue
        # call the tokenize method from llm


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        '--max_chunk_size', default=200, type=int,
        help="the maximum chunk size"
    )
    parser.add_argument(
        '--method', type=str, default="bm25",
        help="select the method for indexing"
    )

    args = parser.parse_args()
    allowed_methods = ['bm25', 'tf-idf']

    if args.method not in allowed_methods:
        raise Exception("only used bm25 or tf-idf")
    if args.max_chunk_size > 2000:
        raise Exception("max_chunk_size cant be more than 2000")

    files = read_repo('./vllm-0.10.1')
    for file in files:
        chunks = []
        if file.name.rsplit('.', 1)[1] == 'md':
            chunks = chunk_markdown(file)
        else:
            chunks = chunk_python(file)
        print(chunks)


if __name__ == "__main__":
    main()
