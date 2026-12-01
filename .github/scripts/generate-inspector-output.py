#!/usr/bin/env python3
"""Produce inspector-compatible output.json without loading APKs.

Keiyoushi no longer loads APKs at publish time; their Gradle plugin emits
source metadata at build time. This repo has a single fixed SourceFactory
(Kavita with three instances), so we emit the same shape that
create-repo.py expects and that the previous index.min.json already used.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

PKG = "eu.kanade.tachiyomi.extension.all.kavita"


def source_id(key: str, lang: str = "all", version_id: int = 1) -> str:
    """First 8 bytes of MD5(key/lang/versionId), sign bit cleared.

    Matches the formula used by HttpSource / Kavita.kt and the ids that
    were already published for this extension.
    """
    digest = hashlib.md5(f"{key}/{lang}/{version_id}".encode()).digest()
    return str(int.from_bytes(digest[:8], "big") & 0x7FFFFFFFFFFFFFFF)


def main() -> None:
    apk_dir = Path("repo/apk")
    if not any(apk_dir.glob("*.apk")):
        raise SystemExit("No APKs found under repo/apk; cannot generate output.json")

    sources = [
        {
            "name": f"Kavita ({n})",
            "lang": "all",
            "id": source_id(f"kavita_{n}"),
            "baseUrl": "",
        }
        for n in (1, 2, 3)
    ]

    out = {PKG: sources}
    Path("output.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("Wrote output.json for", PKG)
    for s in sources:
        print(f"  {s['name']}: id={s['id']}")


if __name__ == "__main__":
    main()
