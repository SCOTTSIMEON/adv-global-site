#!/usr/bin/env python3
"""Check the static ADV website: local links, assets, titles, and required pages.

Run from ADV_WEBSITE/:  python tools/check_site.py
Exits non-zero on a missing local target or missing required page.
"""

from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "index.html",
    "about.html",
    "services.html",
    "technology.html",
    "opportunities.html",
    "contact.html",
    "404.html",
    "assets/css/styles.css",
    "assets/js/main.js",
    "assets/img/logo.svg",
]


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self._in_title = False
        self.links: list[tuple[str, str]] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {name: value or "" for name, value in attrs}
        if tag == "title":
            self._in_title = True
        if values.get("id"):
            self.ids.add(values["id"])
        if tag == "a" and values.get("href"):
            self.links.append(("href", values["href"]))
        if tag in {"img", "script", "link"}:
            for key in ("src", "href"):
                if values.get(key):
                    self.links.append(("src", values[key]))

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data


def main() -> int:
    errors: list[str] = []
    for required in REQUIRED:
        if not (ROOT / required).exists():
            errors.append(f"missing required file: {required}")

    pages = sorted(ROOT.glob("*.html"))
    if not pages:
        errors.append("no HTML pages found")

    for page in pages:
        parser = PageParser()
        parser.feed(page.read_text(encoding="utf-8"))
        if not parser.title.strip():
            errors.append(f"{page.name}: empty <title>")
        for kind, target in parser.links:
            parsed = urlparse(target)
            if parsed.scheme in {"http", "https", "mailto", "tel", "tg"}:
                continue
            if target.startswith("#"):
                anchor = target[1:]
                if anchor and anchor not in parser.ids:
                    errors.append(f"{page.name}: missing local anchor #{anchor}")
                continue
            if not target:
                errors.append(f"{page.name}: empty {kind}")
                continue
            local = (page.parent / parsed.path).resolve()
            if not local.exists():
                errors.append(f"{page.name}: broken local {kind}: {target}")

    print(f"checked {len(pages)} pages")
    if errors:
        print("FAILED")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("OK: required files present, local links resolve, every page has a title")
    return 0


if __name__ == "__main__":
    sys.exit(main())
