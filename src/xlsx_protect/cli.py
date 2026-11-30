"""Command line for xlsx-protect."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .scan import scan


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="xlsx-protect",
        description="List workbook and sheet protection flags in an .xlsx, without printing a password or a hash.",
    )
    p.add_argument("--version", action="version", version=f"xlsx-protect {__version__}")
    p.add_argument("file")
    p.add_argument("--format", choices=("text", "json"), default="text")
    a = p.parse_args(argv)
    try:
        findings = scan(Path(a.file))
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    books = sum(1 for f in findings if f.kind == "workbook")
    sheets = sum(1 for f in findings if f.kind == "sheet")
    if a.format == "json":
        json.dump(
            {
                "protections": len(findings),
                "workbook": books,
                "sheets": sheets,
                "findings": [f.__dict__ for f in findings],
            },
            sys.stdout,
            indent=2,
        )
        sys.stdout.write("\n")
    else:
        print(f"{len(findings)} protection(s): {books} workbook, {sheets} sheet(s)")
        for f in findings:
            print(f"  {f.line()}")
    return 0
