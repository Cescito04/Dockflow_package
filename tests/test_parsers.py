"""Unit tests for the built-in parsers."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from docflow.exceptions import ParsingError
from docflow.models import DocumentType
from docflow.parsers import ExcelParser, PdfParser, WordParser


class TestExcelParser:
    def test_parses_all_sheets(self, tmp_excel: Path) -> None:
        document = ExcelParser().parse_file(tmp_excel)

        assert document.metadata.file_type == DocumentType.EXCEL
        assert document.metadata.page_count == 2
        assert set(document.content["sheet_names"]) == {"Numbers", "People"}

        sheets = document.content["sheets"]
        assert isinstance(sheets["Numbers"], pd.DataFrame)
        assert list(sheets["Numbers"].columns) == ["a", "b"]
        assert "Numbers" in document.raw_text and "People" in document.raw_text

    def test_can_parse_only_excel_extensions(self) -> None:
        assert ExcelParser.can_parse("file.xlsx")
        assert ExcelParser.can_parse("file.XLSM")
        assert not ExcelParser.can_parse("file.pdf")

    def test_rejects_unsupported_extension(self, tmp_path: Path) -> None:
        unsupported = tmp_path / "file.pdf"
        unsupported.write_bytes(b"%PDF-1.4")
        with pytest.raises(ParsingError):
            ExcelParser().parse_file(unsupported)


class TestWordParser:
    def test_extracts_paragraphs_and_headings(self, tmp_word: Path) -> None:
        document = WordParser().parse_file(tmp_word)

        assert document.metadata.file_type == DocumentType.WORD
        assert document.content["paragraph_count"] >= 2
        assert document.content["heading_count"] == 2

        headings = document.content["headings"]
        assert headings[0]["text"] == "Main Title"
        assert headings[0]["level"] == 1
        assert headings[1]["level"] == 2

        assert "First paragraph" in document.raw_text


class TestPdfParser:
    def test_reports_page_count(self, tmp_pdf: Path) -> None:
        document = PdfParser().parse_file(tmp_pdf)

        assert document.metadata.file_type == DocumentType.PDF
        assert document.metadata.page_count == 2
        assert document.content["page_count"] == 2
        # Blank pages → empty text; we only require the field to exist.
        assert "pages" in document.content
        assert len(document.content["pages"]) == 2
