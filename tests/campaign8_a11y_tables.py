"""Keyboard and responsive evidence-table acceptance for the platform entry point."""

from __future__ import annotations

import argparse
import json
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
          rowHeaders: node.querySelectorAll('tbody th[scope="row"]').length,
          text: node.textContent.trim(),
        })"""
    )


def focusable_index(page, selector: str) -> dict:
    return page.locator(selector).evaluate(
        """node => {
          const focusable = [...document.querySelectorAll('a[href],button,input,select,textarea,[tabindex]')]
            .filter(item => !item.disabled && item.tabIndex >= 0 && item.offsetParent !== null);
          const index = focusable.indexOf(node);
          if (index < 1 || index >= focusable.length - 1) throw new Error('table does not have focusable neighbors in both directions');
          return { index, count: focusable.length };
        }"""
    )


def is_active_wrapper(page, selector: str) -> bool:
    return page.locator(selector).evaluate("node => document.activeElement === node")


def is_active_neighbor(page, selector: str, offset: int) -> bool:
    return page.locator(selector).evaluate(
        """(node, offset) => {
          const focusable = [...document.querySelectorAll('a[href],button,input,select,textarea,[tabindex]')]
            .filter(item => !item.disabled && item.tabIndex >= 0 && item.offsetParent !== null);
          const index = focusable.indexOf(node);
          return index >= 0 && document.activeElement === focusable[index + offset];
        }""",
        offset,
    )


def tab_entry_and_exit_both_directions(page, selector: str) -> None:
    """Exercise the user's actual Tab and Shift+Tab traversal around the wrapper."""
    focusable_index(page, selector)
    page.locator(selector).evaluate(
        """node => {
          const focusable = [...document.querySelectorAll('a[href],button,input,select,textarea,[tabindex]')]
            .filter(item => !item.disabled && item.tabIndex >= 0 && item.offsetParent !== null);
          focusable[focusable.indexOf(node) - 1].focus();
        }"""
    )
    page.keyboard.press("Tab")
    assert is_active_wrapper(page, selector), "Tab did not enter the overflowing table wrapper"
    page.keyboard.press("Tab")
    assert is_active_neighbor(page, selector, 1), "Tab did not exit the table wrapper forward"

    page.locator(selector).evaluate(
        """node => {
          const focusable = [...document.querySelectorAll('a[href],button,input,select,textarea,[tabindex]')]
            .filter(item => !item.disabled && item.tabIndex >= 0 && item.offsetParent !== null);
          focusable[focusable.indexOf(node) + 1].focus();
        }"""
    )
    page.keyboard.press("Shift+Tab")
    assert is_active_wrapper(page, selector), "Shift+Tab did not enter the overflowing table wrapper"
    page.keyboard.press("Shift+Tab")
    assert is_active_neighbor(page, selector, -1), "Shift+Tab did not exit the table wrapper backward"


def tab_focus_classes(page, count: int) -> list[str]:
    page.locator("body").evaluate("node => node.focus()")
    classes = []
    for _ in range(count):
        page.keyboard.press("Tab")
        classes.append(page.evaluate("document.activeElement?.className || ''"))
    return classes


