from pathlib import Path
from xlsx_protect.scan import SECRET_ATTRS, SAFE_SHEET, safe_attrs, scan

EX = Path(__file__).resolve().parents[1] / "examples"


def test_clean():
    assert scan(EX / "clean.xlsx") == []


def test_protected():
    findings = scan(EX / "protected.xlsx")
    kinds = [f.kind for f in findings]
    assert kinds == ["workbook", "sheet"]
    book = findings[0]
    assert book.target == "workbook"
    assert book.flags == {"lockStructure": "1", "lockWindows": "1"}
    sheet = findings[1]
    assert sheet.target == "Orders"
    assert sheet.flags["sheet"] == "1"
    assert sheet.flags["selectUnlockedCells"] == "0"
    assert "Notes" not in {f.target for f in findings}


def test_secret_attrs_are_dropped():
    raw = {
        "sheet": "1",
        "hashValue": "should-not-leak",
        "password": "should-not-leak",
        "saltValue": "should-not-leak",
        "spinCount": "100000",
        "algorithmName": "SHA-512",
    }
    out = safe_attrs(raw, SAFE_SHEET)
    assert out == {"sheet": "1"}
    blob = " ".join(out.keys()) + " ".join(out.values())
    for name in SECRET_ATTRS:
        assert name not in blob.lower().replace("_", "")
    assert "should-not-leak" not in blob
