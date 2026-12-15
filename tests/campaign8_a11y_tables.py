"""Keyboard and responsive evidence-table acceptance for the platform entry point."""

from __future__ import annotations

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser


ROOT = Path(__file__).resolve().parents[1]


def table_state(page, selector: str) -> dict:
    return page.locator(selector).evaluate(
        """node => ({
          clientWidth: node.clientWidth,
          scrollWidth: node.scrollWidth,
          scrollLeft: node.scrollLeft,
          tabIndex: node.getAttribute('tabindex'),
          role: node.getAttribute('role'),
          label: node.getAttribute('aria-label'),
          hintVisible: !node.querySelector('.data-table__hint')?.hidden,
          caption: node.querySelector('caption')?.textContent.trim(),
          tableRows: node.querySelectorAll('tbody tr').length,
        })"""
    )


def tab_order(page, limit: int = 140) -> list[str]:
    page.evaluate("document.activeElement?.blur()")
    seen = []
    for _ in range(limit):
        page.keyboard.press("Tab")
        seen.append(
            page.evaluate(
                """document.activeElement?.className || document.activeElement?.id || document.activeElement?.tagName || ''"""
            )
        )
    return seen


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8766/platform/")
    args = parser.parse_args()

    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "coastal-intelligence-platform")
        context = browser.new_context(viewport={"width": 320, "height": 900}, device_scale_factor=1)
        page = context.new_page()
        page.goto(f"{args.base_url}?view=atlas", wait_until="networkidle", timeout=60000)
        island = ".island-view-street-panel .data-table"
        page.locator(island).wait_for(state="visible", timeout=60000)
        narrow = table_state(page, island)
        assert narrow["scrollWidth"] > narrow["clientWidth"]
        assert narrow["tabIndex"] == "0"
        assert narrow["role"] == "region"
        assert narrow["label"].startswith("Horizontally scrollable table: Island View Street")
        assert narrow["hintVisible"]
        assert narrow["caption"] == "Island View Street verified measurements · EPSG:26919 / NAVD88"
        assert narrow["tableRows"] == 2
        assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")

        wrapper = page.locator(island)
        wrapper.focus()
        assert page.evaluate("document.activeElement?.classList.contains('data-table')")
        before = table_state(page, island)["scrollLeft"]
        page.keyboard.press("ArrowRight")
        after_right = table_state(page, island)["scrollLeft"]
        assert after_right > before
        page.keyboard.press("ArrowLeft")
        assert table_state(page, island)["scrollLeft"] < after_right
        page.keyboard.press("End")
        assert table_state(page, island)["scrollLeft"] > after_right
        page.keyboard.press("Home")
        assert table_state(page, island)["scrollLeft"] == 0

        narrow_tabs = tab_order(page)
        assert any("data-table" in value for value in narrow_tabs)

        for width in (390, 768):
            page.set_viewport_size({"width": width, "height": 900})
            page.wait_for_timeout(100)
            state = table_state(page, island)
            assert state["scrollWidth"] > state["clientWidth"]
            assert state["tabIndex"] == "0"
            assert state["hintVisible"]

        page.set_viewport_size({"width": 1440, "height": 1000})
        page.wait_for_timeout(100)
        wide = table_state(page, island)
        assert wide["scrollWidth"] <= wide["clientWidth"]
        assert wide["tabIndex"] is None
        assert wide["role"] is None
        assert not wide["hintVisible"]
        wide_tabs = tab_order(page)
        assert not any("data-table" in value for value in wide_tabs)

        page.goto(f"{args.base_url}?view=ledger", wait_until="networkidle", timeout=60000)
        page.locator(".ledger-detail .data-table").wait_for(state="visible", timeout=60000)
        ledger_before = table_state(page, ".ledger-detail .data-table")
        page.locator(".event-row").last.click()
        page.locator(".ledger-detail .data-table").wait_for(state="visible", timeout=60000)
        ledger_after = table_state(page, ".ledger-detail .data-table")
        assert ledger_after["caption"] == ledger_before["caption"]
        assert ledger_after["tableRows"] == ledger_before["tableRows"]

        failing_context = browser.new_context(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
        failing = failing_context.new_page()
        failing.route("**/data/historical-catalog.json", lambda route: route.fulfill(status=503, body="unavailable"))
        failing.goto(f"{args.base_url}?view=ledger", wait_until="networkidle", timeout=60000)
        assert failing.locator(".ledger-detail .empty-state").inner_text() == "Historical catalog unavailable."
        assert failing.locator(".ledger-detail .data-table").count() == 0

        print("PASS: overflow focus/arrow behavior, fit-table tab exclusion, resize/rerender, and failing catalog control")
        failing.close()
        failing_context.close()
        context.close()
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
