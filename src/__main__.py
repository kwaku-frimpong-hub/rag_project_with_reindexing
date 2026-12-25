import fire
from .index import index_data
import pathlib
import os


class RAG(object):
    def __init__(
        self,
        k: int = 0,
        dataset_path: str = "",
        save_directory: str = "",
        max_chunk_size: int = 2000,
        student_search_results_path: str = ""
    ):
        self.max_chunk_size = max_chunk_size
        self.k = k
        self.student_search_results_path = student_search_results_path
        self.save_directory = save_directory
        self.dataset_path = dataset_path

    def index(self) -> None:
        index_data(self.max_chunk_size)

    def search(self, query: str) -> None:
        print("search through our indexed resources bs")

    def search_dataset(self) -> None:
        print("search through")

    def answer(self, query: str) -> None:
        print("answer")

    def answer_dataset(self) -> None:
        print("answer based on dataset")

    def evaluate(self) -> None:
        print("evaluate this thing")


if __name__ == "__main__":
    fire.Fire(RAG)
