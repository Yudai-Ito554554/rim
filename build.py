#!/usr/bin/env python3
"""content/notices.json と本ファイルから docs/ のHTMLを生成する。"""
import datetime
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
PUBLIC = ROOT / "docs"
PDF_DIR = PUBLIC / "documents" / "notices"

# 404ページ内のリンクに使う。サブディレクトリで公開する場合は "/リポジトリ名/" にする。
BASE_PATH = "/rim/"

COMPANY = "株式会社Rim"
CATEGORIES = {"financial": "決算公告", "other": "その他の公告"}
NAV = [("company", "会社概要"), ("business", "事業内容"), ("notice", "電子公告")]
BUSINESSES = [
    "マーケティング・市場調査・業務支援",
    "ソフトウェア・情報システム開発",
    "採用支援",
    "広告・メディア事業",
    "不動産事業",
]


def page(slug, title, description, body, base=""):
    nav = "".join(
        '<a href="{}{}"{}>{}</a>'.format(
            base, s, ' aria-current="page"' if s == slug else "", label
        )
        for s, label in NAV
    )
    full_title = COMPANY if slug == "index" else f"{title}｜{COMPANY}"
    return f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="format-detection" content="telephone=no">
<title>{full_title}</title>
<meta name="description" content="{description}">
<link rel="stylesheet" href="{base}style.css">
</head>
<body>
<header class="site-header">
<div class="wrap">
<a class="logo" href="{base or './'}">{COMPANY}</a>
<nav aria-label="メインメニュー">{nav}</nav>
</div>
</header>
<main>
{body}
</main>
<footer class="site-footer">
<div class="wrap">
<p class="footer-name">{COMPANY}<span>（設立準備中）</span></p>
<p><small>&copy; {COMPANY}</small></p>
</div>
</footer>
</body>
</html>
"""


def heading(ja, en):
    return f'<div class="page-head wrap"><p class="eyebrow" lang="en">{en}</p><h1>{ja}</h1></div>'


def business_list():
    items = "".join(f"<li>{name}</li>" for name in BUSINESSES)
    return f'<ol class="business-list">{items}</ol>'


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


def notice_body(notices):
    if not notices:
        content = '<p class="empty">現在掲載中の公告はございません</p>'
    else:
        content = ""
        for key, label in CATEGORIES.items():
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
                    f'<li><time datetime="{d.isoformat()}">{d.year}年{d.month}月{d.day}日</time>'
                    f'<a href="documents/notices/{n["file"]}">{html.escape(n["title"])}'
                    '<span class="filetype">PDF</span></a></li>'
                )
            content += f'<h2>{label}</h2><ul class="notice-list">{rows}</ul>'
    return heading("電子公告", "Public Notice") + f'<section class="wrap section">{content}</section>'


def build():
    notices = load_notices()

    index = f"""<section class="hero wrap">
<p class="badge">設立準備中</p>
<h1>{COMPANY}</h1>
<p class="lead">北海道札幌市</p>
</section>
<section class="wrap section">
<h2>事業内容</h2>
{business_list()}
<p><a class="more" href="business">事業内容を見る</a></p>
</section>"""

    company = heading("会社概要", "Company") + f"""<section class="wrap section">
<dl class="profile">
<div><dt>商号</dt><dd>{COMPANY}（設立準備中）</dd></div>
<div><dt>所在地</dt><dd>北海道札幌市</dd></div>
<div><dt>代表者</dt><dd>伊東勇大</dd></div>
<div><dt>事業内容</dt><dd><ul>{''.join(f'<li>{b}</li>' for b in BUSINESSES)}</ul></dd></div>
</dl>
</section>"""

    business = heading("事業内容", "Business") + f'<section class="wrap section">{business_list()}</section>'

    not_found = heading("ページが見つかりません", "404") + (
        f'<section class="wrap section"><p><a class="more" href="{BASE_PATH}">トップページへ戻る</a></p></section>'
    )

    pages = {
        "index": (COMPANY, f"{COMPANY}（設立準備中）の企業サイトです。", index),
        "company": ("会社概要", f"{COMPANY}の会社概要です。", company),
        "business": ("事業内容", f"{COMPANY}の事業内容です。", business),
        "notice": ("電子公告", f"{COMPANY}の電子公告ページです。", notice_body(notices)),
    }
    for slug, (title, desc, body) in pages.items():
        (PUBLIC / f"{slug}.html").write_text(page(slug, title, desc, body), encoding="utf-8")
    (PUBLIC / "404.html").write_text(
        page("404", "ページが見つかりません", "ページが見つかりません。", not_found, base=BASE_PATH),
        encoding="utf-8",
    )
    print(f"生成しました（掲載中の公告: {len(notices)}件）")


if __name__ == "__main__":
    build()
