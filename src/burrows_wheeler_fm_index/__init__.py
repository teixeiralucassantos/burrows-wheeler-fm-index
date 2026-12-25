"""Burrows-Wheeler transform with an FM-index for substring search, built from scratch."""

from .bwt import FMIndex, burrows_wheeler_transform

__version__ = "0.1.0"

__all__ = ["FMIndex", "burrows_wheeler_transform"]
