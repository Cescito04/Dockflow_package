"""
Batch example: process a folder of mixed documents and export each as JSON.

Run from the project root::

    python examples/batch_processing.py path/to/folder

The script:

1. Iterates over every file in the input folder.
2. Skips files whose extension is not supported.
3. Writes the parsed result to ``./output/<original-name>.json``.
"""

from __future__ import annotations

import sys
from pathlib import Path

from docflow import DocumentProcessor, configure_default_logging


def main(folder: str) -> None:
    configure_default_logging()
    folder_path = Path(folder)
    if not folder_path.is_dir():
        raise SystemExit(f"Not a directory: {folder_path}")

    processor = DocumentProcessor()
    supported = set(processor.supported_extensions())
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    files = [
        f for f in folder_path.iterdir()
        if f.is_file() and f.suffix.lower() in supported
    ]
    print(f"Found {len(files)} supported file(s) in {folder_path}")

    documents = processor.process_batch(files)
    for document in documents:
        out_file = output_dir / f"{Path(document.metadata.file_name).stem}.json"
        processor.export_to_json(document, out_file)
        print(f"  ✓ {document.metadata.file_name} → {out_file}")

    print(f"\nDone. {len(documents)} document(s) exported to '{output_dir}/'.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python examples/batch_processing.py <folder>")
        sys.exit(1)
    main(sys.argv[1])
