#!/usr/bin/env python3
"""Verify the deployed public site in a real browser.

Checks desktop and mobile layouts against the live GitHub Pages URL, follows
internal navigation, records console errors, and writes screenshots plus a JSON
summary to evidence/live/.

Run from ADV_WEBSITE/:  python tools/live_check.py [base_url]
"""

from __future__ import annotations

import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

from selenium import webdriver
from selenium.webdriver.chrome.options import Options

DEFAULT_BASE = "https://scottsimeon.github.io/adv-global-site/"
ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence" / "live"
PAGES = [
    "index.html",
    "about.html",
    "services.html",
    "technology.html",
    "opportunities.html",
    "contact.html",
    "404.html",
]


def make_driver(width: int, height: int) -> webdriver.Chrome:
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--hide-scrollbars")
    options.add_argument(f"--window-size={width},{height}")
    options.set_capability("goog:loggingPrefs", {"browser": "ALL"})
    return webdriver.Chrome(options=options)


def check(base: str, width: int, height: int, label: str) -> dict:
    driver = make_driver(width, height)
    results: list[dict] = []
    try:
        driver.get(base)
        for page in PAGES:
            url = urljoin(base, page)
            driver.get(url)
            title = driver.title
            body = driver.find_element("tag name", "body")
            overflow = driver.execute_script(
                "return document.documentElement.scrollWidth > document.documentElement.clientWidth"
            )
            broken_assets = driver.execute_script(
                """
                return Array.from(document.querySelectorAll('img,link[rel=stylesheet],script[src]'))
                  .filter(el => {
                    if (el.tagName === 'IMG') return el.complete && el.naturalWidth === 0;
                    return false;
                  })
                  .map(el => el.getAttribute('src') || el.getAttribute('href'));
                """
            )
            links = driver.execute_script(
                "return Array.from(document.querySelectorAll('a[href]')).map(a => a.href)"
            )
            logs = driver.get_log("browser")
            severe = [entry for entry in logs if entry.get("level") == "SEVERE"]
            shot = EVIDENCE / f"{label}-{page.replace('.html', '')}.png"
            driver.save_screenshot(str(shot))
            results.append(
                {
                    "page": page,
                    "url": url,
                    "title": title,
                    "body_visible": body.is_displayed(),
                    "horizontal_overflow": overflow,
                    "broken_images": broken_assets,
                    "console_severe": severe,
                    "internal_links": sorted(
                        {
                            link
                            for link in links
                            if urlparse(link).netloc == urlparse(base).netloc
                            and link.startswith(base.rstrip("/"))
                        }
                    ),
                    "screenshot": str(shot.relative_to(ROOT)),
                }
            )
    finally:
        driver.quit()
    return {"label": label, "width": width, "height": height, "pages": results}


def check_mobile_menu(base: str) -> dict:
    driver = make_driver(390, 844)
    try:
        driver.get(base)
        toggle = driver.find_element("css selector", "[data-nav-toggle]")
        nav = driver.find_element("css selector", "[data-nav]")
        links = [a.get_attribute("href") for a in nav.find_elements("tag name", "a")]
        toggle.click()
        opened = (
            toggle.get_attribute("aria-expanded") == "true"
            and nav.get_attribute("data-open") == "true"
        )
        toggle.click()
        closed = (
            toggle.get_attribute("aria-expanded") == "false"
            and nav.get_attribute("data-open") == "false"
        )
        return {
            "toggle_found": True,
            "opens": opened,
            "closes": closed,
            "links": links,
        }
    finally:
        driver.quit()


def crawl_links(base: str, links: set[str]) -> dict:
    statuses = {}
    for link in sorted(links):
        target = link.split("#", 1)[0]
        if not target.startswith(base):
            continue
        try:
            request = urllib.request.Request(target, method="GET")
            request.add_header("User-Agent", "ADV-live-check/1.0")
            with urllib.request.urlopen(request, timeout=30) as response:
                statuses[target] = response.status
        except Exception as exc:  # record the real failure, never assume success
            statuses[target] = f"ERROR {type(exc).__name__}: {exc}"
    return statuses


def main() -> int:
    base = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_BASE
    if not base.endswith("/"):
        base += "/"
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    desktop = check(base, 1440, 900, "desktop")
    mobile = check(base, 390, 844, "mobile")
    menu = check_mobile_menu(base)

    all_pages = desktop["pages"] + mobile["pages"]
    internal_links = set()
    for item in all_pages:
        internal_links.update(item["internal_links"])
    link_status = crawl_links(base, internal_links)
    failures = []
    for item in all_pages:
        if not item["body_visible"]:
            failures.append(f"{item['url']} body not visible")
        if item["horizontal_overflow"]:
            failures.append(f"{item['url']} horizontal overflow")
        if item["broken_images"]:
            failures.append(f"{item['url']} broken images {item['broken_images']}")
        if item["console_severe"]:
            failures.append(f"{item['url']} console errors {item['console_severe']}")
        if not item["title"]:
            failures.append(f"{item['url']} missing title")

    if not menu["toggle_found"]:
        failures.append("mobile nav toggle not found")
    if not menu["opens"] or not menu["closes"]:
        failures.append(f"mobile menu did not open/close cleanly: {menu}")
    if len(menu["links"]) < 6:
        failures.append(f"mobile nav has only {len(menu['links'])} links")

    for link, status in link_status.items():
        if status != 200:
            failures.append(f"internal link {link} -> {status}")

    report = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "base_url": base,
        "desktop": desktop,
        "mobile": mobile,
        "mobile_menu": menu,
        "link_status": link_status,
        "console_errors": sum(len(p["console_severe"]) for p in all_pages),
        "failures": failures,
        "ok": not failures,
    }
    out = EVIDENCE / "live_check.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"live base: {base}")
    print(f"desktop pages: {len(desktop['pages'])}  mobile pages: {len(mobile['pages'])}")
    print(f"console errors: {report['console_errors']}")
    print(f"evidence: {out.relative_to(ROOT)}")
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1
    print("OK: live pages render at both widths with no console errors")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
