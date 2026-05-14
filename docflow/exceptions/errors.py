"""
Custom exception hierarchy for DocFlow.

All exceptions raised by the package inherit from :class:`DocFlowError`, so
consumers can catch the entire family with a single ``except`` clause while
still being able to discriminate between specific failure modes.
"""

from __future__ import annotations


class DocFlowError(Exception):
    """Base class for all DocFlow exceptions."""


class FileNotSupportedError(DocFlowError):
    """Raised when a file extension has no registered parser."""


class FileNotFoundDocFlowError(DocFlowError):
    """Raised when the requested file cannot be located on disk."""


class ParsingError(DocFlowError):
    """Raised when a parser fails to read or interpret a document."""


class MetadataExtractionError(DocFlowError):
    """Raised when metadata cannot be derived from a file."""


__all__ = [
    "DocFlowError",
    "FileNotSupportedError",
    "FileNotFoundDocFlowError",
    "ParsingError",
    "MetadataExtractionError",
]
