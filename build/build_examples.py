#!/usr/bin/env python3
"""Build data/examples.json: 2–3 usage sentences for every character card.

The app reads the committed JSON. This script is only needed to rebuild it.
Source files stay in build/cache/ (gitignored):

    Tatoeba weekly exports (CC BY 2.0 FR)
      https://downloads.tatoeba.org/exports/per_language/cmn/cmn_sentences.tsv.bz2
      https://downloads.tatoeba.org/exports/per_language/eng/eng_sentences.tsv.bz2
      https://downloads.tatoeba.org/exports/per_language/cmn/cmn_transcriptions.tsv.bz2
      https://downloads.tatoeba.org/exports/links.tar.bz2
    hsk3-vocabulary example sentences (CC BY 4.0)
      https://github.com/itsyujay/hsk3-vocabulary  data/content/L*.jsonl
    Zhongdex sentences (CC BY-SA 4.0)
      https://github.com/saymei/zhongdex  data/sentences.jsonl

    python build/build_examples.py
    python build/build_examples.py --cache /path/to/sources

Pinyin uses standard dictionary tones from the Tatoeba transcription when the
syllable count matches, otherwise pypinyin. Tone sandhi is not written.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tarfile
from collections import defaultdict
from pathlib import Path

from pypinyin import Style, pinyin

sys.path.insert(0, str(Path(__file__).resolve().parent))
from example_fallbacks import CURATED, FALLBACKS  # noqa: E402
from example_fallbacks_more import MORE_FALLBACKS  # noqa: E402

FALLBACKS = {**FALLBACKS, **MORE_FALLBACKS}

REPO_ROOT = Path(__file__).resolve().parent.parent
VOCAB = REPO_ROOT / "data" / "vocab.json"
OUT = REPO_ROOT / "data" / "examples.json"
DEFAULT_CACHE = REPO_ROOT / "build" / "cache"

HAN_RE = re.compile(r"[\u4e00-\u9fff]")
TONE_MARKS = {
    "a": "āáǎà",
    "e": "ēéěè",
    "i": "īíǐì",
    "o": "ōóǒò",
    "u": "ūúǔù",
    "ü": "ǖǘǚǜ",
}
BAD_EN = re.compile(
    r"\b(fuck|shit|damn|nigger|rape|porn|sex slave|penis)\b",
    re.I,
)
BAD_ZH = re.compile(r"卖淫|嫖娼|阴茎|色情|做爱|性交|强奸")
ATTRIBUTION = {
    "tatoeba": (
        "Tatoeba sentence pairs and transcriptions, CC BY 2.0 FR. "
        "https://tatoeba.org/en/downloads"
    ),
    "hsk3": (
        "HSK 3.0 word data: hsk3-vocabulary by Yujay "
        "(hanzidrill.com/open-data), CC BY 4.0. "
        "https://github.com/itsyujay/hsk3-vocabulary"
    ),
    "zhongdex": (
        "Zhongdex example sentences, CC BY-SA 4.0. "
        "https://github.com/saymei/zhongdex"
    ),
    "generated": (
        "Sentences marked generated were written for this deck when the "
        "corpora had fewer than two usable examples."
    ),
}


def han_count(text: str) -> int:
    return len(HAN_RE.findall(text or ""))


def load_opencc():
    try:
        from opencc import OpenCC
    except ImportError as exc:
        raise SystemExit(
            "opencc-python-reimplemented is required to rebuild examples"
        ) from exc
    return OpenCC("t2s"), OpenCC("s2t")


def numbered_syllable_to_tone(raw: str) -> str:
    text = (raw or "").strip().lower().replace("u:", "ü").replace("v", "ü")
    if not text:
        return ""
    if text[-1] in "12345":
        tone = int(text[-1])
        syl = text[:-1]
    else:
        tone = 5
        syl = text
    if not syl:
        return raw
    if tone == 5 or tone == 0:
        return syl
    idx = -1
    if "a" in syl:
        idx = syl.index("a")
    elif "e" in syl:
        idx = syl.index("e")
    elif "ou" in syl:
        idx = syl.index("o")
    else:
        for i in range(len(syl) - 1, -1, -1):
            if syl[i] in "aeiouü":
                idx = i
                break
    if idx < 0 or tone < 1 or tone > 4:
        return syl
    vowel = syl[idx]
    marks = TONE_MARKS.get(vowel)
    if not marks:
        return syl
    marked = syl[:idx] + marks[tone - 1] + syl[idx + 1 :]
    if marked[0] in "jqxy" and "ü" in marked:
        marked = marked.replace("ü", "u")
    return marked


def split_numbered(text: str) -> list[str]:
    cleaned = re.sub(r"[^A-Za-züÜvV:0-9]+", " ", text or "")
    parts: list[str] = []
    for token in cleaned.split():
        buf = ""
        for ch in token:
            buf += ch
            if ch in "12345":
                parts.append(buf)
                buf = ""
        if buf and re.search(r"[A-Za-zü]", buf, re.I):
            parts.append(buf)
    return parts


def format_pinyin_line(syllables: list[str], sentence: str) -> str:
    if not syllables:
        return ""
    words = [s for s in syllables if s]
    if not words:
        return ""
    words[0] = words[0][:1].upper() + words[0][1:]
    end = "."
    if sentence.endswith("？") or sentence.endswith("?"):
        end = "?"
    elif sentence.endswith("！") or sentence.endswith("!"):
        end = "!"
    return " ".join(words) + end


def pinyin_from_numbered(numbered: str, sentence: str) -> str:
    syllables = [numbered_syllable_to_tone(part) for part in split_numbered(numbered)]
    if len(syllables) != han_count(sentence):
        return ""
    return format_pinyin_line(syllables, sentence)


def dictionary_tone(char: str, syllable: str) -> str:
    """Keep dictionary tones: yi1, bu4, and ge4, not sandhi or neutral ge."""
    if char == "一":
        return "yī"
    if char == "不":
        return "bù"
    if char == "个" and syllable.lower() in {"ge", "gè"}:
        return "Gè" if syllable[:1].isupper() else "gè"
    return syllable


def pinyin_from_engine(sentence: str) -> str:
    chars = HAN_RE.findall(sentence)
    if not chars:
        return ""
    try:
        import jieba
    except ImportError:
        jieba = None

    syllables: list[str] = []
    if jieba is not None:
        for word in jieba.lcut(sentence):
            han = HAN_RE.findall(word)
            if not han:
                continue
            if word == "了":
                syllables.append("le")
                continue
            rows = pinyin(word, style=Style.TONE, heteronym=False, errors="ignore")
            got = [row[0] for row in rows if row and row[0] and not HAN_RE.fullmatch(row[0])]
            if len(got) != len(han):
                got = []
                for ch in han:
                    one = pinyin(ch, style=Style.TONE, heteronym=False)
                    got.append(one[0][0] if one and one[0] else "")
            syllables.extend(got)
    if len(syllables) != len(chars):
        syllables = []
        for ch in chars:
            one = pinyin(ch, style=Style.TONE, heteronym=False)
            syllables.append(one[0][0] if one and one[0] else "")
    if len(syllables) != len(chars) or any(not s for s in syllables):
        return ""
    syllables = [dictionary_tone(ch, syl) for ch, syl in zip(chars, syllables)]
    return format_pinyin_line(syllables, sentence)


def display_sentence(sentence: str, card_hanzi: str, t2s, s2t) -> str | None:
    text = (sentence or "").strip()
    if not text:
        return None
    if card_hanzi in text:
        return text
    simplified = t2s.convert(text)
    if card_hanzi in simplified:
        return simplified
    traditional = s2t.convert(text)
    if card_hanzi in traditional:
        return traditional
    return None


def usable_sentence(zh: str, en: str) -> bool:
    if not zh or not en:
        return False
    n = han_count(zh)
    if n < 4 or n > 24:
        return False
    if BAD_EN.search(en) or BAD_ZH.search(zh):
        return False
    if re.search(r"[A-Za-z]{4,}", zh):
        return False
    if "我在学" in zh:
        return False
    return True


def score_sentence(zh: str, source: str, card_hanzi: str, words: list[str]) -> tuple:
    n = han_count(zh)
    source_rank = {"hsk3": 0, "tatoeba": 1, "zhongdex": 2, "card": 0, "generated": 0}.get(
        source, 3
    )
    word_hit = 0 if any(word and word in zh for word in words) else 1
    length_penalty = abs(n - 12)
    punct = 0 if zh[-1:] in "。！？" else 1
    return (source_rank, word_hit, punct, length_penalty, n)


def load_tatoeba(cache: Path, t2s) -> list[dict]:
    cmn_path = cache / "cmn_sentences.tsv"
    eng_path = cache / "eng_sentences.tsv"
    trans_path = cache / "cmn_transcriptions.tsv"
    links_path = cache / "links.tar.bz2"
    if not all(p.exists() for p in (cmn_path, eng_path, trans_path, links_path)):
        return []

    cmn: dict[int, str] = {}
    with cmn_path.open(encoding="utf-8") as fh:
        for line in fh:
            sid, _lang, text = line.rstrip("\n").split("\t", 2)
            cmn[int(sid)] = text

    trans: dict[int, str] = {}
    with trans_path.open(encoding="utf-8") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 5 or parts[2] != "Latn":
                continue
            sid = int(parts[0])
            user = parts[3]
            numbered = parts[4]
            prev = trans.get(sid)
            if prev is None or user:
                trans[sid] = numbered

    cmn_ids = set(cmn)
    links: dict[int, list[int]] = defaultdict(list)
    with tarfile.open(links_path, "r:bz2") as tar:
        member = tar.extractfile("links.csv")
        if member is None:
            return []
        for raw in member:
            a_s, b_s = raw.decode().strip().split("\t")
            a, b = int(a_s), int(b_s)
            if a in cmn_ids:
                links[a].append(b)

    need = {eid for ids in links.values() for eid in ids}
    eng: dict[int, str] = {}
    with eng_path.open(encoding="utf-8") as fh:
        for line in fh:
            sid, _lang, text = line.rstrip("\n").split("\t", 2)
            i = int(sid)
            if i in need:
                eng[i] = text

    rows = []
    for sid, text in cmn.items():
        english = next((eng[eid] for eid in links.get(sid, []) if eid in eng), "")
        if not english:
            continue
        rows.append(
            {
                "zh": text,
                "en": english.strip(),
                "numbered": trans.get(sid, ""),
                "source": "tatoeba",
            }
        )
    return rows


def load_hsk3(cache: Path) -> list[dict]:
    folder = cache / "hsk3" / "content"
    if not folder.exists():
        folder = cache / "hsk3"
    rows = []
    for path in sorted(folder.glob("L*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            zh = (item.get("example_zh") or "").strip()
            en = (item.get("example_en") or "").strip()
            py = (item.get("example_pinyin") or "").strip()
            if zh and en:
                rows.append({"zh": zh, "en": en, "numbered": "", "pinyin": py, "source": "hsk3"})
    return rows


def load_zhongdex(cache: Path) -> list[dict]:
    path = cache / "zhongdex" / "sentences.jsonl"
    if not path.exists():
        return []
    rows = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            item = json.loads(line)
            zh = (item.get("hanzi") or "").strip()
            en = (item.get("english") or "").strip()
            if zh and en:
                rows.append({"zh": zh, "en": en, "numbered": "", "source": "zhongdex"})
    return rows


def related_words(card: dict, enrich: dict) -> list[str]:
    entry = (enrich.get("cards") or {}).get(card["id"]) or {}
    words = []
    example = (card.get("example") or "").strip()
    if example and han_count(example) <= 6:
        words.append(example)
    for word in entry.get("words") or []:
        hanzi = (word.get("hanzi") or "").strip()
        if hanzi:
            words.append(hanzi)
    return words


def normalize_marked_pinyin(raw: str, sentence: str) -> str:
    text = (raw or "").strip()
    if not text:
        return ""
    text = (
        text.replace("。", " ")
        .replace("？", " ")
        .replace("！", " ")
        .replace("，", " ")
        .replace(",", " ")
        .replace(".", " ")
        .replace("?", " ")
        .replace("!", " ")
    )
    parts = [part for part in text.split() if re.search(r"[A-Za-züÜ]", part)]
    chars = HAN_RE.findall(sentence)
    if len(parts) != len(chars):
        return ""
    parts = [dictionary_tone(ch, part) for ch, part in zip(chars, parts)]
    return format_pinyin_line(parts, sentence)


def make_row(zh: str, en: str, source: str, numbered: str = "", marked: str = "") -> dict | None:
    py = normalize_marked_pinyin(marked, zh) if marked else ""
    if not py and numbered:
        py = pinyin_from_numbered(numbered, zh)
    if not py:
        py = pinyin_from_engine(zh)
    if not py:
        return None
    if len(py.replace(" ", "").rstrip("。？！")) < 2:
        return None
    return {"zh": zh, "pinyin": py, "en": en.strip(), "source": source}


def pick_examples(card: dict, indexed: dict[str, list[dict]], enrich: dict, t2s, s2t) -> list[dict]:
    hanzi = card["hanzi"]
    preferred = CURATED.get(hanzi) or FALLBACKS.get(hanzi)
    if preferred:
        rows = []
        for zh, en in preferred:
            shown = display_sentence(zh, hanzi, t2s, s2t) or zh
            row = make_row(shown, en, "generated")
            if row:
                rows.append(row)
        if len(rows) >= 2:
            return rows[:3]

    words = related_words(card, enrich)
    candidates = []
    seen = set()

    card_ex = (card.get("example") or "").strip()
    card_en = (card.get("exampleEn") or "").strip()
    shown = display_sentence(card_ex, hanzi, t2s, s2t)
    if shown and usable_sentence(shown, card_en) and any(p in shown for p in "。！？"):
        candidates.append(
            {
                "zh": shown,
                "en": card_en,
                "numbered": "",
                "source": "card",
            }
        )

    for item in indexed.get(hanzi, []):
        shown = display_sentence(item["zh"], hanzi, t2s, s2t)
        if not shown or not usable_sentence(shown, item["en"]):
            continue
        key = shown
        if key in seen:
            continue
        seen.add(key)
        candidates.append(
            {
                "zh": shown,
                "en": item["en"],
                "numbered": item.get("numbered") or "",
                "pinyin": item.get("pinyin") or "",
                "source": item["source"],
            }
        )

    candidates.sort(key=lambda item: score_sentence(item["zh"], item["source"], hanzi, words))

    picked: list[dict] = []
    used_zh = set()
    for item in candidates:
        if item["zh"] in used_zh:
            continue
        row = make_row(
            item["zh"],
            item["en"],
            item["source"],
            item.get("numbered") or "",
            item.get("pinyin") or "",
        )
        if not row:
            continue
        picked.append(row)
        used_zh.add(item["zh"])
        if len(picked) >= 3:
            break

    if len(picked) < 2:
        for zh, en in FALLBACKS.get(hanzi, []):
            shown = display_sentence(zh, hanzi, t2s, s2t) or zh
            if shown in used_zh:
                continue
            row = make_row(shown, en, "generated")
            if not row:
                continue
            picked.append(row)
            used_zh.add(shown)
            if len(picked) >= 3:
                break
    elif len(picked) < 3:
        for zh, en in FALLBACKS.get(hanzi, []):
            shown = display_sentence(zh, hanzi, t2s, s2t) or zh
            if shown in used_zh:
                continue
            row = make_row(shown, en, "generated")
            if not row:
                continue
            picked.append(row)
            break

    return picked[:3]


def index_sentences(rows: list[dict], t2s) -> dict[str, list[dict]]:
    indexed: dict[str, list[dict]] = defaultdict(list)
    for item in rows:
        chars = set(HAN_RE.findall(item["zh"]))
        chars.update(HAN_RE.findall(t2s.convert(item["zh"])))
        for ch in chars:
            indexed[ch].append(item)
    return indexed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    args = parser.parse_args()

    t2s, s2t = load_opencc()
    vocab = json.loads(VOCAB.read_text(encoding="utf-8"))
    enrich_path = REPO_ROOT / "data" / "enrich.json"
    enrich = json.loads(enrich_path.read_text(encoding="utf-8")) if enrich_path.exists() else {}

    corpus = []
    corpus.extend(load_hsk3(args.cache))
    corpus.extend(load_tatoeba(args.cache, t2s))
    corpus.extend(load_zhongdex(args.cache))
    if not corpus:
        print("No corpus files found in", args.cache, file=sys.stderr)
        return 1
    indexed = index_sentences(corpus, t2s)

    cards_out = {}
    missing = []
    short = []
    char_cards = [card for card in vocab.get("cards") or [] if len(card.get("hanzi") or "") == 1]
    for card in char_cards:
        rows = pick_examples(card, indexed, enrich, t2s, s2t)
        if len(rows) < 2:
            if not rows:
                missing.append(card["hanzi"])
            else:
                short.append(card["hanzi"])
        if rows:
            cards_out[card["id"]] = rows

    payload = {
        "attribution": ATTRIBUTION,
        "cards": cards_out,
        "counts": {
            "characterCards": len(char_cards),
            "withExamples": len(cards_out),
            "withTwoOrMore": sum(1 for rows in cards_out.values() if len(rows) >= 2),
        },
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"wrote {OUT}  character cards {len(char_cards)}  "
        f"with examples {len(cards_out)}  with 2+ {payload['counts']['withTwoOrMore']}"
    )
    if missing:
        print("missing:", "".join(missing), file=sys.stderr)
    if short:
        print("short:", "".join(short), file=sys.stderr)
    return 0 if not missing and not short else 2


if __name__ == "__main__":
    raise SystemExit(main())
