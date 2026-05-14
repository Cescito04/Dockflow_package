"""
Centralized logging configuration for DocFlow.

The package exposes a single :func:`get_logger` helper that returns a properly
namespaced logger. Library code should never call ``logging.basicConfig`` —
that is the application's responsibility. We do, however, attach a
``NullHandler`` to the root ``docflow`` logger to silence "no handlers could
be found" warnings when DocFlow is used as a library.
"""

from __future__ import annotations

import logging
from typing import Optional

_ROOT_LOGGER_NAME = "docflow"

# Attach a NullHandler so library users don't see "No handlers" warnings.
logging.getLogger(_ROOT_LOGGER_NAME).addHandler(logging.NullHandler())


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """Return a logger namespaced under ``docflow``.

    Args:
        name: Optional sub-namespace. If ``None``, the root ``docflow`` logger
            is returned. Otherwise the logger ``docflow.<name>`` is returned.

    Returns:
        A configured :class:`logging.Logger` instance.
    """
    if name is None or name == _ROOT_LOGGER_NAME:
        return logging.getLogger(_ROOT_LOGGER_NAME)
    return logging.getLogger(f"{_ROOT_LOGGER_NAME}.{name}")


def configure_default_logging(level: int = logging.INFO) -> None:
    """Convenience helper to enable console logging for scripts and examples.

    This is intended for end-user scripts (examples, CLI) — *not* for library
    code. It is idempotent: calling it multiple times does not stack handlers.

    Args:
        level: The logging level to apply.
    """
    root = logging.getLogger(_ROOT_LOGGER_NAME)
    root.setLevel(level)

    # Avoid duplicating handlers if called more than once.
    if any(isinstance(h, logging.StreamHandler) for h in root.handlers):
        return

    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    root.addHandler(handler)


__all__ = ["get_logger", "configure_default_logging"]
