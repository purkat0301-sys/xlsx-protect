# Changelog

## 0.1.0 - 2026-12-01

- List `workbookProtection` and `sheetProtection` flags in an `.xlsx` / `.xlsm`.
- Password, hash, salt, spin-count and algorithm attributes are never printed. `--format json`. Exit 0 after a successful read (this is an inventory). Encrypted workbooks are refused.
- Zero runtime dependencies. Tests and example outputs are checked on Python 3.10-3.13.
