"""
PDF parser.

Reads textual PDF files using ``PyPDF2`` and returns one entry per page along
with the total page count and a plain-text projection.

This parser handles **text-based** PDFs; scanned/image-only PDFs will yield
empty strings. OCR support is out of scope for this minimal version but the
architecture allows a dedicated OCR parser to be plugged in (see the
``OCR placeholder`` bonus in the specification).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, ClassVar, Dict, List, Optional, Tuple

from PyPDF2 import PdfReader

from docflow.exceptions import ParsingError
from docflow.models import DocumentType
from docflow.parsers.base_parser import BaseParser


class PdfParser(BaseParser):
    """Parser for textual PDF files."""

    supported_extensions: ClassVar[Tuple[str, ...]] = (".pdf",)
    document_type: ClassVar[DocumentType] = DocumentType.PDF

    def _parse(self, path: Path) -> Tuple[Dict[str, Any], Optional[int], str]:
        try:
            reader = PdfReader(str(path))
        except Exception as exc:  # noqa: BLE001
            raise ParsingError(f"Could not open PDF file '{path}': {exc}") from exc

        pages_text: List[str] = []
        for index, page in enumerate(reader.pages):
            try:
                pages_text.append(page.extract_text() or "")
            except Exception as exc:  # noqa: BLE001
                self._logger.warning(
                    "Could not extract text from page %d of %s: %s",
                    index + 1,
                    path.name,
                    exc,
                )
                pages_text.append("")

        page_count = len(reader.pages)
        raw_text = "\n\n".join(pages_text).strip()

        content: Dict[str, Any] = {
            "pages": pages_text,
            "page_count": page_count,
        }
        return content, page_count, raw_text


__all__ = ["PdfParser"]
