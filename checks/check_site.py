"""Run after quarto render. Requires only Python's standard library."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1] / "_site"
PAGES = {"index.html", "research.html", "industry.html", "teaching-service.html", "cv.html"}
PAPER = "papers/Agentic AI and Human-in-the-Loop Interventions_2026-0511_corrected-original.pdf"
CV = "cv/Chuan_CV.pdf"
PUBLIC = PAGES | {
    PAPER, CV, "assets/Figures/1.jpg", "assets/Figures/portrait.jpg",
    "styles.css", "robots.txt", "CNAME", "sitemap.xml", "search.json",
}
BRAND = "Chuan (River) Zhu"


class Page(HTMLParser):
    def __init__(self, name):
        super().__init__()
        self.name = name
        self.ids = set()
        self.refs = []
        self.headings = 0
        self.in_title = False
        self.title = ""
        self.meta = {}
        self.feed((ROOT / name).read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            if a["id"] in self.ids:
                errors.append(f"{self.name}: duplicate ID {a['id']}")
            self.ids.add(a["id"])
        if tag == "h1":
            self.headings += 1
        if tag == "title":
            self.in_title = True
        if tag == "meta":
            self.meta[a.get("name") or a.get("property")] = a.get("content", "")
        if tag == "img" and "alt" not in a:
            errors.append(f"{self.name}: image missing alt text")
        for attr in ("href", "src"):
            if a.get(attr):
                self.refs.append(a[attr])

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, text):
        if self.in_title:
            self.title += text
        if re.search(r"\bTODO\b|\{\{<\s*include", text):
            errors.append(f"{self.name}: placeholder or unresolved include")


errors = []
files = {f.relative_to(ROOT).as_posix() for f in ROOT.rglob("*") if f.is_file()}
for path in sorted(PUBLIC - files):
    errors.append(f"Missing public file: {path}")
for path in sorted(files - PUBLIC):
    if not path.startswith("site_libs/") or Path(path).suffix.lower() not in {".js", ".css", ".woff", ".woff2"}:
        errors.append(f"Unexpected public file: {path}")
if any(f.is_symlink() for f in ROOT.rglob("*")):
    errors.append("Symbolic links are not allowed in the Pages artifact")

pages = {name: Page(name) for name in sorted(PAGES & files)}
if "search.json" in files:
    for entry in json.loads((ROOT / "search.json").read_text(encoding="utf-8")):
        if "index.html" in pages:
            pages["index.html"].refs.append(entry["href"])

checked = 0
for name, page in pages.items():
    if page.headings != 1 or page.title.count(BRAND) != 1:
        errors.append(f"{name}: expected one H1 and one site name in title")
    if not page.meta.get("description") or page.meta.get("og:title") != page.title:
        errors.append(f"{name}: missing description or inconsistent social title")
    for ref in page.refs:
        if urlsplit(ref).scheme or ref.startswith("//"):
            continue
        checked += 1
        dest = urlsplit(urljoin("https://example.invalid/" + name, ref))
        path = unquote(dest.path).lstrip("/") or "index.html"
        if path not in files:
            errors.append(f"{name}: missing destination {ref}")
        elif dest.fragment and path in pages and unquote(dest.fragment) not in pages[path].ids:
            errors.append(f"{name}: missing fragment {ref}")

for path in (CV, PAPER):
    if path in files and (ROOT / path).read_bytes() != (ROOT.parent / path).read_bytes():
        errors.append(f"Outdated download: {path}")
if errors:
    raise SystemExit("\n".join(errors))
print(f"Passed: {len(pages)} pages, {checked} local references including search, 2 downloads.")
