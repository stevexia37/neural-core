#!/usr/bin/env python3
"""CLI entry point for neural_core package."""
import sys
import os

# Ensure package path is available when run directly
if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from neural_core.cli import main

if __name__ == "__main__":
    main()
