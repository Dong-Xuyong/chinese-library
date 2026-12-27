#!/usr/bin/env python3
"""Fail unless every character in characters.json has a mnemonic and emojis."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CHARACTERS = REPO / "data" / "characters.json"
MEMORY = REPO / "data" / "character-memory.json"


def main() -> int:
    chars = json.loads(CHARACTERS.read_text(encoding="utf-8")).get("characters") or {}
    memory = json.loads(MEMORY.read_text(encoding="utf-8")).get("characters") or {}
    total = len(chars)
    missing_entry = []
    missing_mnemonic = []
    missing_meaning_emoji = []
    missing_part_emoji = []

    for ch, entry in chars.items():
        rec = memory.get(ch)
        if not rec:
            missing_entry.append(ch)
            continue
        if not str(rec.get("mnemonic") or "").strip():
            missing_mnemonic.append(ch)
        if not str(rec.get("meaningEmoji") or "").strip():
            missing_meaning_emoji.append(ch)
        part_emojis = rec.get("partEmojis") or {}
        parts = (entry.get("composition") or {}).get("parts") or []
        glyphs = [p.get("char") for p in parts if p.get("char")]
        if not glyphs:
            glyphs = [ch]
        for glyph in glyphs:
            if not str(part_emojis.get(glyph) or "").strip():
                missing_part_emoji.append(f"{ch}:{glyph}")

    with_mnemonic = total - len(missing_entry) - len(missing_mnemonic)
    with_meaning_emoji = total - len(missing_entry) - len(missing_meaning_emoji)
    with_part_emojis = total - len(missing_entry) - len({item.split(":")[0] for item in missing_part_emoji})

    print(f"character set: {total}")
    print(f"memory records: {len(memory)}")
    print(f"mnemonics: {with_mnemonic}/{total}")
    print(f"meaning emojis: {with_meaning_emoji}/{total}")
    print(f"component emojis: {with_part_emojis}/{total}")

    failed = missing_entry or missing_mnemonic or missing_meaning_emoji or missing_part_emoji
    if failed:
        if missing_entry:
            print("missing records: " + "".join(missing_entry[:80]), file=sys.stderr)
        if missing_mnemonic:
            print("missing mnemonics: " + "".join(missing_mnemonic[:80]), file=sys.stderr)
        if missing_meaning_emoji:
            print("missing meaning emojis: " + "".join(missing_meaning_emoji[:80]), file=sys.stderr)
        if missing_part_emoji:
            print("missing component emojis: " + " ".join(missing_part_emoji[:80]), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
