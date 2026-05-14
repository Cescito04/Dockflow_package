"""
Metadata extraction.

The :class:`MetadataExtractor` derives a :class:`DocumentMetadata` instance
from a file path. It is deliberately format-agnostic: page/sheet counts can
be supplied by the parser that knows how to compute them.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from docflow.exceptions import MetadataExtractionError
from docflow.models import DocumentMetadata, DocumentType
from docflow.utils import PathLike, detect_document_type, ensure_exists, get_logger

logger = get_logger("extractors.metadata")


class MetadataExtractor:
    """Extract normalized metadata from a file.

    The extractor only inspects the file system — it never opens the document
    itself. Format-specific counts (number of pages, number of sheets, etc.)
    are provided by the parser via the ``page_count`` argument.
    """

    def extract(
        self,
        path: PathLike,
        *,
        page_count: Optional[int] = None,
        file_type: Optional[DocumentType] = None,
    ) -> DocumentMetadata:
        """Build a :class:`DocumentMetadata` from ``path``.

        Args:
            path: Path to the source file.
            page_count: Optional page or sheet count, supplied by the parser.
            file_type: Optional pre-resolved document type. If omitted, it is
                inferred from the file extension.

        Returns:
            The constructed :class:`DocumentMetadata`.

        Raises:
            MetadataExtractionError: If metadata cannot be derived (e.g. the
                file does not exist or is unreadable).
        """
        try:
            resolved = ensure_exists(path)
            resolved_type = file_type or detect_document_type(resolved)
            stat = resolved.stat()

            metadata = DocumentMetadata(
                file_name=resolved.name,
                file_path=str(resolved),
                file_type=resolved_type,
                file_size_bytes=stat.st_size,
                page_count=page_count,
                processed_at=datetime.now(timezone.utc),
            )
            logger.debug("Extracted metadata for %s", resolved)
            return metadata
        except MetadataExtractionError:
            raise
        except Exception as exc:  # noqa: BLE001 - we re-raise a domain error
            raise MetadataExtractionError(
                f"Could not extract metadata from {path}: {exc}"
            ) from exc


__all__ = ["MetadataExtractor"]
