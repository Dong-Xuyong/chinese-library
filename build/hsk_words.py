"""Classic HSK 2.0 (levels 1–6) as a small word list for enrichment.

The raw lists are the exclusive old wordlists from
https://github.com/drkameleon/complete-hsk-vocabulary
(wordlists/exclusive/old). This module keeps one common reading and a short
gloss per word. Surname, variant, archaic, Japan-only, and Taiwan-only senses
are skipped. When a word has both a full-tone reading and an everyday neutral
reading (大方, 东西, 地方), the neutral reading is the one learners meet.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

SOURCE = (
    "Classic HSK 2.0 levels 1–6, exclusive lists, from "
    "https://github.com/drkameleon/complete-hsk-vocabulary "
    "(wordlists/exclusive/old)."
)

TONE_MARKS = {
    "ā": 1, "á": 2, "ǎ": 3, "à": 4,
    "ē": 1, "é": 2, "ě": 3, "è": 4,
    "ī": 1, "í": 2, "ǐ": 3, "ì": 4,
    "ō": 1, "ó": 2, "ǒ": 3, "ò": 4,
    "ū": 1, "ú": 2, "ǔ": 3, "ù": 4,
    "ǖ": 1, "ǘ": 2, "ǚ": 3, "ǜ": 4,
}

REGION_RE = re.compile(r"\b(japan|japanese|taiwan)\b", re.I)
TECH_RE = re.compile(
    r"\b(serac|methamphetamine|isotope|genus|species|latin name)\b",
    re.I,
)
BAD_GLOSS_RE = re.compile(
    r"^(surname\b|short name for\b|variant of\b|old variant\b|see\b|used in\b)",
    re.I,
)


def tone_of(syllable: str) -> int:
    for char in syllable or "":
        if char in TONE_MARKS:
            return TONE_MARKS[char]
    return 5


def has_neutral_tail(pinyin: str) -> bool:
    parts = (pinyin or "").split()
    return len(parts) >= 2 and any(tone_of(part) == 5 for part in parts[1:])


def is_proper_pinyin(pinyin: str) -> bool:
    return any(part[:1].isupper() for part in (pinyin or "").split() if part)


def plain_text(text: str) -> str:
    raw = str(text or "")
    raw = re.sub(r"(?is)<details\b[^>]*>.*?</details>", " ", raw)
    raw = re.sub(r"(?is)<details\b.*$", " ", raw)
    raw = re.sub(r"(?is)<[^>]+>", " ", raw)
    raw = html.unescape(raw)
    raw = raw.replace("<", " ").replace(">", " ")
    raw = re.sub(r"\s+", " ", raw).strip()
    raw = re.sub(
        r"\ba (adjective|adverb|idiom|interjection)\b",
        r"an \1",
        raw,
        flags=re.I,
    )
    return raw


def gloss_is_bad(text: str) -> bool:
    raw = plain_text(text)
    if not raw:
        return True
    if "<" in str(text or "") or "details" in str(text or "").lower():
        return True
    return bool(BAD_GLOSS_RE.search(raw))


def four_words(meaning: str) -> str:
    original = plain_text(meaning)
    text = re.sub(r"\([^)]*$", " ", original)
    text = re.sub(r"\([^)]*\)", " ", text)
    text = re.sub(r"\[[^\]]*\]", " ", text)
    text = re.split(r"[;/]", text, maxsplit=1)[0]
    text = re.sub(r"\s+", " ", text).strip(" .,;/")
    words = [word for word in text.split() if word]
    gloss = " ".join(words[:4]).strip(" .,?")
    if gloss.startswith("aspect particle"):
        gloss = "particle"
    if not gloss:
        inner = re.search(r"\(([^)]*)\)", original)
        if inner:
            bit = re.sub(r"\s+", " ", inner.group(1)).strip()
            low = bit.lower()
            if "classifier" in low or "measure word" in low:
                gloss = "measure word"
            elif "particle" in low or "marker" in low:
                gloss = "particle"
            else:
                gloss = " ".join(bit.split()[:4]).strip(" .,")
    if not gloss:
        return ""
    if REGION_RE.search(gloss) or TECH_RE.search(gloss):
        return ""
    if gloss.lower().startswith("surname"):
        return ""
    return gloss


def _form_ok(pinyin: str, meanings: list[str]) -> bool:
    """Keep a reading when its first sense is a normal word.

    Later senses on the same reading can mention a variant or a surname.
    Those do not throw away the common sense listed first.
    """
    if not pinyin or not meanings:
        return False
    first = meanings[0].lower().strip()
    if any(bit in first for bit in ("variant of", "old variant", "archaic", "surname")):
        return False
    if first.startswith((
        "used in", "see ", "abbr", "abbreviation", "(old", "old variant", "(onom",
    )):
        return False
    return True


def choose_form(word: str, forms: list[dict], primary: str = "") -> tuple[str, str]:
    kept: list[tuple[str, list[str]]] = []
    for form in forms or []:
        info = form.get("i") or {}
        pinyin = str(info.get("y") or "").strip()
        meanings = [str(item).strip() for item in (form.get("m") or []) if str(item).strip()]
        if _form_ok(pinyin, meanings):
            kept.append((pinyin, meanings))
    if not kept and forms:
        form = forms[0]
        info = form.get("i") or {}
        pinyin = str(info.get("y") or "").strip()
        meanings = [str(item).strip() for item in (form.get("m") or []) if str(item).strip()] or [""]
        kept = [(pinyin, meanings)]

    def region_in_gloss(meanings: list[str]) -> bool:
        head = re.sub(r"\([^)]*\)", " ", meanings[0] if meanings else "")
        return bool(REGION_RE.search(head))

    ordinary = [item for item in kept if not region_in_gloss(item[1])]
    if ordinary:
        kept = ordinary

    neutral = [item for item in kept if has_neutral_tail(item[0])]
    toned = [item for item in kept if not has_neutral_tail(item[0])]
    if neutral and toned:
        kept = neutral

    if len(word) == 1 and primary:
        want = primary.strip().split("/")[0].strip().split()[0]
        matched = [item for item in kept if item[0].lower() == want.lower()]
        if matched:
            kept = matched

    lower = [item for item in kept if not is_proper_pinyin(item[0])]
    if lower:
        kept = lower

    pinyin, meanings = kept[0]
    return pinyin, four_words(meanings[0])


def load_primary(characters_path: Path) -> dict[str, str]:
    if not characters_path.is_file():
        return {}
    data = json.loads(characters_path.read_text(encoding="utf-8"))
    table = data.get("characters") or {}
    out: dict[str, str] = {}
    for char, row in table.items():
        raw = str((row or {}).get("pinyin") or "")
        first = raw.split("/")[0].strip().split()[0] if raw else ""
        if not first:
            continue
        if first[0].isupper():
            first = first[0].lower() + first[1:]
        out[char] = first
    return out


def load_hsk(cache_dir: Path, characters_path: Path | None = None) -> dict[str, dict]:
    """Map simplified word -> {level, pinyin, gloss}."""
    primary = load_primary(characters_path) if characters_path else {}
    words: dict[str, dict] = {}
    for level in range(1, 7):
        path = cache_dir / f"{level}.min.json"
        if not path.is_file():
            raise FileNotFoundError(f"Missing HSK list {path}")
        rows = json.loads(path.read_text(encoding="utf-8"))
        for row in rows:
            word = str(row.get("s") or "").strip()
            if not word or word in words:
                continue
            pinyin, gloss = choose_form(word, row.get("f") or [], primary.get(word, ""))
            if not gloss:
                continue
            if is_proper_pinyin(pinyin):
                # Keep the reading for sentence lookup, but mark it so related
                # words can skip names and places.
                words[word] = {"level": level, "pinyin": pinyin, "gloss": gloss, "proper": True}
                continue
            words[word] = {"level": level, "pinyin": pinyin, "gloss": gloss}
    return words


def dump_slim(words: dict[str, dict], dest: Path) -> None:
    payload = {"source": SOURCE, "words": words}
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def read_slim(path: Path) -> dict[str, dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("words") or {}


YI = {1: "yī", 2: "yí", 3: "yǐ", 4: "yì"}
BU = {2: "bú", 4: "bù"}

# Sentence particles keep the neutral reading even when another sense is common.
SENTENCE_PY = {
    "吗": "ma",
    "呢": "ne",
    "吧": "ba",
    "的": "de",
    "了": "le",
    "着": "zhe",
    "们": "men",
}


_PUNCT = set("，。！？、；：\"\"''（）()…—·,.!?")


def sentence_pinyin(tokens: list[str], pinyin_of) -> str:
    spoken = [token for token in tokens if token and not all(ch in _PUNCT for ch in token)]
    pieces: list[list[str]] = []
    for token in spoken:
        raw = pinyin_of(token)
        if not raw:
            raise KeyError(token)
        pieces.append(str(raw).split())
    flat: list[str] = []
    for index, parts in enumerate(pieces):
        nxt = tone_of(pieces[index + 1][0]) if index + 1 < len(pieces) else 0
        token = spoken[index]
        if token == "一" and nxt in (1, 2, 3):
            parts = ["yì"]
        elif token == "一" and nxt == 4:
            parts = ["yí"]
        elif token == "不" and nxt == 4:
            parts = ["bú"]
        flat.extend(parts)
    if flat and flat[0][:1].islower():
        flat[0] = flat[0][0].upper() + flat[0][1:]
    return " ".join(flat)
