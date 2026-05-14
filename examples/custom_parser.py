"""
Extending DocFlow: register a custom parser without touching the core.

This example shows how to support a new file format (``.txt``) by writing a
small :class:`BaseParser` subclass and registering it on a
:class:`ParserRegistry`. The :class:`DocumentProcessor` picks it up
automatically.

Run from the project root::

    python examples/custom_parser.py path/to/file.txt
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import ClassVar, Dict, Optional, Tuple

from docflow import (
    BaseParser,
    DocumentProcessor,
    DocumentType,
    build_default_registry,
    configure_default_logging,
)


class PlainTextParser(BaseParser):
    """A minimal parser for plain-text files."""

    supported_extensions: ClassVar[Tuple[str, ...]] = (".txt",)
    document_type: ClassVar[DocumentType] = DocumentType.UNKNOWN

    def _parse(self, path: Path) -> Tuple[Dict[str, object], Optional[int], str]:
        text = path.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        content = {
            "lines": lines,
            "line_count": len(lines),
        }
        return content, None, text


def main(file_path: str) -> None:
    configure_default_logging()

    registry = build_default_registry()
    registry.register(PlainTextParser)

    processor = DocumentProcessor(registry=registry)
    document = processor.process(file_path)

    print(f"File: {document.metadata.file_name}")
    print(f"Lines: {document.content['line_count']}")
    print("Preview:")
    print(document.raw_text[:200])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python examples/custom_parser.py <path-to-text-file>")
        sys.exit(1)
    main(sys.argv[1])
