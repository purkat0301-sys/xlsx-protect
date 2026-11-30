# How xlsx-protect was checked

The example workbooks are built by `scripts/make_examples.py` from a small zip/XML writer in `tests/xlsx_builder.py`. They are not files saved by Excel. The fixtures do not include password, hash, salt, spin-count or algorithm attributes, so those strings cannot appear in the example files.

- `examples/clean.xlsx` has no protection elements. CI requires a report of zero protections.
- `examples/protected.xlsx` has `workbookProtection` with `lockStructure` and `lockWindows`, and `sheetProtection` on the Orders sheet only. The unit tests require those flags, and CI diffs the full output. The CLI test also asserts that password-material names are absent from the JSON.
- A unit test of `safe_attrs` drops secret attribute names if they are supplied in memory; those values are not written to any fixture.
- Encrypted packages are refused.

This is a structural read of the OOXML protection elements. It is not a password recovery tool.
