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
          hintId: node.getAttribute('aria-describedby'),
          hintVisible: Boolean(node.querySelector('.data-table__hint') && !node.querySelector('.data-table__hint').hidden && getComputedStyle(node.querySelector('.data-table__hint')).display !== 'none'),
          caption: node.querySelector('caption')?.textContent.trim(),
          tableRows: node.querySelectorAll('tbody tr').length,
        })"""
    )


def tab_to_exact_wrapper(page, selector: str) -> None:
    page.locator(selector).evaluate(
        """node => {
          const focusable = [...document.querySelectorAll('a[href],button,input,select,textarea,[tabindex]')]
            .filter(item => !item.disabled && item.tabIndex >= 0 && item.offsetParent !== null);
          const index = focusable.indexOf(node);
          if (index < 1) throw new Error('no preceding focusable control for table');
          focusable[index - 1].focus();
        }"""
    )
    page.keyboard.press("Tab")
    assert page.locator(selector).evaluate("node => document.activeElement === node")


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
        assert narrow["hintId"]
        assert page.locator(f"#{narrow['hintId']}").is_visible()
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

        tab_to_exact_wrapper(page, island)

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
        assert wide["hintId"] is None

        page.set_viewport_size({"width": 320, "height": 900})
        page.goto(f"{args.base_url}?view=ledger", wait_until="networkidle", timeout=60000)
        page.locator(".ledger-detail .data-table").wait_for(state="visible", timeout=60000)
        historical_rows = page.locator(".event-panel .event-row")
        selected_name = historical_rows.first.locator("strong").inner_text()
        selected_before = page.locator(".event-panel .event-row.is-selected").get_attribute("data-event")
        first_event = historical_rows.first.get_attribute("data-event")
        assert selected_before != first_event
        historical_rows.first.click()
        page.locator(".ledger-detail .data-table").wait_for(state="visible", timeout=60000)
        ledger_after = table_state(page, ".ledger-detail .data-table")
        assert ledger_after["caption"].startswith(selected_name)
        assert ledger_after["tableRows"] > 0
        assert page.locator(".event-panel .event-row.is-selected").get_attribute("data-event") == first_event
        assert ledger_after["scrollWidth"] > ledger_after["clientWidth"]
        assert ledger_after["tabIndex"] == "0"
        tab_to_exact_wrapper(page, ".ledger-detail .data-table")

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
