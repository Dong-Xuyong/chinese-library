#!/usr/bin/env python3
"""Build data/character-memory.json from characters.json.

Mnemonics are memory aids, not etymology. Structure, origin, and history
points are shortened from the existing character records. Empty origin or
history stays empty; this script does not invent replacements.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from character_memory_overrides import OVERRIDES

REPO = Path(__file__).resolve().parent.parent
CHARACTERS = REPO / "data" / "characters.json"
OUT = REPO / "data" / "character-memory.json"

STOP = {
    "a", "an", "the", "to", "of", "and", "or", "in", "on", "for", "with", "as",
    "by", "from", "at", "is", "be", "its", "it", "this", "that", "into", "than",
}

RADICAL = {
    "氵": ("water", "💧"),
    "水": ("water", "💧"),
    "亻": ("person", "🧍"),
    "人": ("person", "🧍"),
    "扌": ("hand", "✋"),
    "手": ("hand", "✋"),
    "口": ("mouth", "👄"),
    "木": ("wood", "🌳"),
    "艹": ("grass", "🌿"),
    "艸": ("grass", "🌿"),
    "讠": ("speech", "💬"),
    "言": ("speech", "💬"),
    "忄": ("heart", "❤️"),
    "心": ("heart", "❤️"),
    "女": ("woman", "👩"),
    "日": ("sun", "☀️"),
    "月": ("moon", "🌙"),
    "钅": ("metal", "🪙"),
    "金": ("metal", "🪙"),
    "纟": ("silk", "🧵"),
    "糸": ("silk", "🧵"),
    "辶": ("walk", "🚶"),
    "辵": ("walk", "🚶"),
    "宀": ("roof", "🏠"),
    "土": ("earth", "🟤"),
    "火": ("fire", "🔥"),
    "灬": ("fire", "🔥"),
    "石": ("stone", "🪨"),
    "山": ("mountain", "⛰️"),
    "目": ("eye", "👁️"),
    "足": ("foot", "🦶"),
    "⻊": ("foot", "🦶"),
    "虫": ("insect", "🐛"),
    "贝": ("shell", "🐚"),
    "貝": ("shell", "🐚"),
    "刂": ("knife", "🔪"),
    "刀": ("knife", "🔪"),
    "疒": ("sickness", "🤒"),
    "饣": ("food", "🍚"),
    "食": ("food", "🍚"),
    "犭": ("dog", "🐕"),
    "犬": ("animal", "🐕"),
    "衤": ("clothing", "👕"),
    "衣": ("clothing", "👕"),
    "礻": ("rite", "🕯️"),
    "示": ("rite", "🕯️"),
    "冫": ("ice", "🧊"),
    "阝": ("mound or city", "⛰️"),
    "阜": ("mound", "⛰️"),
    "邑": ("city", "🏙️"),
    "⺼": ("flesh", "🥩"),
    "肉": ("flesh", "🥩"),
    "⺮": ("bamboo", "🎋"),
    "竹": ("bamboo", "🎋"),
    "王": ("jade", "💎"),
    "玉": ("jade", "💎"),
    "禾": ("grain", "🌾"),
    "米": ("rice", "🍚"),
    "马": ("horse", "🐴"),
    "馬": ("horse", "🐴"),
    "鸟": ("bird", "🐦"),
    "鳥": ("bird", "🐦"),
    "鱼": ("fish", "🐟"),
    "魚": ("fish", "🐟"),
    "雨": ("rain", "🌧️"),
    "门": ("gate", "🚪"),
    "門": ("gate", "🚪"),
    "车": ("cart", "🚗"),
    "車": ("cart", "🚗"),
    "力": ("strength", "💪"),
    "又": ("hand", "✋"),
    "大": ("big", "👐"),
    "小": ("small", "🔹"),
    "子": ("child", "👶"),
    "田": ("field", "🌾"),
    "广": ("shelter", "🏚️"),
    "尸": ("body", "🧍"),
    "弓": ("bow", "🏹"),
    "矢": ("arrow", "🏹"),
    "戈": ("halberd", "🗡️"),
    "斤": ("axe", "🪓"),
    "皿": ("dish", "🍽️"),
    "缶": ("jar", "🏺"),
    "网": ("net", "🕸️"),
    "罒": ("net", "🕸️"),
    "羊": ("sheep", "🐑"),
    "牛": ("ox", "🐂"),
    "牜": ("ox", "🐂"),
    "豕": ("pig", "🐷"),
    "隹": ("bird", "🐦"),
    "页": ("head", "🙂"),
    "頁": ("head", "🙂"),
    "耳": ("ear", "👂"),
    "舌": ("tongue", "👅"),
    "齿": ("tooth", "🦷"),
    "齒": ("tooth", "🦷"),
    "骨": ("bone", "🦴"),
    "髟": ("hair", "💇"),
    "彡": ("hair", "💇"),
    "巾": ("cloth", "🧣"),
    "革": ("leather", "🟫"),
    "韦": ("leather", "🟫"),
    "韋": ("leather", "🟫"),
    "穴": ("cave", "🕳️"),
    "户": ("door", "🚪"),
    "戶": ("door", "🚪"),
    "囗": ("enclosure", "⬜"),
    "匚": ("box", "📦"),
    "匸": ("hiding", "📦"),
    "凵": ("container", "📦"),
    "卩": ("seal", "🔖"),
    "厂": ("cliff", "🪨"),
    "广": ("shelter", "🏚️"),
    "廴": ("stride", "🚶"),
    "彳": ("step", "🚶"),
    "夊": ("go", "🚶"),
    "夂": ("go", "🚶"),
    "攵": ("strike", "👊"),
    "攴": ("strike", "👊"),
    "殳": ("weapon", "🗡️"),
    "比": ("compare", "⚖️"),
    "毛": ("fur", "🧶"),
    "气": ("steam", "💨"),
    "爪": ("claw", "🐾"),
    "爫": ("claw", "🐾"),
    "父": ("father", "👨"),
    "爻": ("lines", "✖️"),
    "爿": ("split wood", "🪵"),
    "片": ("slice", "🪵"),
    "牙": ("tooth", "🦷"),
    "瓜": ("melon", "🍈"),
    "瓦": ("tile", "🧱"),
    "甘": ("sweet", "🍬"),
    "生": ("birth", "🌱"),
    "用": ("use", "🧰"),
    "白": ("white", "⚪"),
    "皮": ("skin", "🩹"),
    "皿": ("dish", "🍽️"),
    "矛": ("spear", "🗡️"),
    "立": ("stand", "🧍"),
    "竹": ("bamboo", "🎋"),
    "米": ("rice", "🍚"),
    "缶": ("jar", "🏺"),
    "羊": ("sheep", "🐑"),
    "羽": ("feather", "🪶"),
    "老": ("old", "👴"),
    "而": ("and", "➡️"),
    "耒": ("plow", "🚜"),
    "耳": ("ear", "👂"),
    "聿": ("brush", "🖌️"),
    "肉": ("flesh", "🥩"),
    "臣": ("minister", "🙇"),
    "自": ("self", "👃"),
    "至": ("arrive", "📍"),
    "臼": ("mortar", "🥣"),
    "舌": ("tongue", "👅"),
    "舛": ("oppose", "↔️"),
    "舟": ("boat", "⛵"),
    "艮": ("still", "🛑"),
    "色": ("color", "🎨"),
    "艸": ("grass", "🌿"),
    "虍": ("tiger", "🐯"),
    "虫": ("insect", "🐛"),
    "血": ("blood", "🩸"),
    "行": ("walk", "🚶"),
    "衣": ("clothing", "👕"),
    "襾": ("cover", "🧢"),
    "見": ("see", "👀"),
    "见": ("see", "👀"),
    "角": ("horn", "📐"),
    "谷": ("valley", "🏞️"),
    "豆": ("bean", "🫘"),
    "豕": ("pig", "🐷"),
    "豸": ("beast", "🐆"),
    "貝": ("shell", "🐚"),
    "赤": ("red", "🔴"),
    "走": ("run", "🏃"),
    "足": ("foot", "🦶"),
    "身": ("body", "🧍"),
    "車": ("cart", "🚗"),
    "辛": ("bitter", "😣"),
    "辰": ("morning", "🌅"),
    "辵": ("walk", "🚶"),
    "邑": ("city", "🏙️"),
    "酉": ("wine", "🍷"),
    "釆": ("distinguish", "🔎"),
    "里": ("village", "🏘️"),
    "金": ("metal", "🪙"),
    "長": ("long", "📏"),
    "长": ("long", "📏"),
    "門": ("gate", "🚪"),
    "阜": ("mound", "⛰️"),
    "隶": ("slave", "⛓️"),
    "隹": ("bird", "🐦"),
    "雨": ("rain", "🌧️"),
    "青": ("blue-green", "💚"),
    "非": ("wrong", "❌"),
    "面": ("face", "🙂"),
    "革": ("leather", "🟫"),
    "韋": ("leather", "🟫"),
    "韭": ("leek", "🌱"),
    "音": ("sound", "🔊"),
    "頁": ("head", "🙂"),
    "風": ("wind", "💨"),
    "风": ("wind", "💨"),
    "飛": ("fly", "🕊️"),
    "飞": ("fly", "🕊️"),
    "食": ("food", "🍚"),
    "首": ("head", "🙂"),
    "香": ("fragrance", "🌸"),
    "馬": ("horse", "🐴"),
    "骨": ("bone", "🦴"),
    "高": ("tall", "📏"),
    "髟": ("hair", "💇"),
    "鬥": ("fight", "🥊"),
    "鬯": ("wine", "🍷"),
    "鬲": ("cauldron", "🍲"),
    "鬼": ("ghost", "👻"),
    "魚": ("fish", "🐟"),
    "鳥": ("bird", "🐦"),
    "鹵": ("salt", "🧂"),
    "鹿": ("deer", "🦌"),
    "麥": ("wheat", "🌾"),
    "麦": ("wheat", "🌾"),
    "麻": ("hemp", "🌿"),
    "黃": ("yellow", "🟡"),
    "黄": ("yellow", "🟡"),
    "黍": ("millet", "🌾"),
    "黑": ("black", "⚫"),
    "黹": ("embroidery", "🧵"),
    "黽": ("frog", "🐸"),
    "鼎": ("tripod", "🍲"),
    "鼓": ("drum", "🥁"),
    "鼠": ("rat", "🐀"),
    "鼻": ("nose", "👃"),
    "齊": ("even", "📏"),
    "齐": ("even", "📏"),
    "齒": ("tooth", "🦷"),
    "龍": ("dragon", "🐉"),
    "龙": ("dragon", "🐉"),
    "龜": ("turtle", "🐢"),
    "龟": ("turtle", "🐢"),
    "龠": ("flute", "🎶"),
    "旦": ("dawn", "🌅"),
    "可": ("can", "✅"),
    "八": ("eight", "8️⃣"),
    "二": ("two", "2️⃣"),
    "三": ("three", "3️⃣"),
    "四": ("four", "4️⃣"),
    "五": ("five", "5️⃣"),
    "六": ("six", "6️⃣"),
    "七": ("seven", "7️⃣"),
    "九": ("nine", "9️⃣"),
    "青": ("blue-green", "💚"),
    "乍": ("sudden", "⚡"),
    "寺": ("temple", "🛕"),
    "者": ("person", "🧍"),
    "昜": ("bright", "☀️"),
    "堇": ("clay", "🟤"),
    "侖": ("order", "📚"),
    "夕": ("evening", "🌆"),
    "工": ("work", "🛠️"),
    "文": ("writing", "✍️"),
    "斗": ("dipper", "🥄"),
    "斤": ("axe", "🪓"),
    "方": ("square", "⬛"),
    "无": ("without", "🚫"),
    "旡": ("without", "🚫"),
    "曰": ("say", "💬"),
    "欠": ("yawn", "😮"),
    "止": ("stop", "🛑"),
    "歹": ("death", "💀"),
    "殳": ("weapon", "🗡️"),
    "毋": ("do not", "🚫"),
    "母": ("mother", "👩"),
    "氏": ("clan", "🏷️"),
    "民": ("people", "👥"),
    "氺": ("water", "💧"),
    "灬": ("fire", "🔥"),
    "爫": ("claw", "🐾"),
    "罓": ("net", "🕸️"),
    "罒": ("net", "🕸️"),
    "耂": ("old", "👴"),
    "肀": ("brush", "🖌️"),
    "艹": ("grass", "🌿"),
    "虍": ("tiger", "🐯"),
    "衤": ("clothing", "👕"),
    "西": ("west", "⬅️"),
    "覀": ("west", "⬅️"),
    "见": ("see", "👀"),
    "讠": ("speech", "💬"),
    "贝": ("shell", "🐚"),
    "车": ("cart", "🚗"),
    "钅": ("metal", "🪙"),
    "长": ("long", "📏"),
    "门": ("gate", "🚪"),
    "阝": ("mound or city", "⛰️"),
    "饣": ("food", "🍚"),
    "马": ("horse", "🐴"),
    "鱼": ("fish", "🐟"),
    "鸟": ("bird", "🐦"),
    "麦": ("wheat", "🌾"),
    "黄": ("yellow", "🟡"),
    "黾": ("frog", "🐸"),
    "齐": ("even", "📏"),
    "齿": ("tooth", "🦷"),
    "龙": ("dragon", "🐉"),
    "龟": ("turtle", "🐢"),
    "丨": ("vertical stroke", "丨"),
    "丶": ("dot", "•"),
    "丿": ("slash", "丿"),
    "乀": ("stroke", "乀"),
    "乙": ("second stem", "乙"),
    "亅": ("hook", "亅"),
    "亠": ("lid", "亠"),
    "冖": ("cover", "冖"),
    "冫": ("ice", "🧊"),
    "几": ("table", "🪑"),
    "凵": ("container", "📦"),
    "勹": ("wrap", "勹"),
    "匕": ("ladle", "🥄"),
    "匚": ("box", "📦"),
    "十": ("ten", "🔟"),
    "卜": ("divination", "🔮"),
    "卩": ("seal", "🔖"),
    "厂": ("cliff", "🪨"),
    "厶": ("private", "🔒"),
    "又": ("again", "🔁"),
    "寸": ("inch", "📏"),
    "尢": ("lame", "🦵"),
    "巳": ("sixth stem", "巳"),
    "己": ("self", "己"),
    "已": ("already", "已"),
    "巾": ("cloth", "🧣"),
    "幺": ("tiny", "🔹"),
    "彑": ("snout", "🐽"),
    "彡": ("hair", "💇"),
    "彳": ("step", "🚶"),
    "忄": ("heart", "❤️"),
    "扌": ("hand", "✋"),
    "氵": ("water", "💧"),
    "灬": ("fire", "🔥"),
    "爫": ("claw", "🐾"),
    "犭": ("dog", "🐕"),
    "礻": ("rite", "🕯️"),
    "罒": ("net", "🕸️"),
    "耂": ("old", "👴"),
    "⺼": ("flesh", "🥩"),
    "艹": ("grass", "🌿"),
    "辶": ("walk", "🚶"),
    "阝": ("place", "📍"),
}

KEYWORD_EMOJI = [
    (r"\bcheck|investigat|examin|inspect|search\b", "🔍"),
    (r"\bwarm|temperature|gentle\b", "🌡️"),
    (r"\bdregs|residue|trash|scum|leftover\b", "🗑️"),
    (r"\bfactory|yard|workshop\b", "🏭"),
    (r"\bcrystal\b", "💎"),
    (r"\bwater|river|rain|sea|lake|wet|wash|flow\b", "💧"),
    (r"\bfire|burn|flame|heat\b", "🔥"),
    (r"\bwood|tree|forest|timber\b", "🌳"),
    (r"\bsun|day|bright|light\b", "☀️"),
    (r"\bmoon|night|month\b", "🌙"),
    (r"\bperson|people|man|human\b", "🧍"),
    (r"\bwoman|mother|girl|female\b", "👩"),
    (r"\bchild|son|baby\b", "👶"),
    (r"\bheart|feel|emotion|love|mind\b", "💗"),
    (r"\bspeak|speech|say|talk|word|language\b", "💬"),
    (r"\bhand|hold|grasp|beat|hit\b", "✋"),
    (r"\beye|see|look|watch|view\b", "👀"),
    (r"\bmouth|eat|drink|taste\b", "👄"),
    (r"\bfood|rice|meal|grain\b", "🍚"),
    (r"\bhome|house|family|roof\b", "🏠"),
    (r"\bmountain|hill\b", "⛰️"),
    (r"\bstone|rock\b", "🪨"),
    (r"\bmetal|gold|iron|money\b", "🪙"),
    (r"\bhorse\b", "🐴"),
    (r"\bbird\b", "🐦"),
    (r"\bfish\b", "🐟"),
    (r"\bdog\b", "🐕"),
    (r"\binsect|bug\b", "🐛"),
    (r"\bgrass|plant|flower\b", "🌿"),
    (r"\bwalk|go|run|travel\b", "🚶"),
    (r"\bgate|door\b", "🚪"),
    (r"\bcart|vehicle|car\b", "🚗"),
    (r"\bknife|cut|blade\b", "🔪"),
    (r"\bsick|illness|disease\b", "🤒"),
    (r"\bcloth|wear|garment\b", "👕"),
    (r"\brain\b", "🌧️"),
    (r"\bwind\b", "💨"),
    (r"\bice|cold|freeze\b", "🧊"),
    (r"\bearth|soil|ground|land\b", "🟤"),
    (r"\bcity|country|nation\b", "🏙️"),
    (r"\bbook|study|learn|school\b", "📚"),
    (r"\bone\b", "1️⃣"),
    (r"\btwo\b", "2️⃣"),
    (r"\bthree\b", "3️⃣"),
    (r"\bgood\b", "👍"),
    (r"\bbig|large\b", "👐"),
    (r"\bsmall\b", "🔹"),
    (r"\bsurname\b", "🏷️"),
    (r"\bparticle|grammatical\b", "🔤"),
]


def clean_meaning(text: str) -> str:
    text = (text or "").strip()
    text = text.replace("（", "(").replace("）", ")")
    text = re.sub(r"\s+", " ", text)
    return text


def first_sense(meaning: str) -> str:
    meaning = clean_meaning(meaning)
    if not meaning:
        return "this character"
    part = re.split(r"[;/,]| \(", meaning, maxsplit=1)[0].strip()
    return part or meaning


def meaning_emoji(meaning: str, char: str) -> str:
    blob = f"{meaning} {char}".lower()
    for pattern, emoji in KEYWORD_EMOJI:
        if re.search(pattern, blob, re.I):
            return emoji
    if char in RADICAL:
        return RADICAL[char][1]
    return "🈶"


def lookup_component(glyph: str, chars: dict) -> tuple[str, str]:
    if glyph in RADICAL:
        return RADICAL[glyph]
    entry = chars.get(glyph)
    if entry:
        sense = first_sense(entry.get("meaning") or "")
        if sense.lower().startswith("surname"):
            sense = glyph
        emoji = meaning_emoji(entry.get("meaning") or "", glyph)
        return sense, emoji
    return glyph, "🔹"


def split_points(text: str, limit: int = 4) -> list[str]:
    text = clean_meaning(text)
    if not text:
        return []
    chunks = re.split(r"(?<=[.!?])\s+", text)
    points: list[str] = []
    for chunk in chunks:
        chunk = chunk.strip(" ;")
        if not chunk:
            continue
        if len(chunk) > 160 and ";" in chunk:
            bits = [b.strip() for b in chunk.split(";") if b.strip()]
            points.extend(bits)
        else:
            points.append(chunk)
        if len(points) >= limit:
            break
    return points[:limit]


def type_plain(kind: str) -> str:
    kind = (kind or "").strip()
    table = {
        "phono-semantic": "Meaning part plus sound part",
        "pictophonetic": "Meaning part plus sound part",
        "phonosemantic": "Meaning part plus sound part",
        "phono-semantic (simplified)": "Simplified form of a meaning-plus-sound character",
        "simplified phono-semantic": "Simplified form of a meaning-plus-sound character",
        "pictograph": "Picture of a thing",
        "simplified pictograph": "Simplified picture of a thing",
        "ideograph": "A drawn idea, not a picture of an object",
        "ideographic": "A drawn idea, not a picture of an object",
        "compound": "Two or more parts combined",
        "compound ideograph": "Parts combined to suggest an idea",
        "compound-ideograph": "Parts combined to suggest an idea",
        "associative": "Parts combined to suggest an idea",
        "simplified": "Simplified from a traditional form",
        "simplified compound": "Simplified compound",
        "left-right": "Left-right layout",
        "top-bottom": "Top-bottom layout",
        "left-middle-right": "Left, middle, and right layout",
        "top-middle-bottom": "Top, middle, and bottom layout",
        "overlay": "Parts written through each other",
        "enclosure": "One part wraps another",
        "left-enclosure": "Left side wraps the rest",
        "top-enclosure": "Top wraps the rest",
        "bottom-enclosure": "Bottom wraps the rest",
        "top-left-enclosure": "Top-left wrap",
        "top-right-enclosure": "Top-right wrap",
        "bottom-left-enclosure": "Bottom-left wrap",
        "radical": "Used as a radical or standalone graph",
        "loan": "Borrowed graph",
    }
    return table.get(kind, kind or "Structure notes")


def role_plain(role: str) -> str:
    role = (role or "").strip()
    table = {
        "semantic": "meaning part",
        "phonetic": "sound part",
        "radical": "radical",
        "component": "component",
        "other": "part",
        "pictograph": "picture",
        "pictographic": "picture",
        "traditional": "traditional form",
        "semantic-remnant": "leftover meaning part",
        "phonetic-remnant": "leftover sound part",
    }
    return table.get(role, role or "part")


def structure_points(entry: dict, chars: dict) -> list[str]:
    comp = entry.get("composition") or {}
    points: list[str] = []
    kind = type_plain(comp.get("type") or "")
    formula = (comp.get("formula") or "").strip()
    if formula:
        points.append(f"{kind}: {formula}.")
    elif kind:
        points.append(f"{kind}.")
    for part in comp.get("parts") or []:
        glyph = part.get("char") or ""
        if not glyph:
            continue
        gloss, _emoji = lookup_component(glyph, chars)
        note = clean_meaning(part.get("note") or "")
        role = role_plain(part.get("role") or "")
        if note:
            points.append(f"{glyph} is the {role}: {note}.")
        elif gloss and gloss != glyph:
            points.append(f"{glyph} is the {role}: {gloss}.")
        else:
            points.append(f"{glyph} is a {role} in this character.")
    return points[:6]


def highlights_for(entry: dict, mnemonic: str, parts_info: list[dict]) -> list[str]:
    words: list[str] = []
    meaning = clean_meaning(entry.get("meaning") or "")
    for piece in re.split(r"[;/,]", meaning):
        piece = piece.strip()
        if piece and piece.lower() not in STOP and len(piece) > 1:
            words.append(piece)
    pinyin = (entry.get("pinyin") or "").strip()
    if pinyin:
        words.append(pinyin.split()[0])
    for info in parts_info:
        if info["gloss"] and info["gloss"] != info["char"]:
            words.append(info["gloss"])
        note = info.get("note") or ""
        for token in re.findall(r"[A-Za-z][A-Za-z'-]{2,}", note):
            if token.lower() not in STOP:
                words.append(token)
    # Keep unique, longest first so highlighting prefers phrases.
    seen = set()
    ordered = []
    for word in sorted(words, key=len, reverse=True):
        key = word.lower()
        if key in seen:
            continue
        if word.lower() in mnemonic.lower() or word.lower() in meaning.lower():
            seen.add(key)
            ordered.append(word)
    return ordered[:8]


def part_infos(entry: dict, chars: dict, override_emojis: dict | None) -> list[dict]:
    infos = []
    seen = set()
    for part in (entry.get("composition") or {}).get("parts") or []:
        glyph = part.get("char") or ""
        if not glyph or glyph in seen:
            continue
        seen.add(glyph)
        gloss, emoji = lookup_component(glyph, chars)
        note = clean_meaning(part.get("note") or "")
        if note:
            # Prefer a short gloss from the note when it starts with a plain word.
            head = re.split(r"[;,(]", note, maxsplit=1)[0].strip()
            if head and not re.search(r"[\u4e00-\u9fff]", head) and len(head) < 40:
                gloss = head
        if override_emojis and glyph in override_emojis:
            emoji = override_emojis[glyph]
        infos.append(
            {
                "char": glyph,
                "role": part.get("role") or "",
                "note": note,
                "gloss": gloss,
                "emoji": emoji,
            }
        )
    if not infos:
        glyph = entry.get("char") or ""
        gloss, emoji = lookup_component(glyph, chars)
        infos.append(
            {
                "char": glyph,
                "role": "other",
                "note": "",
                "gloss": first_sense(entry.get("meaning") or gloss),
                "emoji": emoji,
            }
        )
    return infos


def generated_mnemonic(entry: dict, infos: list[dict]) -> str:
    char = entry.get("char") or ""
    pinyin = (entry.get("pinyin") or "").strip() or "this reading"
    meaning = clean_meaning(entry.get("meaning") or "") or "this character"
    sense = first_sense(meaning)
    kind = ((entry.get("composition") or {}).get("type") or "").lower()
    formula = ((entry.get("composition") or {}).get("formula") or "").strip()
    origin = clean_meaning(entry.get("origin") or "")
    origin_hook = ""
    if origin:
        origin_hook = split_points(origin, 1)[0]
        origin_hook = re.sub(rf"^{re.escape(char)}\s*", "", origin_hook)
        origin_hook = origin_hook.rstrip(".")
        if len(origin_hook) > 110:
            origin_hook = origin_hook[:107].rstrip() + "…"

    semantic = [
        p
        for p in infos
        if "semantic" in (p["role"] or "")
        or p["role"] in {"radical", "pictograph", "pictographic"}
    ]
    phonetic = [p for p in infos if "phonetic" in (p["role"] or "")]
    variant = ord(char[0]) % 5 if char else 0

    def gloss_of(p: dict) -> str:
        if p.get("note"):
            head = re.split(r"[;,(]", p["note"], maxsplit=1)[0].strip()
            if head and len(head) < 42:
                return head
        return p["gloss"] if p["gloss"] != p["char"] else p["char"]

    def named(p: dict) -> str:
        return f"{p['emoji']} {p['char']} ({gloss_of(p)})"

    surname_only = meaning.lower().startswith("surname")

    if "phono" in kind or phonetic:
        sem = semantic[0] if semantic else (infos[0] if infos else None)
        pho = phonetic[0] if phonetic else (infos[1] if len(infos) > 1 else None)
        if sem and pho:
            scenes = [
                f"Keep {named(sem)} in view for {sense}, and let {named(pho)} carry the sound {pinyin}. That pair is {char}.",
                f"The {gloss_of(sem)} side {sem['emoji']}{sem['char']} tells you the topic is {sense}. The {pho['char']} side sounds near {pinyin}. Read the whole graph as {char}: {meaning}.",
                f"Say {pinyin} while you picture {named(sem)} beside {named(pho)}. The picture is a memory hook for {char}, meaning {meaning}.",
                f"{named(pho)} is only a sound cue for {pinyin}. The meaning sits with {named(sem)}: {sense}. Remember {char} that way.",
                f"If you see {sem['char']} and {pho['char']} together, think {sense} said {pinyin}. That is {char}.",
            ]
            text = scenes[variant]
        elif sem:
            text = f"The standout piece is {named(sem)}. Read {char} as {pinyin} and mean {meaning}."
        else:
            text = f"Hold the shape of {char}, say {pinyin}, and mean {meaning}."
    elif kind in {"pictograph", "simplified pictograph", "ideograph", "ideographic", "radical"} or len(infos) == 1:
        pic = infos[0]
        pic_label = f"{meaning_emoji(meaning, char)} {char} ({sense})"
        scenes = [
            f"Draw {pic_label} in your mind and label it {char} {pinyin}: {meaning}.",
            f"One picture is enough: {pic_label}. That picture is {char}, read {pinyin}, meaning {meaning}.",
            f"When {char} appears, see {pic_label} first. Then say {pinyin} for {sense}.",
            f"{pic_label} is the whole graph {char}. The reading is {pinyin}; the meaning is {meaning}.",
            f"Trace {char} as {pic_label}. The sound {pinyin} goes with {sense}.",
        ]
        text = scenes[variant]
        if origin_hook:
            text = f"{origin_hook}. {text}"
    elif "simplif" in kind:
        trad = next((p for p in infos if p["role"] == "traditional" or p["char"] != char), infos[0])
        text = (
            f"The older shape {named(trad)} was shortened to {char}. "
            f"Keep {meaning} with the reading {pinyin}."
        )
        if origin_hook:
            text = f"{origin_hook}. {text}"
    else:
        shown = " beside ".join(named(p) for p in infos[:3])
        scenes = [
            f"Set {shown} in one scene. That combination is {char} {pinyin}: {meaning}.",
            f"Look at {shown}. Together they cue {char}, read {pinyin}, meaning {meaning}.",
            f"Build {char} from {shown}. Say {pinyin} when the scene means {sense}.",
            f"{shown} share one square. The square is {char}: {meaning} ({pinyin}).",
            f"Name each piece — {shown} — then name the whole: {char} {pinyin}, {meaning}.",
        ]
        text = scenes[variant]
        if origin_hook:
            text = f"{origin_hook}. {text}"
        elif formula and "⿰" not in formula and "⿱" not in formula:
            text = f"{formula}. {text}"

    if surname_only:
        text += f" This dataset lists the surname reading for {char}."

    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > 260:
        text = text[:257].rstrip() + "…"
    return text


def build_one(char: str, entry: dict, chars: dict) -> dict:
    override = OVERRIDES.get(char) or {}
    infos = part_infos(entry, chars, override.get("partEmojis"))
    mnemonic = override.get("mnemonic") or generated_mnemonic(entry, infos)
    meaning_emo = override.get("meaningEmoji") or meaning_emoji(entry.get("meaning") or "", char)
    highlights = override.get("highlights") or highlights_for(entry, mnemonic, infos)
    part_emojis = {info["char"]: info["emoji"] for info in infos}
    if override.get("partEmojis"):
        part_emojis.update(override["partEmojis"])
    return {
        "mnemonic": mnemonic,
        "mnemonicLabel": "Not historical etymology",
        "meaningEmoji": meaning_emo,
        "highlights": highlights,
        "partEmojis": part_emojis,
        "parts": [
            {
                "char": info["char"],
                "emoji": part_emojis.get(info["char"], info["emoji"]),
                "gloss": info["gloss"],
                "role": info["role"],
            }
            for info in infos
        ],
        "structurePoints": structure_points(entry, chars),
        "originPoints": split_points(entry.get("origin") or ""),
        "historyPoints": split_points(entry.get("history") or ""),
    }


def main() -> int:
    data = json.loads(CHARACTERS.read_text(encoding="utf-8"))
    chars = data.get("characters") or {}
    memory = {ch: build_one(ch, entry, chars) for ch, entry in chars.items()}
    payload = {
        "generatedFrom": "data/characters.json",
        "count": len(memory),
        "note": "Mnemonics are memory aids, not etymology. Origin and history points are shortened from characters.json and left empty when the source text is empty.",
        "characters": memory,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(memory)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
