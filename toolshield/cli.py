"""CLI entrypoint for ToolShield Mosaic."""
from __future__ import annotations

import sys

from toolshield.mosaic.__main__ import main as mosaic_main


def main(argv: list[str] | None = None) -> int:
    args = list(argv if argv is not None else sys.argv[1:])
    if args[:1] == ["mosaic"]:
        args = args[1:]
    return mosaic_main(args)


if __name__ == "__main__":
    raise SystemExit(main())
