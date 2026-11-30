> **Need to see which sheets and workbooks are marked as protected, without printing a password or a hash? Start here.**
> xlsx-protect lists `workbookProtection` and `sheetProtection` flags as they are stored in the file. It is a read-only inventory. It never prints a password, a hash, a salt, a spin count or an algorithm name.

<div align="center">

# xlsx-protect

**Which protection flags are set on this workbook, and on which sheets?**

[![CI](https://github.com/purkat0301-sys/xlsx-protect/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/xlsx-protect/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/protected.svg" alt="xlsx-protect listing workbook and sheet protection flags with no password material" width="900">

<sub>Real output on the made-up workbook in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

A template can still have sheet protection on, or a locked workbook structure, after the file looks ordinary. xlsx-protect prints the flags that are safe to show, so you can see what is locked before you hand the file on. It does not remove protection, and it does not recover a password.

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/xlsx-protect

xlsx-protect workbook.xlsx
xlsx-protect workbook.xlsx --format json
```

Exit 0 after a successful read. This is an inventory, not a pass/fail lint, and not a cracker. Exit 2 if the file cannot be read.

## What it reports

Workbook flags, when present: `lockStructure`, `lockWindows`, `lockRevision`.

Sheet flags, when present: `sheet`, `objects`, `scenarios`, `formatCells`, `formatColumns`, `formatRows`, `insertColumns`, `insertRows`, `insertHyperlinks`, `deleteColumns`, `deleteRows`, `selectLockedCells`, `selectUnlockedCells`, `sort`, `autoFilter`, `pivotTables`.

Values are printed as stored in the OOXML. Password, hash, salt, spin-count and algorithm attributes are dropped and are never written to the output.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/xlsx-protect
- run: xlsx-protect templates/*.xlsx
```

## Limitations

- Reads `.xlsx` / `.xlsm`. Not `.xls`, `.xlsb` or `.ods`. Encrypted files are refused.
- This tool does not unprotect a sheet, remove a password, or verify one. Existing removal tools are a different job.
- Flags that are omitted from the XML are not invented from OOXML defaults.
- Tested on made-up workbooks, not on a live shared-drive corpus.

## Compared with other options

A GitHub search on 2026-12-01 found several workbook-protection *removers*. xlsx-protect is the opposite job: a read-only inventory that refuses to print password material. Related: [xlsx-lists](https://github.com/purkat0301-sys/xlsx-lists), [xlsx-hidden](https://github.com/purkat0301-sys/xlsx-hidden), [xlsx-comments](https://github.com/purkat0301-sys/xlsx-comments).

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

## License

MIT, see [LICENSE](LICENSE).
