"""Tests for the parser registry — the extensibility hinge of the package."""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, Optional, Tuple

import pytest

from docflow.exceptions import FileNotSupportedError
from docflow.models import DocumentType
from docflow.parsers import BaseParser, ParserRegistry, build_default_registry


class _DummyParser(BaseParser):
    supported_extensions: ClassVar[Tuple[str, ...]] = (".dummy",)
    document_type: ClassVar[DocumentType] = DocumentType.UNKNOWN

    def _parse(self, path: Path) -> Tuple[Dict, Optional[int], str]:
        return {"echo": path.name}, None, "dummy"


class TestParserRegistry:
    def test_default_registry_supports_built_ins(self) -> None:
        registry = build_default_registry()
        supported = registry.supported_extensions()
        assert {".pdf", ".docx", ".xlsx"}.issubset(set(supported))

    def test_register_custom_parser(self, tmp_path: Path) -> None:
        registry = ParserRegistry()
        registry.register(_DummyParser)
        assert ".dummy" in registry.supported_extensions()
        assert registry.get_parser_class("file.dummy") is _DummyParser

    def test_unknown_extension_raises(self) -> None:
        registry = ParserRegistry()
        registry.register(_DummyParser)
        with pytest.raises(FileNotSupportedError):
            registry.get_parser_class("file.unknown")

    def test_register_rejects_empty_extensions(self) -> None:
        class _NoExtParser(_DummyParser):
            supported_extensions: ClassVar[Tuple[str, ...]] = ()

        with pytest.raises(ValueError):
            ParserRegistry().register(_NoExtParser)

    def test_custom_parser_runs_through_base_pipeline(self, tmp_path: Path) -> None:
        registry = ParserRegistry()
        registry.register(_DummyParser)
        target = tmp_path / "thing.dummy"
        target.write_text("hello")

        parser = registry.get_parser_class(target)()
        document = parser.parse_file(target)
        assert document.content["echo"] == "thing.dummy"
        assert document.raw_text == "dummy"
