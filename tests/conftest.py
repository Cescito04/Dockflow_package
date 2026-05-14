"""Shared pytest fixtures for the DocFlow test suite."""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

import pandas as pd
import pytest
from docx import Document as DocxDocument
from PyPDF2 import PdfWriter


@pytest.fixture
def tmp_excel(tmp_path: Path) -> Iterator[Path]:
    """Create a temporary Excel file with two sheets."""
    path = tmp_path / "sample.xlsx"
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]}).to_excel(
            writer, sheet_name="Numbers", index=False
        )
        pd.DataFrame({"name": ["Alice", "Bob"]}).to_excel(
            writer, sheet_name="People", index=False
        )
    yield path


@pytest.fixture
def tmp_word(tmp_path: Path) -> Iterator[Path]:
    """Create a temporary Word document with paragraphs and headings."""
    path = tmp_path / "sample.docx"
    doc = DocxDocument()
    doc.add_heading("Main Title", level=1)
    doc.add_paragraph("First paragraph of the document.")
    doc.add_heading("Section 1", level=2)
    doc.add_paragraph("Some details for section 1.")
    doc.save(str(path))
    yield path


@pytest.fixture
def tmp_pdf(tmp_path: Path) -> Iterator[Path]:
    """Create a minimal, valid PDF with two blank pages.

    Real text extraction requires a non-trivial PDF; for the test suite we
    only assert page count and graceful handling of empty text.
    """
    path = tmp_path / "sample.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=595, height=842)
    writer.add_blank_page(width=595, height=842)
    with path.open("wb") as fh:
        writer.write(fh)
    yield path


@pytest.fixture
def tmp_unsupported(tmp_path: Path) -> Iterator[Path]:
    """Create a file with an unsupported extension."""
    path = tmp_path / "sample.xyz"
    path.write_text("not a real document", encoding="utf-8")
    yield path
