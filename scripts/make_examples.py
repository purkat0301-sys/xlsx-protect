#!/usr/bin/env python3
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
from xlsx_builder import build
EX = Path(__file__).resolve().parents[1] / "examples"
build(EX / "clean.xlsx", protected=False)
build(EX / "protected.xlsx", protected=True)
print("wrote", EX / "clean.xlsx", "and", EX / "protected.xlsx")
