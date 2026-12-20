from pathlib import Path
from search_engine.indexer import load_and_index, search as indexer_search
from search_engine.suggestions import Suggestions

class SearchEngine:
    def __init__(self, docs_dir: str = "dataset/docs"):
        docs_path = Path(docs_dir)
        self.documents, self.word_freq, self.inverted_index, self.total_words = \
            load_and_index(docs_path)

        self.suggestions = Suggestions(self.word_freq)

    def search(self, query: str) -> list[dict]:
        return indexer_search(query, self.documents, self.inverted_index)

    def autocomplete(self, prefix: str, limit: int = 6) -> list[str]:
        return self.suggestions.autocomplete(prefix, limit)

    def autocorrect_query(self, query: str) -> tuple[str, bool]:
        return self.suggestions.autocorrect_query(query)

if __name__ == "__main__":
    engine = SearchEngine()
