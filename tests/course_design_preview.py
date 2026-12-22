"""Visual and accessibility smoke tests for the course portfolio."""
from pathlib import Path
from playwright.sync_api import sync_playwright

courses = ["responsible-ai", "instructional-design-foundations", "engaging-elearning",
           "accessible-elearning", "ai-instructional-design", "ai-governance", "workplace-ethics"]
out = Path("course-preview")
out.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch()
    for path in ["courses/"] + [f"courses/{name}/overview.html" for name in courses]:
        for width in (390, 1440):
            page = browser.new_page(viewport={"width": width, "height": 900})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            response = page.goto("http://127.0.0.1:8765/" + path, wait_until="load")
            assert response and response.ok, path
            assert page.locator("h1").is_visible(), path
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), path
            if path != "courses/":
                start = page.get_by_role("link", name="Start full course")
                assert start.get_attribute("href") == "./", path
                assert page.request.get("http://127.0.0.1:8765/" + path.replace("overview.html", "")).ok, path
            if width == 390:
                page.locator(".nav-toggle").click()
                assert page.locator("nav").is_visible()
                page.keyboard.press("Escape")
                assert not page.locator("nav").is_visible()
            page.add_script_tag(path="node_modules/axe-core/axe.min.js")
            violations = page.evaluate("""async () => (await axe.run(document, {
                runOnly: {type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}
            })).violations.filter(v => ['serious','critical'].includes(v.impact)).map(v => v.id)""")
            assert not violations, f"{path} {width}: {violations}"
            assert not errors, f"{path}: {errors}"
            if path in ("courses/", "courses/responsible-ai/overview.html"):
                page.screenshot(path=str(out / f"{'directory' if path == 'courses/' else 'responsible-ai'}-{width}.png"), full_page=True)
            print(f"PASS {path} {width}px")
            page.close()
    browser.close()
