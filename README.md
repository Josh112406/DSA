# DSA Final Project — Search Engine

A modular Python search engine with autocomplete and autocorrect, built around
an inverted index with TF-IDF ranking and a Trie-based suggestion system.

## Project Structure

```
DSA/
├── README.md
├── .gitignore
├── main.py                     # Application entry point (PyQt5 GUI)
├── dataset/
│   ├── docs/                   # 30 text documents (source corpus)
│   └── STANDARD_TEST_CASES.md  # Required test cases for verification
├── search_engine/
│   ├── __init__.py             # Package exports (SearchEngine)
│   ├── indexer.py              # Dev A: tokenization, indexing, TF-IDF search
│   ├── suggestions.py          # Dev B: Trie autocomplete + Levenshtein autocorrect
│   └── search_engine.py        # Shared facade joining Dev A + Dev B
├── tests/
│   ├── __init__.py
│   └── test_search_engine.py   # Standard test suite (unittest)
└── ui/
    ├── __init__.py
    ├── controller.py           # UI/backend adapter (SearchController)
    ├── gui.py                  # PyQt5 interface (SearchEngineApp)
    └── Snoopy_icon.jpg         # Application icon
```

## Features

- **Full-text search** over 30 DSA-topic documents using TF-IDF ranking
- **Autocomplete** via Trie (prefix tree) — suggestions sorted by word frequency
- **Autocorrect** via Levenshtein edit distance — detects and fixes typos
- **PyQt5 desktop GUI** with search bar, results table, snippet preview, and full-document viewer

## Algorithms & Data Structures

| Component | Algorithm / Data Structure | Purpose |
|-----------|---------------------------|---------|
| Indexer | Hash table (`dict`) | Inverted index: `word → {doc: count}` |
| Indexer | TF-IDF | Relevance-ranked search results |
| Indexer | Regex tokenization | Lowercase alphanumeric token extraction |
| Suggestions | Trie (prefix tree) | Fast prefix-based autocomplete |
| Suggestions | Levenshtein distance (DP) | Edit distance for autocorrect |
| UI | `QCompleter`, `QTableWidget` | Autocomplete dropdown and results table |

## Getting Started

### Prerequisites

- Python 3.10+
- PyQt5

```bash
pip install PyQt5
```

### Run the Application

From the project root:

```bash
python main.py
```

### Run the Standard Tests

```bash
python -m unittest discover -s tests -v
```

This runs the standard search, autocomplete, and autocorrect verification tests against `dataset/docs/`.

## Test Cases

See `dataset/STANDARD_TEST_CASES.md` for required verification cases:

- **Search queries:** `dijkstra`, `binary search`, `cache memory`, `inverted index`, `microcontroller`
- **Autocomplete prefixes:** `alg`, `bin`, `net`, `mem`
- **Autocorrect typos:** `algoritm`, `dijksta`, `binaary`, `microcontroler`, `databse`, `compilor`, `netwrok`

## Group Roles and Contributions

| Member | Role | Contributions |
|--------|------|---------------|
| Quibal, Jehoshua | Indexing and Ranking Lead | Dataset loading, Inverted Index, TF-IDF scoring |
| Mariano, Rovell James | Autocomplete and Autocorrect Lead | Trie prefix tree, Levenshtein DP spellchecker |
| Agas, Luisa Janine | Integration and GUI | PyQt5 interface, live dropdown, “Did you mean?” banner, document viewer |
| Mabansag, Eugene | Documentation and Testing Lead | Standard test suite (`test_search_engine.py`), verification, documentation paper |
| Rivera, Kim Russel | Integration and QA | End-to-end integration, edge-case testing, repository packaging |

## License

Educational project — DSA Final Project.

## Documentation
https://drive.google.com/file/d/1mvx7kMshEvw5ptC-5dxqnfOBkG4K5gE3/view?usp=sharing 