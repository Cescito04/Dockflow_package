"""Public exception surface for DocFlow."""

from docflow.exceptions.errors import (
    DocFlowError,
    FileNotFoundDocFlowError,
    FileNotSupportedError,
    MetadataExtractionError,
    ParsingError,
)

__all__ = [
    "DocFlowError",
    "FileNotFoundDocFlowError",
    "FileNotSupportedError",
    "MetadataExtractionError",
    "ParsingError",
]
