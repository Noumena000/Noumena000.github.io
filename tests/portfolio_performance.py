"""Collect local page-load measurements. These are not field Core Web Vitals."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    results = []
    for width in (390, 1440):
        page = browser.new_page(viewport={"width": width, "height": 900})
        page.goto("http://127.0.0.1:8765/", wait_until="networkidle")
        results.append(page.evaluate("""() => {
          const n = performance.getEntriesByType('navigation')[0];
          const resources = performance.getEntriesByType('resource');
          return {viewport: innerWidth, domContentLoadedMs: Math.round(n.domContentLoadedEventEnd),
            loadMs: Math.round(n.loadEventEnd), resourceCount: resources.length,
            transferBytes: n.transferSize + resources.reduce((sum,r) => sum+r.transferSize,0)};
        }"""))
        page.close()
    browser.close()
Path("qa-screenshots").mkdir(exist_ok=True)
Path("qa-screenshots/performance.json").write_text(json.dumps(results, indent=2))
print(json.dumps(results, indent=2))
