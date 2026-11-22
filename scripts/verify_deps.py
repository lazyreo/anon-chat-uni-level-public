"""Fast check that Kurigram is installed without a standalone pyrogram wheel."""
from __future__ import annotations

import importlib.metadata as metadata
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


def main() -> int:
    names = {d.metadata["Name"].lower() for d in metadata.distributions()}
    if "pyrogram" in names:
        print("FAIL: PyPI package 'pyrogram' is installed alongside Kurigram.", file=sys.stderr)
        return 1

    if "kurigram" not in names:
        print("FAIL: missing kurigram", file=sys.stderr)
        return 1
    print(f"OK kurigram {metadata.version('kurigram')}")

    if "pyromod" in names:
        print("FAIL: pyromod should not be installed (use Bot.ask instead).", file=sys.stderr)
        return 1

    from pyrogram.client import Client  # noqa: F401

    from app import Bot

    Bot()
    print("OK Bot()")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())