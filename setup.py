"""
Compatibility shim for tools that still expect a ``setup.py``.

All project metadata lives in :file:`pyproject.toml`. This file exists only
so that ``pip install -e .`` works on older environments and so that some
legacy tooling can introspect the package.
"""

from setuptools import setup

setup()
