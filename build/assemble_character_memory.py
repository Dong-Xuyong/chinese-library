#!/usr/bin/env python3
"""Assemble compact data/character-memory.json from authored mnemonic batches."""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CHARACTERS = REPO / "data" / "characters.json"
BATCH_DIR = REPO / "data" / "mnemonic-batches"
OUT = REPO / "data" / "character-memory.json"


def main() -> int:
    chars = json.loads(CHARACTERS.read_text(encoding="utf-8"))["characters"]
    memory = {}
    for path in sorted(BATCH_DIR.glob("batch-*.json")):
        batch = json.loads(path.read_text(encoding="utf-8"))
        overlap = set(memory) & set(batch)
        if overlap:
            raise SystemExit(f"duplicate characters in {path.name}: {''.join(sorted(overlap)[:20])}")
        memory.update(batch)

    missing = [ch for ch in chars if ch not in memory]
    extra = [ch for ch in memory if ch not in chars]
    if missing or extra:
        raise SystemExit(
            f"coverage mismatch missing={len(missing)} extra={len(extra)} "
            f"missing_sample={''.join(missing[:40])}"
        )

    compact = {}
    for ch in chars:
        rec = memory[ch]
        compact[ch] = {
            "mnemonic": rec["mnemonic"].strip(),
            "meaningEmoji": rec["meaningEmoji"].strip(),
            "highlights": rec.get("highlights") or [],
            "displayMeaning": (rec.get("displayMeaning") or "").strip(),
        }

    payload = {
        "count": len(compact),
        "note": "Mnemonics are memory aids, not etymology.",
        "characters": compact,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(compact)} characters, {OUT.stat().st_size / 1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
