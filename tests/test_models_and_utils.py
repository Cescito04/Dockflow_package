"""Tests for domain models and utility helpers."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from docflow.exceptions import FileNotFoundDocFlowError
from docflow.extractors import MetadataExtractor
from docflow.models import Document, DocumentMetadata, DocumentType
from docflow.utils import detect_document_type, ensure_exists, get_file_size


class TestDocumentType:
    @pytest.mark.parametrize(
        "extension,expected",
        [
            (".xlsx", DocumentType.EXCEL),
            (".xls", DocumentType.EXCEL),
            (".docx", DocumentType.WORD),
            (".pdf", DocumentType.PDF),
            (".csv", DocumentType.CSV),
            (".xyz", DocumentType.UNKNOWN),
            ("PDF", DocumentType.PDF),
        ],
    )
    def test_from_extension(self, extension: str, expected: DocumentType) -> None:
        assert DocumentType.from_extension(extension) == expected


class TestFileUtils:
    def test_ensure_exists_returns_resolved_path(self, tmp_path: Path) -> None:
        target = tmp_path / "f.txt"
        target.write_text("x")
        result = ensure_exists(target)
        assert result.is_absolute()
        assert result.exists()

    def test_ensure_exists_raises_when_missing(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundDocFlowError):
            ensure_exists(tmp_path / "missing.txt")

    def test_get_file_size(self, tmp_path: Path) -> None:
        target = tmp_path / "f.txt"
        target.write_text("hello")
        assert get_file_size(target) == 5

    def test_detect_document_type(self) -> None:
        assert detect_document_type("foo/bar.PDF") == DocumentType.PDF


class TestMetadataExtractor:
    def test_extract_populates_fields(self, tmp_path: Path) -> None:
        target = tmp_path / "test.pdf"
        target.write_bytes(b"%PDF-1.4")
        metadata = MetadataExtractor().extract(target, page_count=3)

        assert metadata.file_name == "test.pdf"
        assert metadata.file_type == DocumentType.PDF
        assert metadata.page_count == 3
        assert metadata.file_size_bytes == len(b"%PDF-1.4")
        assert isinstance(metadata.processed_at, datetime)


class TestDocumentSerialization:
    def test_to_dict_roundtrip(self, tmp_path: Path) -> None:
        target = tmp_path / "test.pdf"
        target.write_bytes(b"%PDF-1.4")
        metadata = MetadataExtractor().extract(target, page_count=1)
        document = Document(
            metadata=metadata,
            content={"pages": ["hello"], "page_count": 1},
            raw_text="hello",
        )
        as_dict = document.to_dict()
        assert as_dict["metadata"]["file_type"] == "pdf"
        assert as_dict["content"]["pages"] == ["hello"]
        assert as_dict["raw_text"] == "hello"
