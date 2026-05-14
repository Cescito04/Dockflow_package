"""
DocFlow — Modular Python package for document processing.

DocFlow provides a clean, extensible architecture for parsing heterogeneous
documents (Excel, Word, PDF, ...) and extracting their content and metadata
in a unified form.

Typical usage::

    from docflow import DocumentProcessor

    processor = DocumentProcessor()
    document = processor.process("path/to/file.pdf")

    print(document.metadata.file_name)
    print(document.raw_text[:200])
"""

from docflow.core import DocumentProcessor
from docflow.exceptions import (
    DocFlowError,
    FileNotFoundDocFlowError,
    FileNotSupportedError,
    MetadataExtractionError,
    ParsingError,
)
from docflow.extractors import MetadataExtractor
from docflow.models import Document, DocumentMetadata, DocumentType
from docflow.parsers import (
    BaseParser,
    ExcelParser,
    ParserRegistry,
    PdfParser,
    WordParser,
    build_default_registry,
)
from docflow.utils import configure_default_logging, get_logger

__version__ = "0.1.0"

__all__ = [
    # Core
    "DocumentProcessor",
    # Models
    "Document",
    "DocumentMetadata",
    "DocumentType",
    # Parsers
    "BaseParser",
    "ExcelParser",
    "ParserRegistry",
    "PdfParser",
    "WordParser",
    "build_default_registry",
    # Extractors
    "MetadataExtractor",
    # Exceptions
    "DocFlowError",
    "FileNotFoundDocFlowError",
    "FileNotSupportedError",
    "MetadataExtractionError",
    "ParsingError",
    # Utils
    "configure_default_logging",
    "get_logger",
    # Version
    "__version__",
]
