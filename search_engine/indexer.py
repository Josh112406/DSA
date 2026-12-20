import re
from pathlib import Path
import math

def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())

def load_and_index(docs_dir: Path):
    docs_dir = Path(docs_dir)
    docs_list = [str(p) for p in docs_dir.iterdir() if p.is_file()]
    documents = {}
    word_freq = {}
    inverted_idx = {}
    total_words = 0        
    
    for path in docs_list:
        name = path.split('\\')[-1]
        with open(path, 'r', encoding='utf-8') as file:
            title = file.readline().strip()
            description = file.read().strip()

        documents[name] = {"title": title, "content": description}
        tokens = tokenize(f"{title} {description}")
        total_words += len(tokens)

        for token in tokens:
            word_freq[token] = word_freq.get(token, 0) + 1
            postings = inverted_idx.setdefault(token, {})
            postings[name] = postings.get(name, 0) + 1

    return documents, word_freq, inverted_idx, total_words

def search(query: str, documents: dict, inverted_idx: dict) -> list[dict]:
    query_tokens = tokenize(query)
    if not query_tokens or not documents:
        return []

    total_docs = len(documents)
    scores: dict[str, float] = {}

    for token in query_tokens:
        postings = inverted_idx.get(token)
        if not postings:
            continue
        idf = math.log((total_docs + 1) / (len(postings) + 1)) + 1
        for doc_name, tf in postings.items():
            scores[doc_name] = scores.get(doc_name, 0.0) + tf * idf

    ranked = sorted(scores.items(), key=lambda x: (-x[1], x[0]))
    return [
        {
            "doc_id": doc_name,
            "title": documents[doc_name]["title"],
            "score": round(score, 4),
            "snippet": documents[doc_name]["content"][:160],
        }
        for doc_name, score in ranked
    ]


