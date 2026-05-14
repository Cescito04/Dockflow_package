"""
Domain models for the DocFlow package.

This module defines the core data structures used throughout the package to
represent parsed documents and their associated metadata. Models are kept
immutable where possible (via ``frozen=True``) to encourage a functional,
side-effect free pipeline.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional


class DocumentType(str, Enum):
    """Enumeration of the document types supported by DocFlow."""

    EXCEL = "excel"
    WORD = "word"
    PDF = "pdf"
    CSV = "csv"
    UNKNOWN = "unknown"

    @classmethod
    def from_extension(cls, extension: str) -> "DocumentType":
        """Resolve a :class:`DocumentType` from a file extension.

        Args:
            extension: The file extension (with or without leading dot).

        Returns:
            The matching :class:`DocumentType`, or ``UNKNOWN`` if unsupported.
        """
        mapping = {
            ".xlsx": cls.EXCEL,
            ".xls": cls.EXCEL,
            ".xlsm": cls.EXCEL,
            ".docx": cls.WORD,
            ".doc": cls.WORD,
            ".pdf": cls.PDF,
            ".csv": cls.CSV,
        }
        normalized = extension.lower() if extension.startswith(".") else f".{extension.lower()}"
        return mapping.get(normalized, cls.UNKNOWN)


@dataclass(frozen=True)
class DocumentMetadata:
    """Metadata describing a parsed document.

    Attributes:
        file_name: The base name of the file (e.g. ``"report.pdf"``).
        file_path: The absolute path to the file on disk.
        file_type: The resolved :class:`DocumentType`.
        file_size_bytes: The size of the file in bytes.
        page_count: Number of pages (PDF/Word) or sheets (Excel). ``None`` if
            not applicable or not determinable.
        processed_at: UTC timestamp at which the document was processed.
        extra: Free-form mapping for parser-specific metadata.
    """

    file_name: str
    file_path: str
    file_type: DocumentType
    file_size_bytes: int
    page_count: Optional[int] = None
    processed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    extra: Dict[str, Any] = field(default_factory=dict)

    @property
    def file_size_kb(self) -> float:
        """File size expressed in kilobytes."""
        return round(self.file_size_bytes / 1024, 2)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize the metadata to a JSON-friendly dictionary."""
        data = asdict(self)
        data["file_type"] = self.file_type.value
        data["processed_at"] = self.processed_at.isoformat()
        return data


@dataclass
class Document:
    """A parsed document with its content and metadata.

    The ``content`` field is intentionally flexible: each parser populates it
    with the most relevant representation of the document (text, list of
    paragraphs, dict of DataFrames, etc.). Consumers can rely on ``metadata``
    for normalized, cross-format information.

    Attributes:
        metadata: Normalized metadata describing the source file.
        content: Parser-specific structured content.
        raw_text: A best-effort plain-text projection of the document.
    """

    metadata: DocumentMetadata
    content: Dict[str, Any] = field(default_factory=dict)
    raw_text: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Serialize the document to a JSON-friendly dictionary.

        Non-serializable values (e.g. pandas DataFrames) are converted to
        ``records`` representation when possible, otherwise to their string
        representation.
        """
        serializable_content: Dict[str, Any] = {}
        for key, value in self.content.items():
            serializable_content[key] = _make_json_safe(value)

        return {
            "metadata": self.metadata.to_dict(),
            "content": serializable_content,
            "raw_text": self.raw_text,
        }


def _make_json_safe(value: Any) -> Any:
    """Best-effort conversion of arbitrary values into JSON-serializable form."""
    # Lazy import: pandas is only required when actually serializing tabular data.
    try:
        import pandas as pd  # type: ignore

        if isinstance(value, pd.DataFrame):
            return value.to_dict(orient="records")
    except ImportError:  # pragma: no cover - pandas is a hard dependency
        pass

    if isinstance(value, dict):
        return {k: _make_json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_make_json_safe(v) for v in value]
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, Enum):
        return value.value
    return value


__all__ = ["Document", "DocumentMetadata", "DocumentType"]
