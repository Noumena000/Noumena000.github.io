"""Branch-only portfolio checks. Run from repository root."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = []
        self.links = []
        self.images = []
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a: self.ids.append(a["id"])
        for prop in ("href", "src"):
            if prop in a: self.links.append(a[prop])
        if tag == "img": self.images.append(a)

for filename in ("index.html", "resume.html", *[str(p.relative_to(ROOT)) for p in sorted((ROOT / "projects").glob("*.html"))]):
    path = ROOT / filename
    page = Page(path)
    assert len(page.ids) == len(set(page.ids)), f"{filename}: duplicate IDs"
    for image in page.images:
        assert "alt" in image, f"{filename}: missing alt: {image}"
    for link in page.links:
        url = urlsplit(link)
        if not link or url.scheme or url.netloc: continue
        target = (path.parent / unquote(url.path)).resolve() if url.path else path
        if target.is_dir(): target /= "index.html"
        assert target.is_file(), f"{filename}: missing {link}"
        if url.fragment and target.suffix == ".html":
            assert unquote(url.fragment) in Page(target).ids, f"{filename}: broken anchor {link}"
    print(f"{filename}: {len(page.links)} references, {len(page.images)} images; PASS")

expected = {"top","open-institute","instructional-design","current-work","noumena-advisory","open-education","about","projects","education","engineering","research","publications","contact","selected-work"}
assert expected <= set(Page(ROOT / "index.html").ids), "Legacy section IDs must remain."
assert "not an authorized or accredited college" in (ROOT / "index.html").read_text()
print("Legacy anchors and institutional disclosure: PASS")
