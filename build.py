#!/usr/bin/env python3
"""content/notices.json とテンプレートから docs/notice.html を生成する。"""
import datetime
import html
import json
import pathlib
import re
import sys
ROOT = pathlib.Path(__file__).resolve().parent
PUBLIC = ROOT / "docs"
PDF_DIR = PUBLIC / "documents" / "notices"
CATEGORIES = {"financial": "Financial Notices", "other": "Other Notices"}

def load_notices():
    data = json.loads((ROOT / "content" / "notices.json").read_text(encoding="utf-8"))
    notices = data["notices"]
    for i, n in enumerate(notices, 1):
        where = f"notices.json の{i}件目"
        for key in ("category", "title", "published_on", "file"):
            if not isinstance(n.get(key), str) or not n[key].strip():
                sys.exit(f"{where}: {key} がありません")
        if n["category"] not in CATEGORIES:
            sys.exit(f"{where}: category は {' / '.join(CATEGORIES)} のいずれかです")
        try:
            datetime.date.fromisoformat(n["published_on"])
        except ValueError:
            sys.exit(f"{where}: published_on は YYYY-MM-DD の実在する日付にしてください")
        if not re.fullmatch(r"[A-Za-z0-9_-]+\.pdf", n["file"]):
            sys.exit(f"{where}: file は半角英数字・-・_ のみの .pdf にしてください")
        pdf = PDF_DIR / n["file"]
        if not pdf.is_file():
            sys.exit(f"{where}: {pdf.relative_to(ROOT)} が見つかりません")
        with pdf.open("rb") as f:
            if f.read(5) != b"%PDF-":
                sys.exit(f"{where}: {n['file']} はPDFではありません")
    return notices


def notice_body(notices, lang="ja"):
    categories = {"financial": "決算公告", "other": "その他の公告"} if lang == "ja" else CATEGORIES
    prefix = "../" if lang == "en" else ""
    if not notices:
        content = '<p class="empty">' + ('現在掲載中の公告はございません' if lang == 'ja' else 'There are no public notices currently available.') + '</p>'
    else:
        content = ""
        for key, label in categories.items():
            group = sorted(
                (n for n in notices if n["category"] == key),
                key=lambda n: n["published_on"],
                reverse=True,
            )
            if not group:
                continue
            rows = ""
            for n in group:
                d = datetime.date.fromisoformat(n["published_on"])
                rows += (
                    f'<li><time datetime="{d.isoformat()}">{d.isoformat()}</time>'
                    f'<a href="{prefix}documents/notices/{n["file"]}">{html.escape(n["title"])}'
                    '<span class="filetype">PDF</span></a></li>'
                )
            content += f'<h2>{label}</h2><ul class="notice-list">{rows}</ul>'
    return content


def build():
    notices=load_notices()
    for lang, filename, destination in [
        ("ja", "notice-template.html", PUBLIC / "notice.html"),
        ("en", "notice-template.en.html", PUBLIC / "en" / "notice.html"),
    ]:
        template = (ROOT / "content" / filename).read_text(encoding="utf-8")
        if template.count("{{NOTICE_LIST}}") != 1:
            sys.exit(f"{filename}: exactly one notice placeholder is required")
        destination.write_text(template.replace("{{NOTICE_LIST}}", notice_body(notices, lang), 1), encoding="utf-8")
    print(f"生成しました（掲載中の公告: {len(notices)}件）")

if __name__ == "__main__":
    build()
