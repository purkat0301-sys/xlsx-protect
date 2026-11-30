import json
from pathlib import Path
from xlsx_protect.cli import main

EX = Path(__file__).resolve().parents[1] / "examples"

FORBIDDEN = ("password", "hashValue", "saltValue", "spinCount", "algorithmName")


def test_clean():
    assert main([str(EX / "clean.xlsx")]) == 0


def test_protected(capsys):
    assert main([str(EX / "protected.xlsx"), "--format", "json"]) == 0
    out = capsys.readouterr().out
    data = json.loads(out)
    assert data["workbook"] == 1
    assert data["sheets"] == 1
    lower = out.lower()
    for name in FORBIDDEN:
        assert name.lower() not in lower


def test_missing():
    assert main(["/no/file.xlsx"]) == 2
