from search_engine import SearchEngine

class SearchController:
    def __init__(self, docs_dir: str = "dataset/docs"):
        self.engine = SearchEngine(docs_dir=docs_dir)

        '''this is for eugene pa'''


    def search(self, query: str) -> list[dict]:
        cleaned = query.strip()
        if not cleaned:
            return {"query": "", "corrected_query": None, "results": []}
        
        results = self.engine.search(cleaned)
        corrected_query, was_corrected = self.autocorrect(cleaned)

        return {
            "query": cleaned,
            "corrected_query": corrected_query if was_corrected else None,
            "results": results,
        }

    def autocomplete(self, prefix: str, limit: int = 6) -> list[str]:
        if not prefix or limit <= 0:
            return []

        cleaned = prefix.lstrip()
        if not cleaned or cleaned.endswith(" "):
            return []

        parts = cleaned.rsplit(" ", 1)
        if len(parts) == 1:
            return self.engine.autocomplete(parts[0], limit=limit)

        leading = " ".join(parts[0].split())
        current_word = parts[1]
        matches = self.engine.autocomplete(current_word, limit=limit)
        return [f"{leading} {word}" for word in matches]

    def autocorrect(self, query: str) -> tuple[str, bool]:
        words = query.strip().split()
        if not words:
            return "", False

        corrected_words = []
        any_corrected = False

        for raw_word in words:
            cleaned_word = raw_word.strip(".,!?;:\"'()[]{}")
            if not cleaned_word:
                continue
            corrected_word, changed = self.engine.autocorrect_query(cleaned_word)
            corrected_words.append(corrected_word)
            if changed:
                any_corrected = True

        if not corrected_words:
            return "", False

        return " ".join(corrected_words), any_corrected