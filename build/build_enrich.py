#!/usr/bin/env python3
"""Build data/enrich.json for the vocabulary already in data/vocab.json.

Uses fields on each card first (part of speech, gloss, example). Fills a
missing part of speech or gloss from CC-CEDICT, and radical/components from
Make Me a Hanzi dictionary.txt. Related words come from the HSK 1–6 lists.
Usage notes and example sentences are the hand-checked ones in
build/study_notes_data.py, marked source "generated" so they can be reviewed.
Cards without one of those notes get no usage line and no example.

The full dictionaries stay in build/cache/ (gitignored). Only the vocabulary
subset is written to data/enrich.json.

    python build/build_enrich.py
    python build/build_enrich.py --cache /path/to/sources
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_common3500 import (  # noqa: E402
    VULGAR_RE,
    is_han,
    load_cedict,
    load_makemeahanzi,
    parse_ids,
    short_gloss,
    syllable_to_tone,
)
from hsk_words import (  # noqa: E402
    REGION_RE,
    TECH_RE,
    dump_slim,
    four_words,
    gloss_is_bad,
    load_hsk,
    load_primary,
    plain_text,
    read_slim,
)
from study_notes import compile_notes  # noqa: E402

CEDICT_URL = "https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.txt.gz"
HANZI_URL = "https://raw.githubusercontent.com/skishore/makemeahanzi/master/dictionary.txt"

ATTRIBUTION = {
    "cedict": "CC-CEDICT (CC BY-SA 4.0). https://www.mdbg.net/chinese/dictionary?page=cc-cedict",
    "hanzi": "Make Me a Hanzi dictionary.txt (Arphic Public License / LGPL). https://github.com/skishore/makemeahanzi",
}

# Accurate notes for characters whose register is easy to get wrong.
# Everything else is a short gloss line, still marked generated.
CURATED_USAGE = {
    "其": "其 is formal/written, like 他的/它的 in speech.",
    "的": "的 links a modifier to a noun. In speech it is the usual possessive.",
    "了": "了 marks a completed action or a change. It is not the verb “to finish”.",
    "着": "着 (zhe) shows an action in progress or a continuing state.",
    "过": "过 after a verb means the experience has happened at least once.",
    "吗": "吗 turns a statement into a yes-no question.",
    "呢": "呢 softens a question or keeps the same question for a new topic.",
    "吧": "吧 softens a suggestion or assumption.",
    "被": "被 marks the passive. Spoken Chinese often uses 让 or 叫 instead.",
    "把": "把 brings the object before the verb when the verb handles that object.",
    "而": "而 is a written link between clauses, like “and” or “but”.",
    "之": "之 is the classical possessive, like 的 in modern speech.",
    "所": "所 before a verb makes a noun phrase, mostly in writing.",
    "亦": "亦 is a literary “also”. Speech uses 也.",
    "皆": "皆 means “all” in writing. Speech uses 都.",
    "此": "此 is a written “this”. Speech uses 这.",
    "该": "该 can mean “should”, or “the aforementioned” in formal writing.",
    "本": "本 as a determiner is formal for “this”, as in 本人 or 本地.",
    "即": "即 means “namely” or “at once”, mostly in writing.",
    "或": "或 means “or” or “perhaps”. 或者 is the spoken form.",
    "及": "及 means “and” when joining nouns in writing.",
    "与": "与 means “and” or “with” in writing. Speech uses 和.",
    "于": "于 is a formal “in / at / to”, like 在.",
    "为": "为 is a formal “for” or “as”. Speech often uses 给 or 是.",
    "以": "以 means “by means of” or “in order to”, mostly in writing.",
    "不": "不 negates actions and states in the present or future.",
    "没": "没 negates 有, or says an action has not happened.",
    "很": "很 before an adjective is the normal degree word, not always “very”.",
    "是": "是 equates two noun phrases. Adjectives usually do not need 是.",
    "有": "有 means “to have” or “there is”.",
    "在": "在 marks location or an action in progress.",
    "会": "会 means “can” (a learned skill) or “will” (a prediction).",
    "能": "能 means “can” when the situation allows it.",
    "要": "要 means “want”, “need”, or a future plan.",
    "得": "得 after a verb introduces a complement describing the result.",
    "地": "地 (de) follows a modifier of a verb. 的 follows a modifier of a noun.",
    "个": "个 is the general measure word when you are not sure of a special one.",
    "们": "们 marks a plural pronoun or a group of people, not things.",
    "这": "这 is the spoken “this”.",
    "那": "那 is the spoken “that”.",
    "哪": "哪 asks “which” or “where”.",
    "什么": "什么 asks “what”. It stays before the noun: 什么人.",
    "怎么": "怎么 asks “how” or shows surprise.",
    "为什么": "为什么 asks “why”. The reason usually follows 因为.",
    "因为": "因为 gives a reason. The result often follows 所以.",
    "所以": "所以 introduces the result of a reason.",
    "但是": "但是 contrasts two clauses. 可是 is a bit more spoken.",
    "还是": "还是 offers a choice in a question: A 还是 B.",
    "或者": "或者 offers a choice in a statement, not in a question.",
    "已经": "已经 means the action is already done. 了 often follows the verb.",
    "正在": "正在 stresses that an action is in progress right now.",
    "自己": "自己 means “oneself” and refers back to the subject.",
    "什么时候": "什么时候 asks “when”. Time words can also stand alone as the topic.",
}


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "chinese-library-build/1.0"})
    with urllib.request.urlopen(req, timeout=120) as response:
        data = response.read()
    if url.endswith(".gz"):
        data = gzip.decompress(data)
    dest.write_bytes(data)


def ensure_sources(cache: Path) -> tuple[Path, Path]:
    cedict = cache / "cedict.txt"
    hanzi = cache / "dictionary.txt"
    if not cedict.is_file():
        print(f"Downloading CC-CEDICT to {cedict}", file=sys.stderr)
        download(CEDICT_URL, cedict)
    if not hanzi.is_file():
        print(f"Downloading Make Me a Hanzi dictionary.txt to {hanzi}", file=sys.stderr)
        download(HANZI_URL, hanzi)
    return cedict, hanzi


def tone_phrase(numbered: str) -> str:
    parts = [syllable_to_tone(part) for part in (numbered or "").split() if part.strip()]
    return " ".join(part for part in parts if part)


def first_gloss(text: str, limit: int = 42) -> str:
    gloss = short_gloss(text or "", max(limit, 48)) or (text or "").split(";")[0].split("/")[0].strip()
    gloss = gloss.strip(" .")
    if len(gloss) > limit:
        gloss = gloss[: limit - 1].rstrip() + "…"
    return gloss


def infer_pos(gloss: str) -> str:
    raw = (gloss or "").strip()
    low = raw.lower()
    if not low:
        return ""
    if "(particle)" in low or low.startswith("particle"):
        return "particle"
    if low.startswith("classifier") or "(classifier" in low:
        return "classifier"
    if low.startswith("pronoun") or "(pronoun" in low:
        return "pronoun"
    if low.startswith("adverb") or "(adverb" in low:
        return "adverb"
    if low.startswith("conjunction") or "(conjunction" in low:
        return "conjunction"
    if low.startswith("preposition") or "(preposition" in low:
        return "preposition"
    if low.startswith("interjection") or "(interjection" in low:
        return "interjection"
    if low.startswith("numeral") or low.startswith("number ") or "(numeral" in low:
        return "numeral"
    if low.startswith("adjective") or "(adj" in low:
        return "adjective"
    if low.startswith("to ") or "(verb" in low:
        return "verb"
    if low.startswith("surname"):
        return "noun"
    return ""


def gloss_bad(gloss: str) -> bool:
    if not gloss or VULGAR_RE.search(gloss):
        return True
    low = gloss.lower()
    if "variant of" in low or low.strip().startswith("see "):
        return True
    if "old variant" in low:
        return True
    return False


def cedict_index(singles, compounds):
    """Map simplified hanzi to a list of (pinyin, raw gloss) entries."""
    by_word: dict[str, list[tuple[str, str]]] = {}
    for ch, entries in singles.items():
        for numbered, gloss in entries:
            by_word.setdefault(ch, []).append((numbered, gloss))
    for entries in compounds.values():
        for word, numbered, gloss in entries:
            by_word.setdefault(word, []).append((numbered, gloss))
    return by_word


def lookup_cedict(hanzi: str, by_word: dict[str, list[tuple[str, str]]]) -> tuple[str, str]:
    entries = by_word.get(hanzi) or []
    usable = [(py, gloss) for py, gloss in entries if not gloss_bad(short_gloss(gloss, 80) or gloss)]
    pool = usable or entries
    if not pool:
        return "", ""
    numbered, gloss = pool[0]
    return tone_phrase(numbered), gloss


def cedict_gloss_for(word: str, pinyin: str, by_word: dict) -> str:
    """First ordinary CEDICT sense whose reading matches the HSK reading."""
    want = (pinyin or "").lower()
    if not want:
        return ""
    for numbered, raw in by_word.get(word) or []:
        if tone_phrase(numbered).lower() != want:
            continue
        first = str(raw or "").split("/")[0]
        low = first.lower()
        if any(bit in low for bit in ("surname", "variant of", "archaic", "old variant")):
            continue
        if REGION_RE.search(re_sub_parens(first)) or TECH_RE.search(first):
            continue
        gloss = four_words(first)
        if gloss:
            return gloss
    return ""


def re_sub_parens(text: str) -> str:
    return re.sub(r"\([^)]*\)", " ", text or "")


# A character this common (子, 一, 不, 大…) must not be the only reason a
# longer card grows a word list. Single-character cards still use them.
_COMMON_CHAR_CAP = 20


def related_words(hanzi: str, hsk: dict, by_word: dict, limit: int = 3) -> list[dict[str, str]]:
    """Up to three common words. HSK level first, then the shortest.

    Words that are not on the HSK 1–6 list are left out, so a card shows
    zero words rather than a rare or technical filler. A longer card uses
    words that contain the whole card, or words built on its distinctive
    character. It does not pad the list with words that only share 子 or 一.
    """
    chars = [ch for ch in hanzi if is_han(ch)]
    if not chars:
        return []
    full: list[tuple] = []
    by_char: dict[str, list[tuple]] = {ch: [] for ch in chars}
    for word, info in hsk.items():
        if word == hanzi or info.get("proper"):
            continue
        if not (2 <= len(word) <= 4) or any(not is_han(ch) for ch in word):
            continue
        gloss = cedict_gloss_for(word, info.get("pinyin") or "", by_word) or info.get("gloss") or ""
        gloss = four_words(gloss) or gloss
        if not gloss or REGION_RE.search(gloss) or TECH_RE.search(gloss):
            continue
        if gloss.lower().startswith("surname"):
            continue
        row = (info.get("level") or 9, len(word), word, info.get("pinyin") or "", gloss)
        if len(chars) > 1 and hanzi in word:
            full.append(row)
        for ch in chars:
            if ch in word:
                by_char[ch].append(row)
    if full:
        pool = full
    elif len(chars) == 1:
        pool = by_char.get(chars[0], [])
    else:
        eligible = [
            ch for ch in dict.fromkeys(chars)
            if 1 <= len(by_char[ch]) <= _COMMON_CHAR_CAP
        ]
        if not eligible:
            pool = []
        else:
            anchor = min(eligible, key=lambda ch: (min(by_char[ch]), len(by_char[ch]), ch))
            pool = by_char[anchor]
    pool.sort()
    out = []
    seen: set[str] = set()
    for _level, _length, word, pinyin, gloss in pool:
        if word in seen:
            continue
        seen.add(word)
        out.append({"hanzi": word, "pinyin": pinyin, "gloss": gloss})
        if len(out) >= limit:
            break
    return out


# CJK Radicals Supplement and Kangxi Radicals. Phones often have no glyph
# for these, so they draw as an empty box.
_RADICAL_BLOCKS = ((0x2E80, 0x2EFF), (0x2F00, 0x2FDF))
_UNIFIED_PATH = Path(__file__).resolve().parent / "EquivalentUnifiedIdeograph.txt"
_UNIFIED: dict[str, str] | None = None


def load_unified_ideographs(path: Path = _UNIFIED_PATH) -> dict[str, str]:
    """Unicode Equivalent_Unified_Ideograph: radical form -> ordinary character.

    The table is Unicode's EquivalentUnifiedIdeograph.txt (UAX #44),
    https://www.unicode.org/Public/UCD/latest/ucd/EquivalentUnifiedIdeograph.txt
    """
    mapping: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ";" not in line:
            continue
        source, target = [part.strip() for part in line.split(";", 1)]
        unified = chr(int(target, 16))
        if ".." in source:
            start, end = source.split("..", 1)
            for code in range(int(start, 16), int(end, 16) + 1):
                mapping[chr(code)] = unified
        else:
            mapping[chr(int(source, 16))] = unified
    return mapping


def unified_map() -> dict[str, str]:
    global _UNIFIED
    if _UNIFIED is None:
        _UNIFIED = load_unified_ideographs()
    return _UNIFIED


def unified_ideograph(text: str) -> str:
    """Replace supplement and Kangxi radicals with their unified ideographs.

    A radical with no Equivalent_Unified_Ideograph is dropped, so the card
    does not keep a character that draws as an empty box.
    """
    mapping = unified_map()
    out: list[str] = []
    for ch in text or "":
        code = ord(ch)
        if any(lo <= code <= hi for lo, hi in _RADICAL_BLOCKS):
            ch = mapping.get(ch, "")
        if ch:
            out.append(ch)
    return "".join(out)


def structure_for(ch: str, mmh: dict | None) -> dict[str, str] | None:
    if not mmh:
        return None
    radical = unified_ideograph(str(mmh.get("radical") or ""))
    if radical in {"", "？", "?"}:
        radical = ""
    decomposition = str(mmh.get("decomposition") or "")
    parts = parse_ids(decomposition) if decomposition and not decomposition.startswith("？") else []
    seen: list[str] = []
    for part in parts:
        part = unified_ideograph(part)
        if not part or part in {ch, radical, "？", "?"}:
            continue
        if part not in seen:
            seen.append(part)
    if not seen:
        for part in parts:
            part = unified_ideograph(part)
            if part and part not in {ch, "？", "?"} and part not in seen:
                seen.append(part)
    if not radical and not seen:
        return None
    row = {"char": ch, "source": "makemeahanzi"}
    if radical:
        row["radical"] = radical
    if seen:
        row["components"] = " + ".join(seen[:6])
    return row


def usage_for(hanzi: str, note: dict | None) -> str:
    """A real note only. No gloss restatement and no template."""
    if hanzi in CURATED_USAGE:
        return CURATED_USAGE[hanzi]
    if note and note.get("usage"):
        return note["usage"]
    return ""


def study_example(card: dict, note: dict | None) -> dict[str, str] | None:
    """Use a written example only when the card does not already have one."""
    if (card.get("example") or "").strip() or not note:
        return None
    example = (note.get("example") or "").strip()
    english = (note.get("exampleEn") or "").strip()
    pinyin = (note.get("examplePinyin") or "").strip()
    if not example or not english or not pinyin:
        return None
    if "我在学" in example:
        return None
    return {
        "example": example,
        "examplePinyin": pinyin,
        "exampleEn": english,
        "exampleSource": "generated",
    }


def load_hsk_words(cache: Path, repo: Path) -> dict:
    hsk_cache = cache / "hsk"
    characters = repo / "data" / "characters.json"
    slim = repo / "build" / "hsk-1-6.json"
    try:
        words = load_hsk(hsk_cache, characters)
    except FileNotFoundError:
        if not slim.is_file():
            raise
        return read_slim(slim)
    dump_slim(words, slim)
    return words


def check_unified_examples() -> None:
    """The mappings named in the card fix: water, old, see, person, moon."""
    expected = {"⺡": "氵", "⺹": "耂", "⻅": "见", "⼈": "人", "⺝": "月"}
    for source, target in expected.items():
        got = unified_ideograph(source)
        if got != target:
            raise SystemExit(f"{source} maps to {got!r}, expected {target}")


def build(cache: Path, vocab_path: Path, out_path: Path) -> dict:
    check_unified_examples()
    cedict_path, hanzi_path = ensure_sources(cache)
    singles, compounds = load_cedict(cedict_path)
    by_word = cedict_index(singles, compounds)
    mmh = load_makemeahanzi(hanzi_path)
    vocab = json.loads(vocab_path.read_text(encoding="utf-8"))
    cards = vocab.get("cards") or []
    hsk = load_hsk_words(cache, vocab_path.resolve().parent.parent)
    primary = load_primary(vocab_path.resolve().parent / "characters.json")
    notes = compile_notes(hsk, primary)

    out_cards: dict[str, dict] = {}
    stats = {
        "cards": 0,
        "usage": 0,
        "words": 0,
        "radicals": 0,
        "posFilled": 0,
        "examples": 0,
    }
    for card in cards:
        card_id = card.get("id") or ""
        hanzi = card.get("hanzi") or ""
        if not card_id or not hanzi or card_id in out_cards:
            continue
        stats["cards"] += 1
        cedict_py, cedict_raw = lookup_cedict(hanzi, by_word)
        cedict_gloss = first_gloss(cedict_raw, 80) if cedict_raw else ""
        pos = (card.get("pos") or "").strip()
        entry: dict = {}
        if not pos:
            inferred = infer_pos(cedict_raw or card.get("gloss") or "")
            if inferred:
                entry["pos"] = inferred
                entry["posSource"] = "cedict"
                stats["posFilled"] += 1
                pos = inferred
        gloss = plain_text((card.get("gloss") or "").strip() or cedict_gloss)
        note = notes.get(hanzi)
        if gloss_is_bad(card.get("gloss") or ""):
            clean = ""
            if note and note.get("gloss"):
                clean = note["gloss"]
            elif hsk.get(hanzi) and not hsk[hanzi].get("proper"):
                clean = hsk[hanzi].get("gloss") or ""
            elif cedict_gloss and not gloss_is_bad(cedict_gloss):
                clean = four_words(cedict_gloss) or cedict_gloss
            clean = plain_text(clean)
            if clean:
                entry["definition"] = clean
                entry["definitionSource"] = "generated"
                entry["preferDefinition"] = True
                gloss = clean
        elif not (card.get("gloss") or "").strip() and cedict_gloss:
            entry["definition"] = plain_text(four_words(cedict_gloss) or cedict_gloss)
            entry["definitionSource"] = "cedict"
        words = related_words(hanzi, hsk, by_word)
        if words:
            entry["words"] = words
            stats["words"] += 1
        chars = []
        for ch in hanzi:
            if not is_han(ch):
                continue
            row = structure_for(ch, mmh.get(ch))
            if row:
                chars.append(row)
        if chars:
            entry["chars"] = chars
            if any(row.get("radical") for row in chars):
                stats["radicals"] += 1
        usage = plain_text(usage_for(hanzi, note))
        if usage:
            entry["usage"] = usage
            entry["source"] = "generated"
            stats["usage"] += 1
        example = study_example(card, note)
        if example:
            entry.update(example)
            stats["examples"] += 1
        if cedict_py and not (card.get("pinyin") or "").strip():
            entry["pinyin"] = cedict_py
        if entry:
            out_cards[card_id] = entry

    banned = ("<", "我在学", " a adjective")
    for card_id, entry in out_cards.items():
        blob = json.dumps(entry, ensure_ascii=False)
        for token in banned:
            if token in blob:
                raise SystemExit(f"{card_id} still contains {token!r}")

    payload = {
        "attribution": ATTRIBUTION,
        "cards": out_cards,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False))
    qi = out_cards.get("qi")
    if qi:
        print("qi usage:", qi.get("usage"))
        print("qi words:", json.dumps(qi.get("words"), ensure_ascii=False))
        print("qi chars:", json.dumps(qi.get("chars"), ensure_ascii=False))
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Build data/enrich.json for this app's vocabulary.")
    parser.add_argument("--cache", type=Path, default=REPO_ROOT / "build" / "cache")
    parser.add_argument("--vocab", type=Path, default=REPO_ROOT / "data" / "vocab.json")
    parser.add_argument("--out", type=Path, default=REPO_ROOT / "data" / "enrich.json")
    args = parser.parse_args()
    build(args.cache, args.vocab, args.out)


if __name__ == "__main__":
    main()
