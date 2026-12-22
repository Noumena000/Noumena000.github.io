"""Check external links on portfolio pages. Network failures require manual review."""
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import json

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = set()
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            url = dict(attrs).get("href", "")
            if url.startswith(("https://", "http://")):
                self.urls.add(url.split("#")[0])

urls = set()
for path in [Path("index.html"), Path("resume.html"), *Path("projects").glob("*.html")]:
    parser = Links()
    parser.feed(path.read_text())
    urls.update(parser.urls)

def check(url):
    try:
        request = Request(url, headers={"User-Agent": "PortfolioLinkAudit/1.0"})
        with urlopen(request, timeout=20) as response:
            return {"url": url, "status": response.status, "destination": response.url}
    except Exception as error:
        return {"url": url, "review": str(error)}

with ThreadPoolExecutor(max_workers=8) as pool:
    results = list(pool.map(check, sorted(urls)))
Path("qa-screenshots").mkdir(exist_ok=True)
Path("qa-screenshots/external-links.json").write_text(json.dumps(results, indent=2))
for result in results:
    print(result)
