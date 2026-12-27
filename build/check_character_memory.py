#!/usr/bin/env python3
"""Fail unless every character has a real mnemonic, fitting emojis, and usable component glosses."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CHARACTERS = REPO / "data" / "characters.json"
MEMORY = REPO / "data" / "character-memory.json"
LEXICON = REPO / "data" / "component-lexicon.json"

PLACEHOLDERS = {"🈶", "🔹", "🏷️", "✳️"}
TEMPLATE_PHRASES = [
    "name each piece",
    "together they cue",
    "is only a sound cue",
    "in view for",
    "hints at the sound",
    "lock in",
    "as the whole of",
    "as the clue to",
    "in one picture",
    "the standout piece",
    "one picture is enough",
    "in your mind and label",
    "then name the whole",
    "remember ",
    "that way",
    "is the right side",
    "is the left side",
]
CAPITAL_PINYIN = re.compile(
    r"\b[A-Z][a-zü]*[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]"
)


def main() -> int:
    chars = json.loads(CHARACTERS.read_text(encoding="utf-8")).get("characters") or {}
    memory_doc = json.loads(MEMORY.read_text(encoding="utf-8"))
    memory = memory_doc.get("characters") or memory_doc
    lexicon = json.loads(LEXICON.read_text(encoding="utf-8"))
    total = len(chars)

    missing_entry = []
    missing_mnemonic = []
    missing_meaning_emoji = []
    placeholder_emoji = []
    template_hits = []
    capital_pinyin = []
    bad_component = []
    bad_highlight = []
    bad_display = []

    for ch, entry in chars.items():
        rec = memory.get(ch)
        if not rec:
            missing_entry.append(ch)
            continue
        mnemonic = str(rec.get("mnemonic") or "").strip()
        emoji = str(rec.get("meaningEmoji") or "").strip()
        if not mnemonic:
            missing_mnemonic.append(ch)
        if not emoji:
            missing_meaning_emoji.append(ch)
        elif emoji in PLACEHOLDERS:
            placeholder_emoji.append(f"{ch}:meaning")
        low = mnemonic.lower()
        for phrase in TEMPLATE_PHRASES:
            if phrase in low:
                template_hits.append(f"{ch}:{phrase.strip()}")
                break
        if CAPITAL_PINYIN.search(mnemonic):
            capital_pinyin.append(ch)

        highlights = rec.get("highlights") or []
        haystack = f"{mnemonic} {rec.get('displayMeaning') or ''} {entry.get('meaning') or ''}".lower()
        if not (2 <= len(highlights) <= 4):
            bad_highlight.append(f"{ch}:count")
        for term in highlights:
            raw = str(term or "").strip()
            ascii_short = raw.isascii() and len(raw) < 2
            if not raw or ascii_short or raw.lower() in {"phonetic", "element", "i"}:
                bad_highlight.append(f"{ch}:{raw}")
            elif raw.lower() not in haystack:
                bad_highlight.append(f"{ch}:{raw}")

        display = str(rec.get("displayMeaning") or "")
        if "(;" in display or display.endswith(", a"):
            bad_display.append(ch)

        parts = (entry.get("composition") or {}).get("parts") or []
        glyphs = [p.get("char") for p in parts if p.get("char")] or [ch]
        for glyph in glyphs:
            item = lexicon.get(glyph) or {}
            gloss = str(item.get("gloss") or "").strip()
            part_emoji = str(item.get("emoji") or "").strip()
            if not part_emoji:
                bad_component.append(f"{ch}:{glyph}:emoji")
            elif part_emoji in PLACEHOLDERS:
                placeholder_emoji.append(f"{ch}:{glyph}")
            if not gloss or gloss == glyph:
                bad_component.append(f"{ch}:{glyph}:gloss")
            elif gloss.lower().startswith("surname"):
                ordinary = str((memory.get(glyph) or {}).get("displayMeaning") or entry.get("meaning") or "")
                if ordinary and not ordinary.lower().startswith("surname"):
                    bad_component.append(f"{ch}:{glyph}:surname")

    with_mnemonic = total - len(missing_entry) - len(missing_mnemonic)
    with_meaning_emoji = total - len(missing_entry) - len(missing_meaning_emoji)
    print(f"character set: {total}")
    print(f"memory records: {len(memory)}")
    print(f"mnemonics: {with_mnemonic}/{total}")
    print(f"meaning emojis: {with_meaning_emoji}/{total}")
    print(f"lexicon components: {len(lexicon)}")
    print(f"memory file KB: {MEMORY.stat().st_size / 1024:.1f}")

    failed = (
        missing_entry
        or missing_mnemonic
        or missing_meaning_emoji
        or placeholder_emoji
        or template_hits
        or capital_pinyin
        or bad_component
        or bad_highlight
        or bad_display
    )
    if failed:
        if missing_entry:
            print("missing records: " + "".join(missing_entry[:80]), file=sys.stderr)
        if missing_mnemonic:
            print("missing mnemonics: " + "".join(missing_mnemonic[:80]), file=sys.stderr)
        if missing_meaning_emoji:
            print("missing meaning emojis: " + "".join(missing_meaning_emoji[:80]), file=sys.stderr)
        if placeholder_emoji:
            print("placeholder emojis: " + " ".join(placeholder_emoji[:80]), file=sys.stderr)
        if template_hits:
            print("template phrasing: " + " ".join(template_hits[:40]), file=sys.stderr)
        if capital_pinyin:
            print("capitalized pinyin: " + "".join(capital_pinyin[:80]), file=sys.stderr)
        if bad_component:
            print("bad components: " + " ".join(bad_component[:80]), file=sys.stderr)
        if bad_highlight:
            print("bad highlights: " + " ".join(bad_highlight[:80]), file=sys.stderr)
        if bad_display:
            print("broken display meanings: " + "".join(bad_display[:80]), file=sys.stderr)
        return 1
    print(f"component glosses and emojis: {total}/{total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
