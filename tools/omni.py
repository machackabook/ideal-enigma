#!/usr/bin/env python3
"""Repository checkout entry point for the OmniVoid command hub."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

if sys.argv[1:2] == ["serve"]:
    from runtime.omnivoid_web import main as serve_main
    raise SystemExit(serve_main(sys.argv[2:]))

from runtime.omnivoid import main

raise SystemExit(main())
