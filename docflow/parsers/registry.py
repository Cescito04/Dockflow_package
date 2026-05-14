"""
Parser registry.

The :class:`ParserRegistry` decouples the orchestrator from concrete parser
implementations. New parsers can be added without modifying the core:
register them with the registry and they will automatically be picked up.

This is the *Open/Closed Principle* in practice — the registry is open for
extension (register more parsers) but closed for modification (the lookup
logic never changes).
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Type

from docflow.exceptions import FileNotSupportedError
from docflow.parsers.base_parser import BaseParser
from docflow.utils import PathLike, get_extension, get_logger


class ParserRegistry:
    """A registry mapping file extensions to :class:`BaseParser` classes."""

    def __init__(self) -> None:
        self._registry: Dict[str, Type[BaseParser]] = {}
        self._logger = get_logger("parsers.registry")

    def register(self, parser_cls: Type[BaseParser]) -> None:
        """Register a parser class for all of its supported extensions.

        Args:
            parser_cls: A :class:`BaseParser` subclass.

        Raises:
            ValueError: If ``parser_cls`` declares no supported extensions.
        """
        if not parser_cls.supported_extensions:
            raise ValueError(
                f"{parser_cls.__name__} must declare at least one supported extension"
            )

        for extension in parser_cls.supported_extensions:
            normalized = extension.lower()
            if normalized in self._registry:
                self._logger.debug(
                    "Overriding parser for '%s' (%s -> %s)",
                    normalized,
                    self._registry[normalized].__name__,
                    parser_cls.__name__,
                )
            self._registry[normalized] = parser_cls
        self._logger.debug(
            "Registered %s for extensions %s",
            parser_cls.__name__,
            parser_cls.supported_extensions,
        )

    def register_many(self, parser_classes: Iterable[Type[BaseParser]]) -> None:
        """Register several parsers in one call."""
        for parser_cls in parser_classes:
            self.register(parser_cls)

    def get_parser_class(self, path: PathLike) -> Type[BaseParser]:
        """Resolve the parser class for ``path`` based on its extension.

        Raises:
            FileNotSupportedError: If no parser is registered for the
                extension.
        """
        extension = get_extension(path)
        try:
            return self._registry[extension]
        except KeyError as exc:
            raise FileNotSupportedError(
                f"No parser registered for extension '{extension}'. "
                f"Supported: {sorted(self._registry.keys())}"
            ) from exc

    def supported_extensions(self) -> List[str]:
        """Return the sorted list of currently supported extensions."""
        return sorted(self._registry.keys())


__all__ = ["ParserRegistry"]
