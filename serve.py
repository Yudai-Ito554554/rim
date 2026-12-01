#!/usr/bin/env python3
"""ローカル確認用サーバー。公開先と同じく /notice で notice.html を返す。"""
import functools
import http.server
import pathlib


class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        local = pathlib.Path(super().translate_path(path))
        as_html = local.with_name(local.name + ".html")
        if not local.exists() and as_html.is_file():
            return str(as_html)
        return str(local)


public = pathlib.Path(__file__).resolve().parent / "docs"
http.server.ThreadingHTTPServer(
    ("127.0.0.1", 8947), functools.partial(Handler, directory=str(public))
).serve_forever()
