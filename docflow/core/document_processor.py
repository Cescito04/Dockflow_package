"""
Document processor — the main orchestrator of the package.

:class:`DocumentProcessor` is the public façade users interact with. Given a
file path, it:

1. Detects the document type from its extension.
2. Looks up the appropriate parser via the :class:`ParserRegistry`.
3. Delegates parsing and returns a fully populated :class:`Document`.

The processor depends on **abstractions**, not concrete parsers (Dependency
Inversion), which means new formats can be added by simply registering a new
parser on the registry — no changes to this class are needed.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, List, Optional

from docflow.models import Document
from docflow.parsers import ParserRegistry, build_default_registry
from docflow.utils import PathLike, get_logger, to_path


class DocumentProcessor:
    """High-level façade for parsing documents.

    Examples:
        Parse a single document with the default parsers::

            processor = DocumentProcessor()
            document = processor.process("report.pdf")
            print(document.metadata.file_name, document.metadata.page_count)

        Plug in a custom parser::

            registry = build_default_registry()
            registry.register(MyMarkdownParser)
            processor = DocumentProcessor(registry=registry)
    """

    def __init__(self, registry: Optional[ParserRegistry] = None) -> None:
        """Initialize the processor.

        Args:
            registry: Optional :class:`ParserRegistry`. If ``None``, a default
                registry containing the built-in parsers is used.
        """
        self._registry = registry or build_default_registry()
        self._logger = get_logger("core.processor")

    # ------------------------------------------------------------------ API

    @property
    def registry(self) -> ParserRegistry:
        """The underlying parser registry."""
        return self._registry

    def supported_extensions(self) -> List[str]:
        """Return the list of currently supported file extensions."""
        return self._registry.supported_extensions()

    def process(self, path: PathLike) -> Document:
        """Parse a single document.

        Args:
            path: Path to the file to parse.

        Returns:
            The parsed :class:`Document`.

        Raises:
            FileNotFoundDocFlowError: If the file does not exist.
            FileNotSupportedError: If no parser is registered for the file's
                extension.
            ParsingError: If parsing fails.
        """
        resolved = to_path(path)
        self._logger.info("Processing document: %s", resolved.name)
        parser_cls = self._registry.get_parser_class(resolved)
        parser = parser_cls()
        return parser.parse_file(resolved)

    def process_batch(self, paths: Iterable[PathLike]) -> List[Document]:
        """Parse multiple documents.

        Errors from individual documents are logged and the document is
        skipped, so a single bad file does not abort the whole batch.

        Args:
            paths: An iterable of file paths.

        Returns:
            The list of successfully parsed :class:`Document` instances.
        """
        results: List[Document] = []
        for path in paths:
            try:
                results.append(self.process(path))
            except Exception as exc:  # noqa: BLE001 - we want to keep going
                self._logger.error("Skipping '%s': %s", path, exc)
        return results

    def export_to_json(
        self,
        document: Document,
        output_path: PathLike,
        *,
        indent: int = 2,
    ) -> Path:
        """Export a parsed document to a JSON file.

        Args:
            document: The document to export.
            output_path: Where to write the JSON file.
            indent: JSON indentation (default ``2``).

        Returns:
            The resolved path of the written file.
        """
        resolved = to_path(output_path)
        resolved.parent.mkdir(parents=True, exist_ok=True)
        resolved.write_text(
            json.dumps(document.to_dict(), indent=indent, default=str, ensure_ascii=False),
            encoding="utf-8",
        )
        self._logger.info("Exported document to %s", resolved)
        return resolved


__all__ = ["DocumentProcessor"]
