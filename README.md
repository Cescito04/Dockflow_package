# DocFlow

> A modular, extensible Python package for parsing and analyzing documents — Excel, Word, PDF, and beyond.

[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

DocFlow ingests heterogeneous documents (`.xlsx`, `.docx`, `.pdf`, …), extracts their textual content and metadata, and returns a single, normalized `Document` model that downstream code can consume without caring about the original format.

The project intentionally favors **clean architecture, SOLID principles, and extensibility** over feature breadth: adding a new file format takes a single subclass and a single registry call — no changes to the core.

---

## Table of contents

- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Extending DocFlow](#extending-docflow-add-a-new-format)
- [Project layout](#project-layout)
- [Running the tests](#running-the-tests)
- [Design choices](#design-choices)
- [Roadmap](#roadmap)
- [License](#license)

---

## Features

- **Multi-format parsing** — Excel (`.xlsx`, `.xls`, `.xlsm`), Word (`.docx`), PDF (`.pdf`).
- **Unified data model** — every parser produces the same `Document` / `DocumentMetadata` shape.
- **Pluggable architecture** — register new parsers without touching the core (Open/Closed Principle).
- **Metadata extraction** — file name, size, type, page/sheet count, processing timestamp.
- **JSON export** — serialize parsed documents for downstream pipelines.
- **Batch processing** — process a directory, with isolated per-file error handling.
- **Type-annotated, fully docstring'd** — clean public API, predictable behavior.
- **Tested** — pytest suite covering parsers, registry, models, processor, and error paths.

## Architecture

DocFlow follows a layered design that keeps responsibilities cleanly separated:

```
                ┌──────────────────────────┐
                │   DocumentProcessor      │   ← public façade
                │   (core/)                │
                └─────────────┬────────────┘
                              │ delegates to
                ┌─────────────▼────────────┐
                │     ParserRegistry        │   ← extension point
                │     (parsers/registry.py) │
                └─────────────┬────────────┘
                              │ resolves
        ┌──────────┬──────────▼──────────┬──────────┐
        │  Excel   │       Word          │   PDF    │ ...   ← concrete parsers
        │  Parser  │      Parser         │  Parser  │       (parsers/)
        └────┬─────┴─────────┬───────────┴────┬─────┘
             │               │                │
             └──────────┬────┴────────────────┘
                        │ produces
                ┌───────▼────────┐         ┌──────────────────┐
                │   Document     │◀────────│ MetadataExtractor│
                │   (models/)    │         │ (extractors/)    │
                └────────────────┘         └──────────────────┘
```

### Key design patterns

| Pattern | Where | Why |
|---|---|---|
| **Template Method** | `BaseParser.parse_file` → `_parse` | Validation, metadata wiring, and error handling live in the base class; subclasses only implement format-specific logic. |
| **Registry** | `ParserRegistry` | Decouples the orchestrator from concrete parsers; adding a format = registering a class. |
| **Facade** | `DocumentProcessor` | Single entry point hiding the parsing pipeline behind a small public surface. |
| **Dependency Injection** | `BaseParser(metadata_extractor=...)`, `DocumentProcessor(registry=...)` | Testability and customization without subclassing. |

## Installation

DocFlow requires **Python 3.11+**.

```bash
# Clone the repository
git clone <repository-url>
cd docflow

# (Recommended) create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate

# Install the package and its runtime dependencies
pip install -e .

# Or, if you only want runtime deps without installing the package itself:
pip install -r requirements.txt

# For development (adds pytest):
pip install -e ".[dev]"
```

## Quick start

```python
from docflow import DocumentProcessor

processor = DocumentProcessor()

# Parse a single document — works for .xlsx, .docx, .pdf out of the box
document = processor.process("reports/2024_summary.pdf")

print(document.metadata.file_name)        # "2024_summary.pdf"
print(document.metadata.file_type.value)  # "pdf"
print(document.metadata.page_count)       # e.g. 14
print(document.metadata.file_size_kb)     # e.g. 248.7
print(document.raw_text[:200])            # first 200 chars of extracted text

# Format-specific structured content
print(document.content["pages"])          # PDF: list of per-page strings
```

### Batch processing

```python
from pathlib import Path
from docflow import DocumentProcessor

processor = DocumentProcessor()
files = list(Path("inbox").iterdir())

documents = processor.process_batch(files)   # bad files are skipped, not fatal
print(f"Successfully parsed {len(documents)} document(s)")
```

### Export to JSON

```python
from docflow import DocumentProcessor

processor = DocumentProcessor()
document = processor.process("report.docx")
processor.export_to_json(document, "output/report.json")
```

### Enable logging

DocFlow uses the standard `logging` module and attaches a `NullHandler` by default. To see logs in your scripts:

```python
from docflow import configure_default_logging

configure_default_logging()   # INFO level to stderr
```

## Extending DocFlow: add a new format

Suppose you want to support plain-text files. Subclass `BaseParser`, declare your extensions and document type, implement `_parse`, then register your parser:

```python
from pathlib import Path
from typing import ClassVar, Dict, Optional, Tuple
from docflow import (
    BaseParser, DocumentProcessor, DocumentType, build_default_registry,
)


class PlainTextParser(BaseParser):
    supported_extensions: ClassVar[Tuple[str, ...]] = (".txt",)
    document_type: ClassVar[DocumentType] = DocumentType.UNKNOWN

    def _parse(self, path: Path) -> Tuple[Dict, Optional[int], str]:
        text = path.read_text(encoding="utf-8")
        return {"lines": text.splitlines()}, None, text


registry = build_default_registry()
registry.register(PlainTextParser)

processor = DocumentProcessor(registry=registry)
doc = processor.process("notes.txt")
```

That's it — `DocumentProcessor` now handles `.txt` files exactly like the built-in formats. **No core code was modified.**

See [`examples/custom_parser.py`](examples/custom_parser.py) for a runnable version.

## Project layout

```
docflow/
├── docflow/                          # The package
│   ├── __init__.py                   # Public API surface
│   ├── core/
│   │   └── document_processor.py     # Orchestration façade
│   ├── parsers/
│   │   ├── base_parser.py            # Abstract base class (Template Method)
│   │   ├── excel_parser.py
│   │   ├── word_parser.py
│   │   ├── pdf_parser.py
│   │   └── registry.py               # Extension point
│   ├── extractors/
│   │   └── metadata_extractor.py
│   ├── models/
│   │   └── document.py               # Document, DocumentMetadata, DocumentType
│   ├── exceptions/
│   │   └── errors.py                 # DocFlowError hierarchy
│   └── utils/
│       ├── file_utils.py
│       └── logger.py
├── tests/                            # pytest suite
│   ├── conftest.py                   # Shared fixtures
│   ├── test_parsers.py
│   ├── test_document_processor.py
│   ├── test_registry.py
│   └── test_models_and_utils.py
├── examples/
│   ├── basic_usage.py
│   ├── batch_processing.py
│   └── custom_parser.py
├── pyproject.toml
├── setup.py
├── requirements.txt
├── requirements-dev.txt
├── LICENSE
└── README.md
```

## Running the tests

```bash
pip install -e ".[dev]"
pytest
```

The suite generates real Excel/Word/PDF fixtures on the fly (no binary files are committed) and exercises both the happy paths and the error paths (missing file, unsupported extension, batch failure isolation, custom parser via registry).

## Design choices

- **Immutable metadata.** `DocumentMetadata` is a `frozen` dataclass, eliminating an entire class of "metadata mutated downstream" bugs.
- **Domain exceptions.** Every failure mode is a subclass of `DocFlowError`, so library users can catch the entire family or discriminate as needed — they never see raw `KeyError`s or third-party exceptions leaking out.
- **Library-friendly logging.** The package never calls `logging.basicConfig`. A `NullHandler` is attached to the `docflow` logger; applications opt in to console output via `configure_default_logging()`.
- **Lazy serialization.** `Document.to_dict()` converts pandas `DataFrame`s to `records` only when serialization is actually requested, keeping in-memory operations fast.
- **No singletons.** The default registry is built on demand (`build_default_registry()`), so tests can construct isolated registries without bleed-through.

## Roadmap

Bonus features identified in the specification, listed in suggested order of implementation:

- [ ] CSV parser (trivial — subclass `BaseParser`, reuse the registry).
- [ ] Automatic file-type detection by content (magic bytes), not just extension.
- [ ] OCR parser for scanned PDFs (Tesseract integration).
- [ ] Simple CLI (`docflow process <path>`).
- [ ] Async batch processing for very large folders.

## License

MIT — see [LICENSE](LICENSE).
