#!/usr/bin/env python3
"""Restore daily briefing JSON files from a downloaded copy of the live dashboard.

The published dashboard (dist/index.html) embeds the last N days of data. If a
scheduled run could not push to GitHub, that page is the only copy. This pulls
every embedded day out and writes data/briefings/YYYY-MM-DD.json for any day
that is missing locally (existing files are left untouched).

Usage:
    python3 scripts/restore_from_dashboard.py <path to downloaded index.html>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = "const BRIEFINGS = "


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    html = Path(sys.argv[1]).read_text(encoding="utf-8")
    i = html.find(MARK)
    if i < 0:
        print("ダッシュボードにデータが見つかりません")
        return 1
    days, _ = json.JSONDecoder().raw_decode(html[i + len(MARK):])
    out = ROOT / "data" / "briefings"
    out.mkdir(parents=True, exist_ok=True)
    restored = []
    for d in days:
        p = out / f"{d['date']}.json"
        if not p.exists():
            p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            restored.append(d["date"])
    print(f"embedded {len(days)} days; restored {len(restored)}: {', '.join(sorted(restored)) or '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
