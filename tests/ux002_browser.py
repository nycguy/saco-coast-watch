"""UX-002 browser evidence: three prototypes, target widths, interaction and a11y checks."""
from pathlib import Path
import json
import os
from playwright.sync_api import sync_playwright

BASE = os.environ.get("UX002_BASE", "http://127.0.0.1:8765/ux-002/")
ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/ux-002/evidence"
PAGES = {
    "signal": "signal-board.html",
    "atlas": "coastal-atlas.html",
    "ledger": "evidence-ledger.html",
}
WIDTHS = [320, 375, 390, 430, 768, 1440]


def assert_no_horizontal_overflow(page, width):
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"), width


def run():
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    axe_path = Path("/tmp/ux002-a11y/node_modules/axe-core/axe.min.js")
    axe_source = axe_path.read_text() if axe_path.exists() else None
    report = {"pages": {}, "axe": {}, "interaction": {}, "performance": {}}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for name, path in PAGES.items():
            page_report = {}
            page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
            start = page.evaluate("performance.now()")
            page.goto(BASE + path, wait_until="networkidle")
            load_ms = page.evaluate("performance.now()") - start
            page_report["load_ms"] = round(load_ms, 1)
            assert page.locator("h1").count() == 1
            assert page.locator("text=Research only").count() >= 1
            assert page.locator("text=Unavailable").count() >= 1 or name == "signal"
            assert_no_horizontal_overflow(page, 390)
            if axe_source:
                page.add_script_tag(content=axe_source)
                axe_result = page.evaluate("""async () => {
                    const result = await axe.run(document, { resultTypes: ['violations'] });
                    return result.violations.map(item => ({id:item.id, impact:item.impact, nodes:item.nodes.map(node => ({target:node.target, html:node.html, failureSummary:node.failureSummary}))}));
                }""")
                report["axe"][name] = axe_result
                assert not [item for item in axe_result if item["impact"] in ("critical", "serious")], axe_result
            if name == "signal":
                page.locator("[data-view='outlook']").click()
                assert page.locator("text=Official coastal-grid guidance").count() == 1
                page.locator("[data-action='source']").first.click()
                assert page.locator("text=Source details").count() == 1
                page.locator("[data-action='close-dialog']").first.click()
                page.locator("[data-view='now']").click()
                page.locator("[data-action='toggle-stale']").click()
                assert page.locator("text=Stale capture").count() >= 1
                page.locator("[data-view='monitor']").click()
                page.locator("[data-pref='enabled']").check()
                assert "Saved locally" in page.locator("[data-pref-status]").inner_text()
                report["interaction"][name] = ["outlook", "source dialog", "stale state", "monitor preference"]
            elif name == "atlas":
                page.locator("[data-action='toggle-map']").first.click()
                assert page.locator("text=Map tiles unavailable").count() == 1
                assert page.locator("text=Text-first index").count() == 1
                page.locator("[data-view='history']").click()
                assert page.locator("text=Place-linked history").count() == 1
                report["interaction"][name] = ["map fallback", "feature list", "history view"]
            else:
                page.locator("[data-event]").nth(1).click()
                assert page.locator("text=December 2022 Coastal Storm").count() >= 1
                page.locator("[data-window='past24']").click()
                assert page.locator("[data-window='past24'].is-active").count() == 1
                page.locator("[data-view='monitor']").click()
                assert page.locator("text=Personal monitoring").count() == 1
                report["interaction"][name] = ["event selection", "fixed comparison window", "monitor view"]
            page.close()
            for width in WIDTHS:
                shot = browser.new_page(viewport={"width": width, "height": 960}, device_scale_factor=1)
                shot.goto(BASE + path, wait_until="networkidle")
                dimensions = shot.evaluate("({scrollWidth:document.documentElement.scrollWidth,clientWidth:document.documentElement.clientWidth})")
                assert dimensions["scrollWidth"] <= dimensions["clientWidth"] + 1, (name, width, dimensions)
                page_report[str(width)] = {"height": shot.evaluate("document.body.scrollHeight")}
                if width in (390, 1440):
                    shot.screenshot(path=str(EVIDENCE / f"{name}-{width}-full.png"), full_page=True)
                shot.close()
            report["pages"][name] = page_report
            report["performance"][name] = {"network_idle_ms": page_report["load_ms"]}
        browser.close()
    (EVIDENCE / "ux002-browser-report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run()
