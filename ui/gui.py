from __future__ import annotations

import html
import sys
from pathlib import Path
from typing import Protocol

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PyQt5.QtCore import QStringListModel, Qt
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCompleter,
    QDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ui.controller import SearchController

STYLESHEET = """
QMainWindow#SearchEngineWindow, QSplitter::handle, QStatusBar {
    background-color: pink; color: black;
}
QStatusBar { border-top: 1px solid black; }
QLineEdit, QTextEdit {
    background-color: white; color: black; border: 1px solid black; padding: 4px 6px;
}
QPushButton {
    background-color: pink; color: black; font-weight: bold;
    border: 1px solid black; padding: 4px 8px;
}
QPushButton:hover { background-color: #ff8fb1; }
QPushButton:disabled { background-color: #f3dce4; color: #666; }
QTableWidget {
    background-color: #fff5f8; border: 1px solid black;
    gridline-color: #d4a5b5; color: #1a1a1a;
}
QHeaderView::section {
    background-color: pink; color: black; font-weight: bold;
    border: 1px solid black; padding: 4px 6px;
}
QTableWidget::item { padding: 4px 6px; }
QTableWidget::item:selected { background-color: #ff8fb1; color: black; }
#CorrectionBar { background-color: #fff0f5; border: 1px solid black; }
#SnippetHeader {
    background-color: pink; color: black; font-weight: bold;
    border: 1px solid black; border-bottom: none;
}
"""


class ProjectConfig:
    def __init__(
        self,
        project_root: Path,
        ui_dir: Path,
        icon_name: str = "Snoopy_icon.jpg",
        docs_subdir: tuple[str, ...] = ("dataset", "docs"),
    ):
        self.project_root = project_root
        self.ui_dir = ui_dir
        self.icon_name = icon_name
        self.docs_subdir = docs_subdir

    def get_icon_path(self) -> Path:
        return self.ui_dir / self.icon_name

    def get_docs_dir(self) -> Path:
        return self.project_root.joinpath(*self.docs_subdir)


def create_project_config(script_file: str) -> ProjectConfig:
    ui_dir = Path(script_file).resolve().parent
    return ProjectConfig(project_root=ui_dir.parent, ui_dir=ui_dir)


class SearchResult:
    def __init__(self, doc_name: str, score: float, snippet: str, full_text: str = ""):
        self.doc_name = doc_name
        self.score = score
        self.snippet = snippet
        self.full_text = full_text


class SearchBackend(Protocol):
    def search(self, query: str) -> tuple[list[SearchResult], str | None]: ...
    def autocomplete(self, prefix: str) -> list[str]: ...


class CorpusRepository:
    def __init__(self, docs_dir: Path):
        self._docs_dir = docs_dir

    def count(self) -> int:
        return len(list(self._docs_dir.glob("*.txt"))) if self._docs_dir.exists() else 0

    def read_document(self, doc_name: str, fallback: str = "") -> str:
        path = self._docs_dir / doc_name
        return path.read_text(encoding="utf-8", errors="replace") if path.exists() else fallback


class ControllerBackendAdapter:
    def __init__(self, controller: SearchController):
        self._controller = controller

    def search(self, query: str) -> tuple[list[SearchResult], str | None]:
        payload = self._controller.search(query)
        docs = self._controller.engine.documents
        results = [
            SearchResult(
                doc_name=hit["doc_id"],
                score=float(hit["score"]),
                snippet=hit["snippet"],
                full_text="\n\n".join(
                    part
                    for part in (
                        docs.get(hit["doc_id"], {}).get("title", ""),
                        docs.get(hit["doc_id"], {}).get("content", ""),
                    )
                    if part
                ),
            )
            for hit in payload.get("results", [])
        ]
        corrected = payload.get("corrected_query")
        if corrected and corrected.strip().lower() == query.strip().lower():
            corrected = None
        return results, corrected

    def autocomplete(self, prefix: str) -> list[str]:
        return self._controller.engine.autocomplete(prefix, limit=8)


