"""Optional smoke test. Requires Playwright with Chromium."""

from pathlib import Path

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (390, 1280):
        page = browser.new_page(viewport={"width": width, "height": 890})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto((root / "index.html").as_uri())
        assert page.locator("article").count() == 6
        page.fill("#q", "700")
        assert page.locator("article").count() == 3
        page.select_option("#site", "South")
        assert page.locator("article").count() == 1
        page.click("#reset")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.set_input_files("#file", root / "index.html")
        page.wait_for_selector("#error:not(:empty)", timeout=3000)
        if (root / "data/catalog.json").exists():
            page.set_input_files("#file", root / "data/catalog.json")
            page.wait_for_selector("text=Local catalogue", timeout=3000)
            page.click("#next")
            assert "Page 2 " in page.inner_text("#page")
            page.fill("#q", "H-251")
            assert page.locator("article").count() == 1
            page.click("summary")
            assert "H-251" in page.inner_text("article")
            page.locator("article button").first.click()
            assert page.locator("article").count() > 1
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        print("Browser checks passed", width)
        page.close()
    browser.close()
