"""
File system helpers used across the package.

These helpers centralize the small but recurring operations (existence checks,
extension resolution, size queries) so that parsers and the orchestrator do
not duplicate this logic.
"""

from __future__ import annotations

from pathlib import Path
from typing import Union

from docflow.exceptions import FileNotFoundDocFlowError
from docflow.models import DocumentType

PathLike = Union[str, Path]


def to_path(path: PathLike) -> Path:
    """Coerce a string or :class:`~pathlib.Path` into an absolute ``Path``.

    Args:
        path: The path to normalize.

    Returns:
        A resolved, absolute :class:`~pathlib.Path` instance.
    """
    return Path(path).expanduser().resolve()


def ensure_exists(path: PathLike) -> Path:
    """Validate that a file exists and return its normalized :class:`Path`.

    Args:
        path: Path to the file.

    Returns:
        The normalized path.

    Raises:
        FileNotFoundDocFlowError: If the file does not exist or is not a file.
    """
    resolved = to_path(path)
    if not resolved.exists():
        raise FileNotFoundDocFlowError(f"File does not exist: {resolved}")
    if not resolved.is_file():
        raise FileNotFoundDocFlowError(f"Path is not a regular file: {resolved}")
    return resolved


def get_extension(path: PathLike) -> str:
    """Return the lowercase extension of ``path`` including the leading dot."""
    return to_path(path).suffix.lower()


def detect_document_type(path: PathLike) -> DocumentType:
    """Infer the :class:`DocumentType` from a file's extension."""
    return DocumentType.from_extension(get_extension(path))


def get_file_size(path: PathLike) -> int:
    """Return the size of the file in bytes."""
    return ensure_exists(path).stat().st_size


__all__ = [
    "PathLike",
    "to_path",
    "ensure_exists",
    "get_extension",
    "detect_document_type",
    "get_file_size",
]