class AutocompleteController:
    def __init__(self, line_edit: QLineEdit, backend: SearchBackend, parent: QWidget):
        self._edit = line_edit
        self._backend = backend
        self._guard = False
        self._model = QStringListModel(parent)
        self._completer = QCompleter(self._model, parent)
        self._completer.setCaseSensitivity(Qt.CaseInsensitive)
        self._completer.setFilterMode(Qt.MatchStartsWith)
        line_edit.setCompleter(self._completer)

        line_edit.textChanged.connect(self._on_text_changed)
        self._completer.activated.connect(self._apply_completion)

    def _active_token(self, text: str) -> str | None:
        tokens = text.split()
        return tokens[-1] if tokens and not text.endswith(" ") else None

    def _on_text_changed(self, text: str) -> None:
        if self._guard:
            return
        token = self._active_token(text)
        if not token:
            self._model.setStringList([])
            return
        suggestions = self._backend.autocomplete(token)
        self._model.setStringList(suggestions)
        if suggestions:
            self._completer.complete()

    def _apply_completion(self, word: str) -> None:
        text = self._edit.text()
        parts = text.split()
        if not parts:
            updated = word
        elif text.endswith(" "):
            updated = f"{text}{word}"
        else:
            updated = " ".join(parts[:-1] + [word])

        self._guard = True
        try:
            self._edit.setText(updated)
        finally:
            self._guard = False
        self._completer.popup().hide()


class FullDocumentDialog(QDialog):
    def __init__(self, doc_name: str, content: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(f"Full Document — {doc_name}")
        self.resize(740, 540)

        viewer = QTextEdit(self)
        viewer.setReadOnly(True)
        viewer.setFont(self._mono_font())
        viewer.setPlainText(content)

        close_btn = QPushButton("Close", self)
        close_btn.clicked.connect(self.accept)
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_row.addWidget(close_btn)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(f"<b>{doc_name}</b>", self))
        layout.addWidget(viewer)
        layout.addLayout(btn_row)

    def _mono_font(self) -> QFont:
        font = QFont("DejaVu Sans Mono", 10)
        font.setStyleHint(QFont.Monospace)
        return font


class SearchWorkspaceWidget(QSplitter):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(Qt.Horizontal, parent)
        self.addWidget(self._build_left_pane())
        self.addWidget(self._build_right_pane())
        self.setSizes([580, 380])

    def _build_left_pane(self) -> QWidget:
        pane = QWidget(self)
        layout = QVBoxLayout(pane)
        layout.setContentsMargins(6, 6, 6, 6)

        search_row = QHBoxLayout()
        self.search_input = QLineEdit(pane)
        self.search_input.setPlaceholderText("Enter single or multi-word query...")
        self.search_button = QPushButton("search", pane)
        self.search_button.setFixedWidth(84)
        search_row.addWidget(self.search_input)
        search_row.addWidget(self.search_button)
        layout.addLayout(search_row)

        self.correction_bar = QWidget(pane)
        self.correction_bar.setObjectName("CorrectionBar")
        self.correction_bar.setVisible(False)
        corr_row = QHBoxLayout(self.correction_bar)
        corr_row.setContentsMargins(6, 3, 6, 3)
        self.correction_label = QLabel(self.correction_bar)
        self.correction_label.setTextInteractionFlags(
            Qt.LinksAccessibleByMouse | Qt.LinksAccessibleByKeyboard
        )
        corr_row.addWidget(self.correction_label)
        corr_row.addStretch()
        layout.addWidget(self.correction_bar)

        self.results_table = QTableWidget(0, 3, pane)
        self.results_table.setHorizontalHeaderLabels(["Index", "Document", "Score"])
        self.results_table.verticalHeader().setVisible(False)
        self.results_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.results_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.results_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        header = self.results_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        layout.addWidget(self.results_table)
        return pane

    def _build_right_pane(self) -> QWidget:
        pane = QWidget(self)
        layout = QVBoxLayout(pane)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(0)

        self.snippet_header = QLabel("Snippet", pane)
        self.snippet_header.setObjectName("SnippetHeader")
        self.snippet_header.setAlignment(Qt.AlignCenter)
        self.snippet_header.setFixedHeight(32)

        self.snippet_view = QTextEdit(pane)
        self.snippet_view.setReadOnly(True)
        mono = QFont("DejaVu Sans Mono", 10)
        mono.setStyleHint(QFont.Monospace)
        self.snippet_view.setFont(mono)

        self.view_full_button = QPushButton("See Full Document", pane)
        self.view_full_button.setEnabled(False)
        self.view_full_button.setFixedHeight(32)

        layout.addWidget(self.snippet_header)
        layout.addWidget(self.snippet_view)
        layout.addWidget(self.view_full_button)
        return pane

    def set_results(self, results: list[SearchResult], empty_msg: str = "") -> None:
        self.results_table.setRowCount(len(results))
        for row, item in enumerate(results):
            idx = QTableWidgetItem(str(row + 1))
            score = QTableWidgetItem(f"{item.score:.3f}")
            idx.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            score.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.results_table.setItem(row, 0, idx)
            self.results_table.setItem(row, 1, QTableWidgetItem(item.doc_name))
            self.results_table.setItem(row, 2, score)

        if results:
            self.results_table.selectRow(0)
            self.snippet_view.setPlainText(results[0].snippet)
            self.view_full_button.setEnabled(True)
        else:
            self.snippet_view.setPlainText(empty_msg)
            self.view_full_button.setEnabled(False)

    def selected_row(self) -> int | None:
        rows = self.results_table.selectionModel().selectedRows()
        return rows[0].row() if rows else None

    def show_correction(self, suggestion: str | None) -> None:
        if suggestion:
            escaped = html.escape(suggestion)
            self.correction_label.setText(
                f'Did you mean: <a href="apply" style="color: #0057b8; font-weight: bold;">{escaped}</a>?'
            )
        self.correction_bar.setVisible(bool(suggestion))


