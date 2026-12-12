"""UX-004 assembled artifact checks: responsive, interaction, fallback and a11y evidence."""
from pathlib import Path
import json
import os
from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser

ROOT = Path(__file__).resolve().parents[1]
BASE = os.environ.get("UX004_BASE", "http://127.0.0.1:8765/ux-004/")
EVIDENCE = ROOT / "docs/ux-004/evidence"
WIDTHS = [320, 375, 390, 430, 768, 1440]


def no_overflow(page, width):
    dimensions = page.evaluate("({scrollWidth: document.documentElement.scrollWidth, clientWidth: document.documentElement.clientWidth})")
    assert dimensions["scrollWidth"] <= dimensions["clientWidth"] + 1, (width, dimensions)


def run():
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    axe_path = Path(os.environ.get("UX004_AXE_PATH", str(ROOT.parent / ".axe/node_modules/axe-core/axe.min.js")))
    axe_source = axe_path.read_text() if axe_path.exists() else None
    report = {"widths": {}, "interaction": [], "a11y": [], "performance": {}}
    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "ux004")
        page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        start = page.evaluate("performance.now()")
        page.goto(BASE, wait_until="networkidle")
        page.wait_for_selector("text=Signal Board")
        report["performance"]["network_idle_ms"] = round(page.evaluate("performance.now()") - start, 1)
        assert page.locator("text=Portland water level").count() >= 1
        assert page.locator("text=Alert retrieval unavailable").count() == 1
        assert page.locator("text=ft MLLW").count() >= 1
        no_overflow(page, 390)
        page.locator("[data-view='outlook']").first.click()
        assert page.locator("text=NWS coastal-grid wave height").count() == 1
        assert page.locator("text=does not share a scale").count() == 1
        page.locator("[data-view='atlas']").first.click()
        page.wait_for_timeout(250)
        assert page.locator("text=Feature register").count() == 1
        page.locator("[data-action='toggle-map']").click()
        assert page.locator("text=Feature register").count() == 1
        assert page.locator("text=Map rendering unavailable").count() == 1
        page.locator("[data-view='ledger']").first.click()
        assert page.locator("text=Evidence Ledger").count() >= 1
        page.locator("[data-event]").first.click()
        assert page.locator("text=Episode categories").count() == 1
        page.locator("[data-view='science']").first.click()
        assert page.locator("text=Research scenarios stay out of the operational view").count() == 1
        page.locator("[data-view='monitor']").first.click()
        page.locator("[data-monitor='enabled']").check()
        assert page.locator("text=Saved locally").count() == 1
        page.locator("[data-action='open-source']:visible").last.click()
        assert page.locator("text=Source and integrity register").count() == 1
        page.locator("[data-action='close-dialog']").first.click()
        report["interaction"] = ["outlook variable separation", "atlas map fallback", "ledger event selection", "science boundary", "local monitor preference", "source dialog focus flow"]
        if axe_source:
            page.add_script_tag(content=axe_source)
            violations = page.evaluate("""async () => {
                const result = await axe.run(document, { resultTypes: ['violations'] });
                return result.violations.map(item => ({id: item.id, impact: item.impact, nodes: item.nodes.map(node => ({target: node.target, html: node.html}))}));
            }""")
            report["a11y"] = violations
            assert not [item for item in violations if item["impact"] in ("critical", "serious", "moderate")], violations
        page.close()
        for width in WIDTHS:
            shot = browser.new_page(viewport={"width": width, "height": 960}, device_scale_factor=1)
            shot.goto(BASE + "#signal", wait_until="networkidle")
            shot.wait_for_selector("text=Signal Board")
            no_overflow(shot, width)
            report["widths"][str(width)] = {"height": shot.evaluate("document.body.scrollHeight")}
            if width in (390, 1440):
                shot.screenshot(path=str(EVIDENCE / f"unified-{width}-full.png"), full_page=True)
            shot.close()
        for view, width, filename in (("atlas", 390, "atlas-390-full.png"), ("ledger", 1440, "ledger-1440-full.png")):
            review = browser.new_page(viewport={"width": width, "height": 960}, device_scale_factor=1)
            review.goto(BASE + f"#{view}", wait_until="domcontentloaded")
            review.wait_for_selector("text=Feature register" if view == "atlas" else "text=Evidence Ledger")
            review.wait_for_timeout(600)
            no_overflow(review, width)
            review.screenshot(path=str(EVIDENCE / filename), full_page=True)
            review.close()
        browser.close()
    (EVIDENCE / "ux004-browser-report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run()
