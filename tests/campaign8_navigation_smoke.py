#!/usr/bin/env python3
"""Campaign VIII navigation and bookmark regression smoke."""
from __future__ import annotations

import argparse

from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser


EVENT = "portland-threshold-episode-001"
LOCATION = "ferry-beach-saco"


def open_ready(page, url: str) -> None:
    page.goto(url, wait_until="networkidle", timeout=60_000)
    page.locator("#viewRoot .view-intro").wait_for(state="visible", timeout=60_000)


def visible_panel(page) -> str:
    return page.locator("#viewRoot .view-intro h1").inner_text()


def assert_active(page, view: str) -> None:
    assert page.locator(f'[data-view="{view}"]').get_attribute("aria-current") == "page"


def assert_context(page) -> None:
    url = page.url
    assert f"location={LOCATION}" in url
    assert f"event={EVENT}" in url
    assert page.locator("#locationName").inner_text() == "Ferry Beach"


def exercise(page, browser, base_url: str, width: int) -> None:
    page.set_viewport_size({"width": width, "height": 900})

    # Query-form bookmarks win over a simultaneous legacy hash, while the
    # context parameters remain intact.
    open_ready(page, f"{base_url}?view=outlook&location={LOCATION}&event={EVENT}#science")
    assert visible_panel(page) == "Outlook"
    assert_active(page, "outlook")
    assert_context(page)

    # A click uses the canonical query route, clears the stale hash, and keeps
    # the existing focus behavior.
    page.locator('[data-view="science"]').click()
    assert visible_panel(page) == "Science"
    assert_active(page, "science")
    assert page.url.split("#", 1)[0].endswith(f"view=science&location={LOCATION}&event={EVENT}")
    assert "#" not in page.url
    assert_context(page)
    assert page.locator("#main").evaluate("node => document.activeElement === node")

    # Reload the actual canonical URL in a fresh document. The panel, active
    # link, visible nondefault location, and retained event context must all
    # restore before any same-document history assertions run.
    reload_context = browser.new_context(viewport={"width": width, "height": 900}, device_scale_factor=1)
    reload_page = reload_context.new_page()
    open_ready(reload_page, f"{base_url}?view=outlook&location={LOCATION}&event={EVENT}#science")
    reload_page.locator('[data-view="science"]').click()
    canonical_url = reload_page.url
    reload_page.reload(wait_until="networkidle", timeout=60_000)
    reload_page.locator("#viewRoot .view-intro").wait_for(state="visible", timeout=60_000)
    assert reload_page.url == canonical_url
    assert visible_panel(reload_page) == "Science"
    assert_active(reload_page, "science")
    assert_context(reload_page)
    reload_page.locator('[data-view="ledger"]').click()
    assert reload_page.locator(".event-panel .event-row.is-selected").get_attribute("data-event") == EVENT
    assert_context(reload_page)
    reload_context.close()

    # Re-activating the current panel normalizes at most the URL and does not
    # add another history entry.
    history_before = page.evaluate("history.length")
    page.locator('[data-view="science"]').click()
    assert page.evaluate("history.length") == history_before

    # Two distinct transitions are recoverable in both directions.
    page.locator('[data-view="atlas"]').click()
    page.locator('[data-view="ledger"]').click()
    assert visible_panel(page) == "Evidence Ledger"
    page.go_back(); page.wait_for_timeout(50)
    assert visible_panel(page) == "Coastal Atlas"
    assert_active(page, "atlas")
    page.go_back(); page.wait_for_timeout(50)
    assert visible_panel(page) == "Science"
    assert_active(page, "science")
    page.go_forward(); page.wait_for_timeout(50)
    assert visible_panel(page) == "Coastal Atlas"
    page.go_forward(); page.wait_for_timeout(50)
    assert visible_panel(page) == "Evidence Ledger"
    assert_active(page, "ledger")

    # Keyboard activation follows the same route and focus path.
    page.locator('[data-view="monitor"]').focus()
    page.keyboard.press("Enter")
    assert visible_panel(page) == "Monitor"
    assert_active(page, "monitor")
    assert page.locator("#main").evaluate("node => document.activeElement === node")

    # Legacy hash bookmarks and invalid selectors remain safe.
    open_ready(page, f"{base_url}#ledger")
    assert visible_panel(page) == "Evidence Ledger"
    assert_active(page, "ledger")
    open_ready(page, f"{base_url}?view=not-a-panel")
    assert visible_panel(page) == "Signal Board"
    assert_active(page, "signal")
    open_ready(page, f"{base_url}#not-a-panel")
    assert visible_panel(page) == "Signal Board"
    assert_active(page, "signal")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8766/")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "campaign-8-navigation")
        page = browser.new_page(viewport={"width": 390, "height": 900}, device_scale_factor=1)
        for width in (390, 1440):
            exercise(page, browser, args.base_url, width)
        browser.close()
    print("PASS: Campaign VIII canonical navigation, bookmarks, history, context, keyboard and focus at 390/1440")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