class SearchEngineWindow(QMainWindow):
    def __init__(
        self,
        config: ProjectConfig,
        repository: CorpusRepository,
        backend: SearchBackend,
        icon: QIcon,
    ):
        super().__init__()
        self._repository = repository
        self._backend = backend
        self._results: list[SearchResult] = []
        self._pending_correction: str | None = None

        self.setObjectName("SearchEngineWindow")
        self.setWindowTitle("DSA Search Engine")
        self.resize(960, 600)
        self.setWindowIcon(icon)
        self.setStyleSheet(STYLESHEET)

        self._workspace = SearchWorkspaceWidget(self)
        self.setCentralWidget(self._workspace)
        self._autocomplete = AutocompleteController(
            self._workspace.search_input, self._backend, self
        )
        self._connect_signals()

        self.statusBar().showMessage(
            f"DSA Engine ready  •  {self._repository.count()} file(s) in dataset/docs/"
        )
        self._workspace.search_input.setFocus()

    def _connect_signals(self) -> None:
        ws = self._workspace
        ws.search_button.clicked.connect(self.run_search)
        ws.search_input.returnPressed.connect(self.run_search)
        ws.correction_label.linkActivated.connect(lambda _: self.apply_autocorrect())
        ws.results_table.itemSelectionChanged.connect(self.on_row_selected)
        ws.results_table.cellDoubleClicked.connect(lambda *_: self.open_full_document())
        ws.view_full_button.clicked.connect(self.open_full_document)

    def run_search(self) -> None:
        query = self._workspace.search_input.text().strip()
        if not query:
            self._results = []
            self._pending_correction = None
            self._workspace.show_correction(None)
            self._workspace.set_results([])
            self.statusBar().showMessage("Enter a search query.")
            return

        self._results, self._pending_correction = self._backend.search(query)
        self._workspace.show_correction(self._pending_correction)
        self._workspace.set_results(
            self._results, f"No matching documents found for '{query}'."
        )
        self.statusBar().showMessage(f"{len(self._results)} result(s) for '{query}'")

    def apply_autocorrect(self) -> None:
        if not self._pending_correction:
            return
        self._workspace.search_input.setText(self._pending_correction)
        self._pending_correction = None
        self._workspace.show_correction(None)
        self.run_search()

    def on_row_selected(self) -> None:
        row = self._workspace.selected_row()
        valid = row is not None and 0 <= row < len(self._results)
        self._workspace.view_full_button.setEnabled(valid)
        if valid:
            self._workspace.snippet_view.setPlainText(self._results[row].snippet)

    def open_full_document(self) -> None:
        row = self._workspace.selected_row()
        if row is None or not (0 <= row < len(self._results)):
            return
        item = self._results[row]
        content = item.full_text or self._repository.read_document(
            item.doc_name, fallback=item.snippet
        )
        FullDocumentDialog(item.doc_name, content, parent=self).exec_()


class SearchEngineApp:
    def __init__(
        self,
        argv: list[str],
        script_file: str,
        backend: SearchBackend | None = None,
    ):
        self._app = QApplication(argv)
        config = create_project_config(script_file)
        repository = CorpusRepository(config.get_docs_dir())
        icon = QIcon(str(config.get_icon_path()))
        self._app.setWindowIcon(icon)

        resolved_backend = backend or ControllerBackendAdapter(
            SearchController(docs_dir=str(config.get_docs_dir()))
        )
        self._window = SearchEngineWindow(config, repository, resolved_backend, icon)

    def run(self) -> int:
        self._window.show()
        return self._app.exec_()


if __name__ == "__main__":
    sys.exit(SearchEngineApp(sys.argv, __file__).run())