def assert_no_fit_table_tab_stop(page) -> list[str]:
    state = page.evaluate(
        """() => ({
          tables: [...document.querySelectorAll('.data-table')].map(node => ({
            tabIndex: node.getAttribute('tabindex'),
            role: node.getAttribute('role'),
            label: node.getAttribute('aria-label'),
            hintId: node.getAttribute('aria-describedby'),
            hintVisible: Boolean(node.querySelector('.data-table__hint') && !node.querySelector('.data-table__hint').hidden),
          })),
          focusableCount: [...document.querySelectorAll('a[href],button,input,select,textarea,[tabindex]')]
            .filter(item => !item.disabled && item.tabIndex >= 0 && item.offsetParent !== null).length,
        })"""
    )
    assert state["tables"]
    assert all(item["tabIndex"] is None and item["role"] is None and item["label"] is None for item in state["tables"])
    assert all(item["hintId"] is None and not item["hintVisible"] for item in state["tables"])
    classes = tab_focus_classes(page, state["focusableCount"])
    assert not any("data-table" in value for value in classes), "a fitting table added an unexpected Tab stop"
    return classes


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8766/platform/")
    parser.add_argument("--evidence-dir", type=Path)
    parser.add_argument("--metrics-output", type=Path)
    args = parser.parse_args()
    metrics = {"widths": {}, "browser": {}, "ledger": {}}

    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "coastal-intelligence-platform")
        metrics["browser"] = {"version": browser.version}
        context = browser.new_context(viewport={"width": 320, "height": 900}, device_scale_factor=1)
        page = context.new_page()
        page.goto(f"{args.base_url}?view=atlas", wait_until="networkidle", timeout=60000)
        island = ".island-view-street-panel .data-table"
        page.locator(island).wait_for(state="visible", timeout=60000)

        for width in (320, 390, 768, 1440):
            page.set_viewport_size({"width": width, "height": 900 if width < 1440 else 1000})
            page.wait_for_timeout(100)
            state = table_state(page, island)
            metrics["widths"][str(width)] = state
            assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
            if width < 1440:
                assert state["scrollWidth"] > state["clientWidth"]
                assert state["tabIndex"] == "0"
                assert state["role"] == "region"
                assert state["label"].startswith("Horizontally scrollable table: Island View Street")
                assert state["hintVisible"]
                assert state["hintId"]
                assert page.locator(f"#{state['hintId']}").is_visible()
                assert state["caption"] == "Island View Street verified measurements · EPSG:26919 / NAVD88"
                assert state["tableRows"] == 2
                assert state["rowHeaders"] == 2
                assert "NAVD88" in state["text"] and "EPSG:26919" in state["text"]
                assert "producer-published terrain derivative" in state["text"]
                if width == 320:
                    wrapper = page.locator(island)
                    wrapper.focus()
                    assert is_active_wrapper(page, island)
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
                tab_entry_and_exit_both_directions(page, island)
            else:
                assert state["scrollWidth"] <= state["clientWidth"]
                assert state["tabIndex"] is None
                assert state["role"] is None
                assert not state["hintVisible"]
                assert state["hintId"] is None
                metrics["widths"][str(width)]["tabFocusClasses"] = assert_no_fit_table_tab_stop(page)

        if args.evidence_dir:
            args.evidence_dir.mkdir(parents=True, exist_ok=True)
            page.set_viewport_size({"width": 320, "height": 900})
            page.screenshot(path=str(args.evidence_dir / "atlas-320.png"), full_page=True)
            page.set_viewport_size({"width": 1440, "height": 1000})
            page.screenshot(path=str(args.evidence_dir / "atlas-1440.png"), full_page=True)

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
        metrics["ledger"] = ledger_after
        assert ledger_after["caption"].startswith(selected_name)
        assert ledger_after["tableRows"] > 0
        assert page.locator(".event-panel .event-row.is-selected").get_attribute("data-event") == first_event
        assert ledger_after["scrollWidth"] > ledger_after["clientWidth"]
        assert ledger_after["tabIndex"] == "0"
        tab_entry_and_exit_both_directions(page, ".ledger-detail .data-table")

        failing_context = browser.new_context(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
        failing = failing_context.new_page()
        failing.route("**/data/historical-catalog.json", lambda route: route.fulfill(status=503, body="unavailable"))
        failing.goto(f"{args.base_url}?view=ledger", wait_until="networkidle", timeout=60000)
        assert failing.locator(".ledger-detail .empty-state").inner_text() == "Historical catalog unavailable."
        assert failing.locator(".ledger-detail .data-table").count() == 0

        if args.metrics_output:
            args.metrics_output.parent.mkdir(parents=True, exist_ok=True)
            args.metrics_output.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")

        print("PASS: overflow focus/arrow behavior, bidirectional Tab traversal, fit-table tab exclusion, resize/rerender, and failing catalog control")
        failing.close()
        failing_context.close()
        context.close()
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
