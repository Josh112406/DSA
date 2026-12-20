from pathlib import Path
from search_engine.indexer import load_and_index, search as indexer_search
from search_engine.suggestions import Suggestions

class SearchEngine:
    def __init__(self, docs_dir: str = "dataset/docs"):
        docs_path = Path(docs_dir)
        self.documetns, self.word_freq, self.inverted_index, self.total_words = \
            load_and_index(docs_path)

        self.suggestions = Suggestions(self.word_freq)