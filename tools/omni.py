#!/usr/bin/env python3
"""Repository checkout entry point for the OmniVoid command hub."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from runtime.omnivoid import main

raise SystemExit(main())
