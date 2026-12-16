#!/usr/bin/env python3
"""Assemble a monthly digest from the daily briefings and a selection plan.

Usage:
    python3 scripts/make_monthly.py <plan.json>

The plan is written by Claude after reading the month's cards:

{
  "month": "2026-12",
  "period": "12月1日〜31日",
  "headline": "その月をひとことで（1〜2文）",
  "selection": {
    "ai":    [["2026-12-03", "ai-1", [["2026-12-05", "ai-2"]]], ...],
    "poker": [["2026-12-10", "poker-1", []], ...]
  },
  "podcast": [{"speaker": "アオイ", "text": "..."}, ...]
}

Each selected entry is [daily date, item id, follow-ups]. A follow-up's summary is
appended to the card's detail as a 続報 section and its sources are merged in.
Topics come from topics.yaml (enabled ones, in that order); a topic with no
selected cards appears empty, unless it never
appeared in that month's daily briefings (then it is left out). Writes data/monthly/<month>.json.
"""
from __future__ import annotations

import copy
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
JST = timezone(timedelta(hours=9))


def md(date: str) -> str:
    _, m, d = date.split("-")
    return f"{int(m)}/{int(d)}"


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    plan = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    month = plan["month"]
    cache: dict[str, dict] = {}

    def get(date: str, iid: str) -> dict:
        if date not in cache:
            p = ROOT / "data" / "briefings" / f"{date}.json"
            cache[date] = json.loads(p.read_text(encoding="utf-8"))
        for t in cache[date]["topics"]:
            for it in t["items"]:
                if it["id"] == iid:
                    return it
        raise KeyError(f"{date} に {iid} がありません")

    # topics that appeared in at least one daily briefing of the month
    seen = set()
    for f in sorted((ROOT / "data" / "briefings").glob(f"{month}-*.json")):
        seen.update(t["id"] for t in json.loads(f.read_text(encoding="utf-8"))["topics"])

    cfg = yaml.safe_load((ROOT / "topics.yaml").read_text(encoding="utf-8"))
    topics, last_date = [], f"{month}-01"
    for t in cfg["topics"]:
        if not t.get("enabled"):
            continue
        if t["id"] not in seen and not plan["selection"].get(t["id"]):
            continue  # topic did not exist yet that month
        items = []
        for n, (date, iid, fus) in enumerate(plan["selection"].get(t["id"], []), 1):
            it = copy.deepcopy(get(date, iid))
            it["id"] = f"{t['id']}-m{n}"
            it["briefing_date"] = md(date)
            last_date = max(last_date, date)
            urls = {s["url"] for s in it.get("sources", [])}
            for fd, fi in fus:
                f = get(fd, fi)
                title = f["title"].replace("【続報】", "")
                it["detail"] += f"\n\n### 続報（{md(fd)}号）{title}\n{f['summary']}"
                for s in f.get("sources", []):
                    if s["url"] not in urls:
                        it["sources"].append(s)
                        urls.add(s["url"])
            items.append(it)
        topics.append({"id": t["id"], "name": t["name"], "color": t["color"], "items": items})

    y, m = month.split("-")
    script = plan["podcast"]
    chars = sum(len(s["text"]) for s in script)
    out = {
        "date": last_date,
        "title": f"{int(y)}年{int(m)}月のまとめ",
        "period": plan["period"],
        "generated_at": datetime.now(JST).isoformat(timespec="seconds"),
        "headline": plan["headline"],
        "topics": topics,
        "podcast": {"title": f"{int(m)}月のまとめ", "duration_min": max(1, round(chars / 300)), "script": script},
    }
    dest = ROOT / "data" / "monthly" / f"{month}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {dest.relative_to(ROOT)}: {sum(len(t['items']) for t in topics)} cards, podcast {chars} chars")
    return 0


if __name__ == "__main__":
    sys.exit(main())
