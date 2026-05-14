"""
Abstract base class for all parsers.

A parser is a self-contained, format-specific component responsible for
turning a file on disk into a :class:`Document`. Concrete parsers must
implement :meth:`BaseParser.parse` and advertise the file extensions they
support via :attr:`BaseParser.supported_extensions`.

The base class implements the *Template Method* pattern:

* :meth:`parse_file` is the public entry point used by the orchestrator. It
  validates the file, builds metadata, delegates the actual reading to
  :meth:`_parse`, and finally returns a fully populated :class:`Document`.
* :meth:`_parse` is the format-specific extension point implemented by
  subclasses.

This separation keeps validation, error handling and metadata wiring in one
place, while allowing parsers to focus solely on format-specific logic.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar, Dict, Optional, Tuple

from docflow.exceptions import ParsingError
from docflow.extractors import MetadataExtractor
from docflow.models import Document, DocumentType
from docflow.utils import PathLike, ensure_exists, get_extension, get_logger


class BaseParser(ABC):
    """Abstract base class for document parsers.

    Subclasses must declare:

    * :attr:`supported_extensions`: the file extensions handled by the parser.
    * :attr:`document_type`: the :class:`DocumentType` produced by the parser.
    * :meth:`_parse`: the format-specific parsing logic.
    """

    #: File extensions handled by the parser, including the leading dot.
    supported_extensions: ClassVar[Tuple[str, ...]] = ()

    #: The :class:`DocumentType` produced by the parser.
    document_type: ClassVar[DocumentType] = DocumentType.UNKNOWN

    def __init__(self, metadata_extractor: Optional[MetadataExtractor] = None) -> None:
        """Initialize the parser.

        Args:
            metadata_extractor: Optional metadata extractor. If ``None``, a
                default one is instantiated. Injecting the extractor makes it
                easier to mock the file system in tests.
        """
        self._metadata_extractor = metadata_extractor or MetadataExtractor()
        self._logger = get_logger(f"parsers.{self.__class__.__name__}")

    # ------------------------------------------------------------------ API

    @classmethod
    def can_parse(cls, path: PathLike) -> bool:
        """Return ``True`` if this parser can handle ``path``."""
        return get_extension(path) in cls.supported_extensions

    def parse_file(self, path: PathLike) -> Document:
        """Parse a file and return the resulting :class:`Document`.

        This is the public entry point. It enforces preconditions (file
        existence, supported extension) and wraps any unexpected parser
        failure in a :class:`ParsingError`.

        Args:
            path: Path to the file to parse.

        Returns:
            The parsed :class:`Document`.

        Raises:
            ParsingError: If parsing fails for any reason.
        """
        resolved = ensure_exists(path)

        if not self.can_parse(resolved):
            raise ParsingError(
                f"{self.__class__.__name__} cannot parse '{resolved.name}'. "
                f"Supported extensions: {self.supported_extensions}"
            )

        self._logger.info("Parsing %s", resolved.name)
        try:
            content, page_count, raw_text = self._parse(resolved)
        except ParsingError:
            raise
        except Exception as exc:  # noqa: BLE001 - re-raise as domain error
            raise ParsingError(
                f"Failed to parse '{resolved}': {exc}"
            ) from exc

        metadata = self._metadata_extractor.extract(
            resolved,
            page_count=page_count,
            file_type=self.document_type,
        )
        self._logger.debug("Finished parsing %s", resolved.name)
        return Document(metadata=metadata, content=content, raw_text=raw_text)

    # -------------------------------------------------------- Extension point

    @abstractmethod
    def _parse(self, path) -> Tuple[Dict, Optional[int], str]:
        """Format-specific parsing logic.

        Args:
            path: A validated, existing :class:`~pathlib.Path` pointing to the
                file to parse.

        Returns:
            A 3-tuple ``(content, page_count, raw_text)`` where:

            * ``content`` is a dictionary of parser-specific structured data,
            * ``page_count`` is the number of pages / sheets (or ``None``),
            * ``raw_text`` is a plain-text projection of the document.
        """


__all__ = ["BaseParser"]
