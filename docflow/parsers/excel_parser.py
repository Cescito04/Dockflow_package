"""
Excel parser.

Reads ``.xlsx`` / ``.xls`` / ``.xlsm`` files into a dictionary of
:class:`pandas.DataFrame` instances, one per sheet, and produces a textual
projection of all sheets for downstream text-based processing.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, ClassVar, Dict, List, Optional, Tuple

import pandas as pd

from docflow.exceptions import ParsingError
from docflow.models import DocumentType
from docflow.parsers.base_parser import BaseParser


class ExcelParser(BaseParser):
    """Parser for Microsoft Excel files."""

    supported_extensions: ClassVar[Tuple[str, ...]] = (".xlsx", ".xls", ".xlsm")
    document_type: ClassVar[DocumentType] = DocumentType.EXCEL

    def _parse(self, path: Path) -> Tuple[Dict[str, Any], Optional[int], str]:
        try:
            excel_file = pd.ExcelFile(path)
        except Exception as exc:  # noqa: BLE001
            raise ParsingError(f"Could not open Excel file '{path}': {exc}") from exc

        sheet_names: List[str] = list(excel_file.sheet_names)
        self._logger.debug("Found %d sheet(s) in %s", len(sheet_names), path.name)

        sheets: Dict[str, pd.DataFrame] = {}
        text_chunks: List[str] = []
        for sheet_name in sheet_names:
            df = excel_file.parse(sheet_name)
            sheets[sheet_name] = df
            text_chunks.append(f"# Sheet: {sheet_name}\n{df.to_string(index=False)}")

        content: Dict[str, Any] = {
            "sheet_names": sheet_names,
            "sheets": sheets,
        }
        raw_text = "\n\n".join(text_chunks)
        return content, len(sheet_names), raw_text


__all__ = ["ExcelParser"]
