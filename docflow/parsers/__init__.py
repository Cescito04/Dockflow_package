"""Document parsers exposed by DocFlow."""

from docflow.parsers.base_parser import BaseParser
from docflow.parsers.excel_parser import ExcelParser
from docflow.parsers.pdf_parser import PdfParser
from docflow.parsers.registry import ParserRegistry
from docflow.parsers.word_parser import WordParser

#: Built-in parsers shipped with the package. New parsers can be added by
#: registering them on a :class:`ParserRegistry`.
DEFAULT_PARSERS = (ExcelParser, WordParser, PdfParser)


def build_default_registry() -> ParserRegistry:
    """Build a :class:`ParserRegistry` pre-populated with the default parsers."""
    registry = ParserRegistry()
    registry.register_many(DEFAULT_PARSERS)
    return registry


__all__ = [
    "BaseParser",
    "DEFAULT_PARSERS",
    "ExcelParser",
    "ParserRegistry",
    "PdfParser",
    "WordParser",
    "build_default_registry",
]
