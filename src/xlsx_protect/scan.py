"""List workbook and sheet protection flags in an xlsx.

Password, hash, salt, spin-count and algorithm attributes are never
returned, even if they are present in the file.
"""
from __future__ import annotations

import zipfile
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET

# Flags that are safe to print. Anything else, including password material,
# is dropped.
SAFE_WORKBOOK = ("lockStructure", "lockWindows", "lockRevision")
SAFE_SHEET = (
    "sheet",
    "objects",
    "scenarios",
    "formatCells",
    "formatColumns",
    "formatRows",
    "insertColumns",
    "insertRows",
    "insertHyperlinks",
    "deleteColumns",
    "deleteRows",
    "selectLockedCells",
    "selectUnlockedCells",
    "sort",
    "autoFilter",
    "pivotTables",
)
SECRET_ATTRS = frozenset(
    {
        "password",
        "hashvalue",
        "saltvalue",
        "spincount",
        "algorithmname",
        "workbookpassword",
        "revisionspassword",
    }
)


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def is_secret_attr(name: str) -> bool:
    key = name.lower().replace("-", "").replace("_", "")
    if key in SECRET_ATTRS:
        return True
    if key.startswith("crypt"):
        return True
    return False


def safe_attrs(attrs: dict[str, str], allowed: tuple[str, ...]) -> dict[str, str]:
    allow = {a.lower(): a for a in allowed}
    out: dict[str, str] = {}
    for raw_key, value in attrs.items():
        if is_secret_attr(raw_key):
            continue
        key = raw_key.split("}")[-1]
        if is_secret_attr(key):
            continue
        canon = allow.get(key.lower())
        if canon is None:
            continue
        out[canon] = value
    return out


def _format_flags(flags: dict[str, str]) -> str:
    if not flags:
        return "(no safe flags present)"
    return " ".join(f"{k}={v}" for k, v in flags.items())


@dataclass(frozen=True)
class Finding:
    target: str  # workbook or sheet name
    kind: str  # workbook or sheet
    flags: dict[str, str]

    def line(self) -> str:
        return f"{self.target}: {self.kind}: {_format_flags(self.flags)}"


def _sheet_targets(zf: zipfile.ZipFile) -> dict[str, str]:
    try:
        data = zf.read("xl/_rels/workbook.xml.rels")
    except KeyError:
        return {}
    root = ET.fromstring(data)
    out: dict[str, str] = {}
    for rel in root:
        if _local(rel.tag) != "Relationship":
            continue
        rid = rel.attrib.get("Id") or rel.attrib.get("id") or ""
        target = rel.attrib.get("Target") or ""
        typ = rel.attrib.get("Type") or ""
        if "worksheet" not in typ and not target.startswith("worksheets/"):
            continue
        if target.startswith("/"):
            path = target.lstrip("/")
        else:
            path = "xl/" + target.lstrip("./")
        out[rid] = path
    return out


def scan(path: Path) -> list[Finding]:
    path = Path(path)
    if not zipfile.is_zipfile(path):
        raise ValueError(f"{path}: not a zip/xlsx file")
    with zipfile.ZipFile(path) as zf:
        names = set(zf.namelist())
        if "EncryptedPackage" in names:
            raise ValueError(f"{path}: encrypted workbooks are refused")
        if "xl/workbook.xml" not in names:
            raise ValueError(f"{path}: no xl/workbook.xml")
        rels = _sheet_targets(zf)
        wb = ET.fromstring(zf.read("xl/workbook.xml"))
        findings: list[Finding] = []
        for el in wb.iter():
            if _local(el.tag) == "workbookProtection":
                flags = safe_attrs(dict(el.attrib), SAFE_WORKBOOK)
                findings.append(Finding("workbook", "workbook", flags))
        sheets: list[tuple[str, str]] = []
        for el in wb.iter():
            if _local(el.tag) == "sheet":
                name = el.attrib.get("name") or ""
                rid = (
                    el.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
                    or el.attrib.get("id")
                    or ""
                )
                sheets.append((name, rels.get(rid, "")))
        for name, target in sheets:
            if not target or target not in names:
                continue
            root = ET.fromstring(zf.read(target))
            for el in root.iter():
                if _local(el.tag) != "sheetProtection":
                    continue
                flags = safe_attrs(dict(el.attrib), SAFE_SHEET)
                findings.append(Finding(name, "sheet", flags))
        return findings
