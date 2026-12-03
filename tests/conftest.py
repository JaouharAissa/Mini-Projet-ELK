"""Pytest configuration and fixtures."""
import pytest
import sys
from pathlib import Path

# Add webapp to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "webapp"))
