"""Run against the preview server with Playwright and axe-core installed."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

PAGES = ["/", "/resume.html", "/projects/open-institute-of-philosophy.html",
         "/projects/socratic-assessment-platform.html", "/projects/logos-learning-academy.html",
         "/projects/speed-grader.html", "/projects/critical-listening-assistant.html"]
REPORT = Path("qa-screenshots")
REPORT.mkdir(exist_ok=True)
results = []
with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    for path in PAGES:
        response = page.goto("http://127.0.0.1:8765" + path, wait_until="load")
        if not response or response.status != 200:
            raise RuntimeError(f"Unable to load {path}")
        page.add_script_tag(path="node_modules/axe-core/axe.min.js")
        audit = page.evaluate("""async () => await axe.run(document, {
          runOnly: {type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}
        })""")
        results.append({"page": path, "violations": audit["violations"],
                        "incomplete": [{"id": x["id"], "impact": x["impact"]} for x in audit["incomplete"]]})
    browser.close()
(REPORT / "accessibility.json").write_text(json.dumps(results, indent=2))
for result in results:
    print(result["page"], [(v["id"], v["impact"], len(v["nodes"])) for v in result["violations"]])
# Report all issues, and block serious or critical automated findings.
if any(v["impact"] in ("serious", "critical") for r in results for v in r["violations"]):
    raise SystemExit("Serious accessibility findings; see accessibility.json")
