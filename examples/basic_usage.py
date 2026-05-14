"""
Basic example: parse a single document and print its metadata + a preview.

Run from the project root::

    python examples/basic_usage.py path/to/file.pdf
"""

from __future__ import annotations

import sys
from pathlib import Path

from docflow import DocumentProcessor, configure_default_logging


def main(file_path: str) -> None:
    configure_default_logging()
    processor = DocumentProcessor()

    document = processor.process(file_path)

    print("=" * 60)
    print("METADATA")
    print("=" * 60)
    for key, value in document.metadata.to_dict().items():
        print(f"  {key:<18}: {value}")

    print()
    print("=" * 60)
    print("CONTENT PREVIEW (first 500 characters of raw text)")
    print("=" * 60)
    preview = document.raw_text[:500]
    print(preview if preview else "<no extractable text>")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python examples/basic_usage.py <path-to-document>")
        sys.exit(1)
    main(sys.argv[1])
