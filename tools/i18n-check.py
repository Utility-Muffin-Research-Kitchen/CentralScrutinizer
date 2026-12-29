#!/usr/bin/env python3
"""Validate translation keys used by the C and Web sources."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# The Chinese table also carries the full key list, so it must be complete. The
# other languages may miss up to 10%: a missing string shows in English.
KEY_LANG = "zh_CN"
POT = ROOT / "i18n" / "central-scrutinizer.pot"


def decode(value: str) -> str:
    return value.replace("\\n", "\n").replace("\\t", "\t")


def load_tsv(path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#") and "\t" in line:
            key, value = line.split("\t", 1)
            rows.append((decode(key), decode(value)))
    return rows

def load_po(path):
    entries = []
    for block in path.read_text(encoding="utf-8").split("\n\n"):
        mid = re.search(r'^msgid "(.*)"$', block, re.M)
        mstr = re.search(r'^msgstr "(.*)"$', block, re.M)
        if mid and mstr and mid.group(1):
            entries.append((decode(mid.group(1)), decode(mstr.group(1)), "#, fuzzy" in block))
    return entries

def fmt_sig(value):
    return tuple(re.findall(r'%(?:[-+ #0-9.*\']*)(?:h|l|L|q|j|z|t)?[A-Za-z]', value))


def check_language(lang, source_keys):
    rows = load_tsv(ROOT / "i18n" / f"{lang}.tsv")
    po_path = ROOT / "i18n" / f"{lang}.po"
    json_path = ROOT / "web" / "src" / "i18n" / f"{lang}.json"
    keys = [key for key, _ in rows]
    available = set(keys)
    errors = []

    for key, count in Counter(keys).items():
        if count > 1:
            errors.append(f"duplicate TSV key: {key}")
    for key, value in rows:
        if not value:
            errors.append(f"empty translation: {key}")

    if po_path.exists() and POT.exists():
        po_entries = load_po(po_path)
        pot_keys = {decode(m.group(1)) for m in re.finditer(r'^msgid "((?:[^"\\]|\\.)*)"$', POT.read_text(encoding="utf-8"), re.M) if m.group(1)}
        seen = Counter(key for key, _, _ in po_entries)
        errors.extend(f"duplicate PO key: {key}" for key, count in seen.items() if count > 1)
        errors.extend(f"orphan PO key: {key}" for key, _, _ in po_entries if key not in pot_keys)
        errors.extend(f"PO placeholder mismatch: {key}" for key, value, _ in po_entries if key in pot_keys and value and fmt_sig(key) != fmt_sig(value))
        reviewed = sum(bool(value) and not fuzzy for key, value, fuzzy in po_entries if key in pot_keys)
        if reviewed * 100 // max(1, len(pot_keys)) < 90:
            errors.append("PO reviewed coverage is below 90%")
        po_map = {key: value for key, value, _ in po_entries if key}
        errors.extend(f"TSV/PO mismatch: {key}" for key, value in rows if po_map.get(key) != value)

    if lang == KEY_LANG:
        errors.extend(f"missing translation: {key}" for key in sorted(source_keys - available))

    if not json_path.exists() or json.loads(json_path.read_text(encoding="utf-8")) != dict(rows):
        errors.append("Web JSON differs from TSV; run make i18n-web-json")
    return len(available), [f"{lang}: {error}" for error in errors]


def main() -> int:
    c_text = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in (ROOT / "src").glob("*.c"))
    source_keys = {
        decode(key)
        for key in re.findall(r'CS_T\("((?:[^"\\]|\\.)*)"\)', c_text)
    }
    web_text = "\n".join(path.read_text(encoding="utf-8") for path in list((ROOT / "web" / "src").rglob("*.tsx")) + list((ROOT / "web" / "src").rglob("*.ts")))
    source_keys |= set(re.findall(r'\bt\(\s*["\']([^"\']+)["\']\s*\)', web_text))

    failed = False
    for tsv in sorted((ROOT / "i18n").glob("*.tsv")):
        count, errors = check_language(tsv.stem, source_keys)
        if errors:
            print("\n".join(errors), file=sys.stderr)
            failed = True
        else:
            print(f"i18n check passed: {tsv.stem}, {count} keys")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
