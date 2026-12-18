# SPDX-License-Identifier: MIT
"""Generate one real artifact from every NorthCreate module."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from northcreate.cli import _demo

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "northcreate-demo"
    print("\n".join(_demo(out)))
