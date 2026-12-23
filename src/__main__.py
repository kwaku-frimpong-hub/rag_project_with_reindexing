import fire
from .index import read_repo


class RAG(object):
    def __init__(
        self,
        k: int = -1,
        dataset_path: str = "",
        save_directory: str = "",
        max_chunk_size: int = 0,
        student_search_results_path: str = ""
    ):
        self.max_chunk_size = max_chunk_size
        self.k = k

    def index(self) -> None:
        print("do something regarding the indexing")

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
