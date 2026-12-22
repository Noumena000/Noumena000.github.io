"""Chromium layout and interaction smoke tests, with review screenshots."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
screens = ROOT / "qa-screenshots"
screens.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width, height in [(1440,1000),(1024,768),(768,1024),(390,844),(320,700)]:
        page = browser.new_page(viewport={"width":width,"height":height},reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto("http://127.0.0.1:8765/", wait_until="networkidle")
        page.evaluate("Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode().catch(()=>{})}))")
        assert not page.evaluate("document.documentElement.scrollWidth > innerWidth"), f"Horizontal overflow at {width}px"
        assert not page.evaluate("[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src)"), f"Broken images at {width}px"
        assert not errors, errors
        if width <= 900:
            page.locator(".nav-toggle").click()
            assert page.locator(".nav").is_visible()
            page.keyboard.press("Escape")
            assert not page.locator(".nav").is_visible()
        if width in (1440,390):
            page.screenshot(path=str(screens / f"homepage-{width}.png"))
            page.locator("#selected-work").scroll_into_view_if_needed()
            page.screenshot(path=str(screens / f"selected-work-{width}.png"))
        print(f"PASS {width}px")
        page.close()
    page = browser.new_page(java_script_enabled=False,viewport={"width":390,"height":844})
    page.goto("http://127.0.0.1:8765/")
    assert page.locator(".nav").is_visible()
    page.close()
    page = browser.new_page()
    page.goto("http://127.0.0.1:8765/resume.html")
    assert page.get_by_role("heading",name="Benjamin A. Moss, MA").is_visible()
    assert page.get_by_role("button",name="Print / save as PDF").is_visible()
    page.pdf(path=str(screens / "resume-review.pdf"),format="A4")
    print("PASS no-JS navigation and résumé")
    browser.close()
