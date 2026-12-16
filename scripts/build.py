#!/usr/bin/env python3
"""Validate daily briefings and build the dashboard.

Usage:
    python3 scripts/build.py            # validate all + build dist/index.html
    python3 scripts/build.py --check    # validate only

Reads  : data/briefings/YYYY-MM-DD.json, topics.yaml, templates/dashboard.html
Writes : dist/index.html (self-contained page with the last N days embedded)
"""
from __future__ import annotations

import json
from html import escape as html_escape
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
BRIEF_DIR = ROOT / "data" / "briefings"
TEMPLATE = ROOT / "templates" / "dashboard.html"
OUT = ROOT / "dist" / "index.html"
MONTH_DIR = ROOT / "data" / "monthly"
MONTH_OUT = ROOT / "dist" / "monthly"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load_settings() -> dict:
    cfg = yaml.safe_load((ROOT / "topics.yaml").read_text(encoding="utf-8")) or {}
    return cfg.get("settings", {}) or {}


def validate(path: Path, b: dict, monthly: bool = False) -> list[str]:
    errs: list[str] = []
    where = path.name
    if not DATE_RE.match(str(b.get("date", ""))):
        errs.append(f"{where}: date が YYYY-MM-DD ではありません")
    if monthly and not str(b.get("title", "")).strip():
        errs.append(f"{where}: 月次まとめには title が必要です")
    if not monthly and b.get("date") and f"{b['date']}.json" != path.name:
        errs.append(f"{where}: ファイル名と date が一致しません")
    topics = b.get("topics")
    if not isinstance(topics, list) or not topics:
        errs.append(f"{where}: topics が空です")
        topics = []
    seen = set()
    for t in topics:
        for k in ("id", "name", "color", "items"):
            if k not in t:
                errs.append(f"{where}: topic に {k} がありません ({t.get('id')})")
        for it in t.get("items", []):
            iid = it.get("id")
            if not iid or iid in seen:
                errs.append(f"{where}: item id が空か重複しています ({iid})")
            seen.add(iid)
            for k in ("title", "summary", "detail"):
                if not str(it.get(k, "")).strip():
                    errs.append(f"{where}: {iid} の {k} が空です")
            if it.get("importance") not in (1, 2, 3):
                errs.append(f"{where}: {iid} の importance は 1〜3 にしてください")
            srcs = it.get("sources") or []
            if not srcs:
                errs.append(f"{where}: {iid} に sources がありません")
            for s in srcs:
                if not str(s.get("url", "")).startswith(("http://", "https://")):
                    errs.append(f"{where}: {iid} の source url が不正です: {s.get('url')}")
    pod = b.get("podcast") or {}
    script = pod.get("script")
    if not isinstance(script, list) or not script:
        errs.append(f"{where}: podcast.script が空です")
    else:
        for i, line in enumerate(script):
            if not str(line.get("speaker", "")).strip() or not str(line.get("text", "")).strip():
                errs.append(f"{where}: podcast.script[{i}] に speaker/text がありません")
    return errs


def main() -> int:
    check_only = "--check" in sys.argv
    settings = load_settings()
    keep = int(settings.get("archive_days", 30))

    files = sorted(BRIEF_DIR.glob("*.json"))
    briefings, errors = [], []
    monthlies = []
    for f in sorted(MONTH_DIR.glob("*.json")):
        try:
            m = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"monthly/{f.name}: JSON として読めません: {e}")
            continue
        errors.extend(validate(f, m, monthly=True))
        monthlies.append((f.stem, m))
    for f in files:
        try:
            b = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"{f.name}: JSON として読めません: {e}")
            continue
        errors.extend(validate(f, b))
        briefings.append(b)

    if errors:
        print("検証エラー:")
        for e in errors:
            print("  -", e)
        return 1
    print(f"OK: {len(briefings)} 日分のブリーフィング、{len(monthlies)} 件の月次まとめを検証しました")
    if check_only:
        return 0

    briefings.sort(key=lambda b: b["date"], reverse=True)
    briefings = briefings[:keep]
    template = TEMPLATE.read_text(encoding="utf-8")
    if not render(template, briefings, OUT):
        return 1
    for name, m in monthlies:
        if not render(template, [m], MONTH_OUT / f"{name}.html"):
            return 1
    return 0


def render(template: str, days: list, out: Path) -> bool:
    data = json.dumps(days, ensure_ascii=False, separators=(",", ":"))
    data = data.replace("</", "<\\/")  # never close the <script> early
    html = template.replace("/*__DATA__*/[]", data, 1)
    if len(days) == 1 and days[0].get("title"):
        name = html_escape(days[0]["title"])
        html = html.replace("<title>Daily Briefing</title>", f"<title>{name}</title>", 1)
    if "/*__DATA__*/" in html:
        print("テンプレートのデータ差し込み位置が見つかりません")
        return False
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"built {out.relative_to(ROOT)} ({len(days)} pages of data, {out.stat().st_size // 1024} KB)")
    return True


if __name__ == "__main__":
    sys.exit(main())
