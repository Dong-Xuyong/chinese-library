#!/usr/bin/env python3
"""Write data/component-lexicon.json for every component used in characters.json."""

from __future__ import annotations

import json
import re
from pathlib import Path

from component_lexicon_data import LEXICON
from component_lexicon_extra import EXTRA

REPO = Path(__file__).resolve().parent.parent
CHARACTERS = REPO / "data" / "characters.json"
MEMORY = REPO / "data" / "character-memory.json"
OUT = REPO / "data" / "component-lexicon.json"

PLACEHOLDERS = {"🈶", "🔹", "🏷️"}

KEYWORD_EMOJI = [
    (r"\bwater|river|rain|liquid\b", "💧"),
    (r"\bhand|hold\b", "✋"),
    (r"\bperson|people|human\b", "🧍"),
    (r"\bwoman|female\b", "👩"),
    (r"\bchild|son\b", "👶"),
    (r"\bmouth|speak|say\b", "👄"),
    (r"\bheart|mind\b", "❤️"),
    (r"\bwood|tree\b", "🌳"),
    (r"\bgrass|plant\b", "🌿"),
    (r"\bsun|day|bright\b", "☀️"),
    (r"\bmoon|month\b", "🌙"),
    (r"\bfire|flame\b", "🔥"),
    (r"\bearth|soil|land\b", "🟤"),
    (r"\bmountain|hill\b", "⛰️"),
    (r"\bstone|rock\b", "🪨"),
    (r"\bmetal|gold\b", "🪙"),
    (r"\bfood|rice|eat\b", "🍚"),
    (r"\bbird\b", "🐦"),
    (r"\bfish\b", "🐟"),
    (r"\bhorse\b", "🐴"),
    (r"\bdog\b", "🐕"),
    (r"\binsect\b", "🐛"),
    (r"\beye|see|look\b", "👁️"),
    (r"\bfoot|walk|go\b", "🦶"),
    (r"\bhouse|roof|home\b", "🏠"),
    (r"\bdoor|gate\b", "🚪"),
    (r"\bknife|cut\b", "🔪"),
    (r"\bclothing|cloth\b", "👕"),
    (r"\bsilk|thread\b", "🧵"),
    (r"\bcart|vehicle|car\b", "🚗"),
    (r"\brain\b", "🌧️"),
    (r"\bice|cold\b", "🧊"),
    (r"\bwind|air\b", "💨"),
    (r"\bking\b", "👑"),
    (r"\bjade\b", "💎"),
    (r"\bgrain|rice plant\b", "🌾"),
    (r"\bboat\b", "⛵"),
    (r"\bweapon|halberd|spear\b", "🗡️"),
]


def clean_gloss(text: str, glyph: str) -> str:
    text = (text or "").strip()
    text = text.replace("（", "(").replace("）", ")")
    text = re.sub(r"\s+", " ", text)
    text = text.replace("(;", "(")
    text = re.sub(r"\s+\(", " (", text)
    # Prefer an ordinary sense over a leading surname.
    parts = [p.strip() for p in re.split(r"[;]", text) if p.strip()]
    ordinary = [p for p in parts if not p.lower().startswith("surname")]
    if ordinary:
        text = ordinary[0]
    elif parts:
        text = parts[0]
    text = re.sub(r"\s*\(.*$", "", text).strip(" ;,")
    if not text or text == glyph:
        return ""
    if text.lower() in {"phonetic", "phonetic element", "component", "radical"}:
        return ""
    return text[:42]


def emoji_for(gloss: str, glyph: str) -> str:
    blob = f"{gloss} {glyph}".lower()
    for pattern, emoji in KEYWORD_EMOJI:
        if re.search(pattern, blob, re.I):
            return emoji
    return "✳️"


def lower_pinyin(value: str) -> str:
    value = (value or "").strip()
    if not value:
        return ""
    # Keep tone marks; only fold the first Latin letter of each reading.
    def fold(piece: str) -> str:
        piece = piece.strip()
        if not piece:
            return piece
        return piece[0].lower() + piece[1:]
    return " / ".join(fold(p) for p in value.split("/"))


def ordinary_gloss(text: str, glyph: str) -> str:
    cleaned = clean_gloss(text, glyph)
    if cleaned.lower().startswith("surname"):
        return ""
    return cleaned


def main() -> int:
    chars = json.loads(CHARACTERS.read_text(encoding="utf-8"))["characters"]
    memory = {}
    if MEMORY.exists():
        memory_doc = json.loads(MEMORY.read_text(encoding="utf-8"))
        memory = memory_doc.get("characters") or memory_doc
    glyphs = set()
    for entry in chars.values():
        parts = (entry.get("composition") or {}).get("parts") or []
        if not parts:
            glyphs.add(entry["char"])
        for part in parts:
            if part.get("char"):
                glyphs.add(part["char"])
        glyphs.add(entry["char"])

    lexicon = {}
    missing = []
    for glyph in sorted(glyphs):
        if glyph in LEXICON:
            item = dict(LEXICON[glyph])
        elif glyph in EXTRA:
            gloss, emoji, pinyin = EXTRA[glyph]
            item = {"gloss": gloss, "emoji": emoji, "pinyin": pinyin}
        else:
            entry = chars.get(glyph) or {}
            gloss = clean_gloss(entry.get("meaning") or "", glyph)
            if not gloss:
                missing.append(glyph)
                gloss = "unnamed part"
            item = {
                "gloss": gloss,
                "emoji": emoji_for(gloss, glyph),
                "pinyin": lower_pinyin(entry.get("pinyin") or ""),
            }
        mem = memory.get(glyph) or {}
        display = ordinary_gloss(mem.get("displayMeaning") or "", glyph)
        stored = ordinary_gloss((chars.get(glyph) or {}).get("meaning") or "", glyph)
        authored = glyph in LEXICON or glyph in EXTRA
        if not authored and display:
            item["gloss"] = display
        elif (not item.get("gloss") or str(item.get("gloss")).lower().startswith("surname") or item.get("gloss") == glyph):
            item["gloss"] = display or stored or item.get("gloss") or ""
        if not authored and mem.get("meaningEmoji"):
            item["emoji"] = mem["meaningEmoji"]
        elif item.get("emoji") in PLACEHOLDERS or item.get("emoji") in {"", "✳️", "🔸", None}:
            item["emoji"] = mem.get("meaningEmoji") or emoji_for(item.get("gloss") or "", glyph)
        if item.get("emoji") in PLACEHOLDERS or item.get("emoji") in {"✳️", "🔸"}:
            item["emoji"] = mem.get("meaningEmoji") or "🔢"
        if glyph == "吕":
            item["emoji"] = "🎶"
        if not item.get("gloss") or item["gloss"] == glyph:
            missing.append(glyph)
            item["gloss"] = display or stored or "unnamed part"
        lexicon[glyph] = item

    OUT.write_text(json.dumps(lexicon, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(lexicon)} components)")
    if missing:
        print("needs review:", "".join(missing[:120]), "count", len(set(missing)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
