"""
Word parser.

Reads ``.docx`` files using ``python-docx`` and extracts paragraphs, heading
hierarchy and a plain-text projection of the document.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, ClassVar, Dict, List, Optional, Tuple

from docx import Document as DocxDocument

from docflow.exceptions import ParsingError
from docflow.models import DocumentType
from docflow.parsers.base_parser import BaseParser


class WordParser(BaseParser):
    """Parser for Microsoft Word ``.docx`` files."""

    supported_extensions: ClassVar[Tuple[str, ...]] = (".docx",)
    document_type: ClassVar[DocumentType] = DocumentType.WORD

    def _parse(self, path: Path) -> Tuple[Dict[str, Any], Optional[int], str]:
        try:
            docx = DocxDocument(str(path))
        except Exception as exc:  # noqa: BLE001
            raise ParsingError(f"Could not open Word file '{path}': {exc}") from exc

        paragraphs: List[str] = []
        headings: List[Dict[str, Any]] = []

        for paragraph in docx.paragraphs:
            text = paragraph.text.strip()
            if not text:
                continue
            paragraphs.append(text)

            style_name = (paragraph.style.name or "") if paragraph.style else ""
            if style_name.startswith("Heading"):
                level = _heading_level(style_name)
                headings.append({"level": level, "text": text})

        # Word doesn't expose a public page count via python-docx; we therefore
        # leave it as ``None`` rather than guessing.
        content: Dict[str, Any] = {
            "paragraphs": paragraphs,
            "headings": headings,
            "paragraph_count": len(paragraphs),
            "heading_count": len(headings),
        }
        raw_text = "\n".join(paragraphs)
        return content, None, raw_text


def _heading_level(style_name: str) -> int:
    """Best-effort extraction of the heading level from a style name."""
    # Style names look like "Heading 1", "Heading 2", ...; default to 1 if absent.
    parts = style_name.split()
    if len(parts) >= 2 and parts[-1].isdigit():
        return int(parts[-1])
    return 1


__all__ = ["WordParser"]
