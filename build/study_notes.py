"""Genuine usage notes and example sentences for enrichment.

Keyed by the card's hanzi. Pinyin is looked up from the HSK list (with 一/不
tone sandhi), not copied from a template. Cards without an entry get no usage
line and no example.
"""

from __future__ import annotations

import re

from hsk_words import SENTENCE_PY, plain_text, sentence_pinyin

# Hand-checked sentences for words a learner meets in HSK 1–4, plus a few
# cards that sit at the front of the practice deck.
from study_notes_data import NOTES  # noqa: E402


def pinyin_lookup(hsk: dict, primary: dict):
    def pinyin_of(token: str) -> str:
        if token in SENTENCE_PY:
            return SENTENCE_PY[token]
        info = hsk.get(token) or {}
        if info.get("pinyin"):
            return info["pinyin"]
        if len(token) == 1 and primary.get(token):
            return primary[token]
        return ""

    return pinyin_of


def compile_notes(hsk: dict, primary: dict) -> dict[str, dict]:
    lookup = pinyin_lookup(hsk, primary)
    compiled: dict[str, dict] = {}
    for hanzi, spec in NOTES.items():
        usage = plain_text(spec.get("usage") or "")
        if spec.get("example"):
            example = spec["example"].strip()
            pinyin = " ".join(
                part.strip("。？！?.!,，")
                for part in str(spec.get("examplePinyin") or "").split()
            ).strip()
            english = plain_text(spec.get("exampleEn") or "")
        else:
            tokens = list(spec.get("tokens") or [])
            end = spec.get("end") or "。"
            example = "".join(tokens) + end
            try:
                pinyin = sentence_pinyin(tokens, lookup)
            except KeyError as exc:
                raise SystemExit(f"No pinyin for {exc} in the example for {hanzi}") from exc
            english = plain_text(spec.get("en") or "")
        if hanzi not in example:
            raise SystemExit(f"{hanzi} is missing from its example: {example}")
        if "我在学" in example or "<" in example or "<" in usage or "<" in english:
            raise SystemExit(f"Banned text in the note for {hanzi}")
        if re.search(r"\bis an? \w+ meaning\b", usage, re.I):
            raise SystemExit(f"Gloss-only usage for {hanzi}: {usage}")
        han_count = len(re.findall(r"[\u4e00-\u9fff]", example))
        syl_count = len(pinyin.split())
        if pinyin and han_count != syl_count:
            raise SystemExit(
                f"Pinyin length for {hanzi}: {syl_count} syllables, {han_count} characters ({example} / {pinyin})"
            )
        row = {"usage": usage, "example": example, "examplePinyin": pinyin, "exampleEn": english}
        if spec.get("gloss"):
            row["gloss"] = plain_text(spec["gloss"])
        compiled[hanzi] = row
    return compiled
