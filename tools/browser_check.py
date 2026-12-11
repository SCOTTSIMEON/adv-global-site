#!/usr/bin/env python3
"""Real-browser layout checks for the ADV website.

Requires Selenium and Google Chrome. Starts a headless browser, checks desktop and
390x844 mobile layouts, opens the mobile menu, records console errors, and writes
screenshots to evidence/.

Run from ADV_WEBSITE/:  python tools/browser_check.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

BASE = "http://127.0.0.1:8765"
ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
PAGES = ["index.html", "about.html", "services.html", "technology.html", "opportunities.html", "contact.html", "404.html"]


def make_driver(width: int, height: int) -> webdriver.Chrome:
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--hide-scrollbars")
    options.set_capability("goog:loggingPrefs", {"browser": "ALL"})
    driver = webdriver.Chrome(options=options)
    driver.set_window_size(width, height)
    return driver


def layout(driver: webdriver.Chrome) -> dict:
    return driver.execute_script(
        """
        const nav = document.querySelector('[data-nav]');
        const toggle = document.querySelector('[data-nav-toggle]');
        return {
          title: document.title,
          h1: (document.querySelector('h1') || {}).textContent?.trim() || '',
          scrollWidth: document.documentElement.scrollWidth,
          clientWidth: document.documentElement.clientWidth,
          overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
          navDisplay: nav ? getComputedStyle(nav).display : 'missing',
          toggleDisplay: toggle ? getComputedStyle(toggle).display : 'missing',
          navLinks: document.querySelectorAll('.site-nav a').length,
          visibleNavLinks: [...document.querySelectorAll('.site-nav a')].filter(a => a.offsetParent !== null).length
        };
        """
    )


def main() -> int:
    EVIDENCE.mkdir(exist_ok=True)
    failures: list[str] = []
    report: dict = {"desktop": [], "mobile": [], "console_errors": []}

    # ---------------------------------------------------------------- desktop
    driver = make_driver(1440, 900)
    try:
        for page in PAGES:
            driver.get(f"{BASE}/{page}")
            data = layout(driver)
            data["page"] = page
            report["desktop"].append(data)
            if data["overflow"]:
                failures.append(f"desktop {page}: horizontal overflow")
            if data["navDisplay"] == "none":
                failures.append(f"desktop {page}: navigation hidden")
            if data["toggleDisplay"] != "none":
                failures.append(f"desktop {page}: mobile toggle visible")
            if data["navLinks"] < 6:
                failures.append(f"desktop {page}: fewer than 6 nav links")
            if not data["h1"]:
                failures.append(f"desktop {page}: missing h1")
        driver.get(f"{BASE}/index.html")
        driver.save_screenshot(str(EVIDENCE / "desktop-home.png"))
        driver.get(f"{BASE}/contact.html")
        driver.save_screenshot(str(EVIDENCE / "desktop-contact.png"))
    finally:
        for entry in driver.get_log("browser"):
            if entry.get("level") == "SEVERE":
                report["console_errors"].append(entry.get("message", ""))
        driver.quit()

    # ----------------------------------------------------------------- mobile
    driver = make_driver(390, 844)
    try:
        for page in PAGES:
            driver.get(f"{BASE}/{page}")
            data = layout(driver)
            data["page"] = page
            report["mobile"].append(data)
            if data["overflow"]:
                failures.append(f"mobile {page}: horizontal overflow")
            if data["toggleDisplay"] == "none":
                failures.append(f"mobile {page}: mobile toggle hidden")
            if data["visibleNavLinks"] != 0:
                failures.append(f"mobile {page}: menu should start closed")
            if not data["h1"]:
                failures.append(f"mobile {page}: missing h1")

        driver.get(f"{BASE}/index.html")
        toggle = driver.find_element(By.CSS_SELECTOR, "[data-nav-toggle]")
        toggle.click()
        opened = layout(driver)
        report["mobile_menu_open"] = opened
        if opened["visibleNavLinks"] < 6:
            failures.append("mobile menu: links did not become visible after toggle")
        driver.save_screenshot(str(EVIDENCE / "mobile-home-menu.png"))

        driver.get(f"{BASE}/contact.html")
        driver.save_screenshot(str(EVIDENCE / "mobile-contact.png"))
        driver.get(f"{BASE}/services.html")
        driver.save_screenshot(str(EVIDENCE / "mobile-services.png"))
    finally:
        for entry in driver.get_log("browser"):
            if entry.get("level") == "SEVERE":
                report["console_errors"].append(entry.get("message", ""))
        driver.quit()

    if report["console_errors"]:
        failures.extend(f"console: {message}" for message in report["console_errors"])

    (EVIDENCE / "browser_check.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"desktop pages checked: {len(report['desktop'])}")
    print(f"mobile pages checked: {len(report['mobile'])}")
    print(f"console errors: {len(report['console_errors'])}")
    if failures:
        print("FAILED")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("OK: no horizontal overflow, navigation behaves at both widths, no console errors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
