"""Legacy setuptools entrypoint; configuration lives in pyproject.toml."""

from setuptools import setup

# Kept for callers that import setup.VERSION.
VERSION = "v0.20.0"

setup()
