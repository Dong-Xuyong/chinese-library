# Data sources for the level-1 supplement

`data/common-3500.json` is the committed source for characters from the
通用规范汉字表 (Table of General Standard Chinese Characters) level-1 list that
were missing from this app. `build/parse_vocab.py` appends those cards after
it assigns ids to Obsidian notes, and does not overwrite an Obsidian card that
already uses the same hanzi. `build/merge_character_batches.py` fills any
character entry the batches do not already contain.

`data/level-1.txt` is the level-1 list, one simplified character per line.
`build/check_level1_coverage.py` checks that `data/characters.json` contains
each of those 3,500 characters as its own entry. A traditional form does not
count as the simplified character.

Regenerate the supplement (this does not edit `vocab.json` by itself):

```bash
python build/build_common3500.py --cache /path/to/sources
```

The cache directory needs:

| File | Source |
| --- | --- |
| `level-1.txt` | <https://github.com/shengdoushi/common-standard-chinese-characters-table> `level-1.txt` |
| `cedict.txt` | CC-CEDICT, <https://www.mdbg.net/chinese/dictionary?page=cc-cedict> |
| `dictionary.txt` | Make Me a Hanzi, <https://github.com/skishore/makemeahanzi> |
| `Unihan.zip` | Unicode 17.0.0 Unihan, <https://www.unicode.org/Public/17.0.0/ucd/Unihan.zip> |
| `CJKRadicals.txt` | Unicode 17.0.0, <https://www.unicode.org/Public/17.0.0/ucd/CJKRadicals.txt> |
| `junda.tsv` | Jun Da modern Chinese character frequency list (GB18030), <https://lingua.mtsu.edu/chinese-computing/statistics/char/download.php?Which=MO> |

## What each source is used for

- **CC-CEDICT** (Creative Commons Attribution-ShareAlike 4.0): tone-marked pinyin, the short English gloss, and an example word or phrase with its English gloss. Card glosses and example translations in the supplement are adapted from CC-CEDICT.
- **Unihan** (`kMandarin`, `kDefinition`, `kRSUnicode`; Unicode License, <https://www.unicode.org/license.txt>): fallback reading and gloss, and the Kangxi radical when Make Me a Hanzi has no decomposition.
- **Make Me a Hanzi `dictionary.txt`** (LGPL-3.0-or-later; derived from Unihan and CJKlib): radical and ideographic-description structure. `graphics.txt` is not used.
- **Jun Da frequency list**: `frequencyRank` and most-frequent-first order only. Copyright 2004 Jun Da (笪骏).
- **Level-1 table**: the set of characters. The list republished by shengdoushi follows the PRC standard 通用规范汉字表.

Origin and history are left empty. Nothing in the supplement is an invented etymology.

## Flashcard enrichment

`data/enrich.json` is the offline subset for words already in `data/vocab.json`.
Rebuild it with `python build/build_enrich.py` (the full CC-CEDICT and Make Me a
Hanzi files stay in `build/cache/`, which is not committed).

- Card pinyin, part of speech, gloss, and example are used when the card already has them.
- A missing part of speech or gloss is filled from **CC-CEDICT** (Creative Commons Attribution-ShareAlike 4.0).
- Radical and components come from **Make Me a Hanzi** `dictionary.txt` (Arphic Public License / LGPL-3.0-or-later; derived data). https://github.com/skishore/makemeahanzi Forms in the CJK Radicals Supplement (U+2E80–U+2EFF) and Kangxi Radicals (U+2F00–U+2FDF) blocks are replaced with the ordinary character from Unicode’s Equivalent_Unified_Ideograph property (`build/EquivalentUnifiedIdeograph.txt`, Unicode License). A radical with no equivalent is left out.
- Related words are common compounds from the classic HSK 2.0 lists, levels 1–6 (`build/hsk-1-6.json`, drawn from the exclusive old lists in [complete-hsk-vocabulary](https://github.com/drkameleon/complete-hsk-vocabulary)). A lower level comes first, then the shorter word. A longer card uses compounds that contain the whole word, or compounds of its distinctive character, and does not fill the list from a very common character such as 子 or 一. Proper nouns, surnames, and senses tagged archaic, variant, Japan-only, or Taiwan-only are skipped. Each gloss is the first ordinary sense, kept to about four words. A card shows zero to three words.
- Usage notes and example sentences are written only for HSK 1–4 words in this deck, a few function words, and a handful of cards at the front of the practice list. They are marked `"source": "generated"` (examples also use `"exampleSource": "generated"`) for later review. Other cards leave those sections empty.

## Character usage examples

`data/examples.json` holds 2–3 everyday sentences for every single-character card.
The practice card and the library detail sheet read this file. Rebuild it with
`python build/build_examples.py` after putting the source files in `build/cache/`
(see the script docstring). The committed JSON is what the site serves.

- **Tatoeba** sentence pairs and Mandarin transcriptions (Creative Commons Attribution 2.0 FR): https://tatoeba.org/en/downloads
- **hsk3-vocabulary** example sentences by Yujay (CC BY 4.0): https://github.com/itsyujay/hsk3-vocabulary and https://hanzidrill.com/open-data
- **Zhongdex** example sentences (CC BY-SA 4.0): https://github.com/saymei/zhongdex
- Sentences marked `"source": "generated"` were written for this deck when the corpora had fewer than two usable examples, or when a corpus sentence was a poor fit. Pinyin uses standard dictionary tones.

To extend coverage after the deck changes, add the new character to the fallback lists if needed and rerun the builder. The app itself does not call a translation API.

## Not filled from a dictionary example

These five characters have a gloss and structure, and no CC-CEDICT compound of 2–4 characters to use as an example: 玖, 叁, 柒, 捌, 艘.
