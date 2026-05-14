"""Integration tests for the DocumentProcessor façade."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from docflow import (
    DocumentProcessor,
    FileNotFoundDocFlowError,
    FileNotSupportedError,
)


class TestDocumentProcessor:
    def test_supported_extensions_includes_defaults(self) -> None:
        processor = DocumentProcessor()
        extensions = processor.supported_extensions()
        assert ".pdf" in extensions
        assert ".docx" in extensions
        assert ".xlsx" in extensions

    def test_process_excel(self, tmp_excel: Path) -> None:
        document = DocumentProcessor().process(tmp_excel)
        assert document.metadata.page_count == 2

    def test_process_word(self, tmp_word: Path) -> None:
        document = DocumentProcessor().process(tmp_word)
        assert "First paragraph" in document.raw_text

    def test_process_pdf(self, tmp_pdf: Path) -> None:
        document = DocumentProcessor().process(tmp_pdf)
        assert document.metadata.page_count == 2

    def test_unsupported_extension_raises(self, tmp_unsupported: Path) -> None:
        with pytest.raises(FileNotSupportedError):
            DocumentProcessor().process(tmp_unsupported)

    def test_missing_file_raises(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundDocFlowError):
            DocumentProcessor().process(tmp_path / "nope.pdf")

    def test_batch_skips_failures(
        self, tmp_excel: Path, tmp_unsupported: Path
    ) -> None:
        results = DocumentProcessor().process_batch([tmp_excel, tmp_unsupported])
        assert len(results) == 1
        assert results[0].metadata.file_name == tmp_excel.name

    def test_export_to_json(self, tmp_word: Path, tmp_path: Path) -> None:
        processor = DocumentProcessor()
        document = processor.process(tmp_word)
        output = tmp_path / "out.json"
        processor.export_to_json(document, output)

        payload = json.loads(output.read_text(encoding="utf-8"))
        assert payload["metadata"]["file_name"] == tmp_word.name
        assert "content" in payload
