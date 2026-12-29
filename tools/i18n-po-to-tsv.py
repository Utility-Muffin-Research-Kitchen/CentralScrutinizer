#!/usr/bin/env python3
"""Generate a language's runtime TSV table from a contributed PO file.

usage: tools/i18n-po-to-tsv.py fr_FR
"""
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
if len(sys.argv) != 2:
    raise SystemExit(__doc__)
lang = sys.argv[1]


def unescape(value):
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), value)


def esc(value):
    return value.replace("\n", "\\n").replace("\t", "\\t")


rows = []
for block in (root / f"i18n/{lang}.po").read_text(encoding="utf-8").split("\n\n"):
    key = re.search(r'^msgid "(.*)"$', block, re.M)
    value = re.search(r'^msgstr "(.*)"$', block, re.M)
    if key and value and key.group(1) and value.group(1) and "#, fuzzy" not in block:
        rows.append(f"{esc(unescape(key.group(1)))}\t{esc(unescape(value.group(1)))}")
(root / f"i18n/{lang}.tsv").write_text(f"# CentralScrutinizer {lang}\n" + "\n".join(rows) + "\n", encoding="utf-8")
print(f"i18n/{lang}.tsv: {len(rows)} entries")
