"""Check the generated rnext.it site without making network requests."""

import os
import re
import sys
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ORIGIN = "https://rnext.it"
ARCHIVES = {"/posts/", "/categories/", "/tags/"}
ADSENSE = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js"


class Page(HTMLParser):
    def __init__(self, route):
        super().__init__()
        self.route = route
        self.links = set()
        self.in_menu = False
        self.menu = []
        self.buttons = set()
        self.posts = []
        self.lang = None
        self.og_locale = None
        self.splash = False
        self.ids = set()
        self.references = set()
        self.absolute = set()
        self.environment = None
        self.ad_slots = 0
        self.invalid_loader = False
        self.ad_loaders = 0
        self.redirect = False
        self.in_head = self.in_title = False
        self.metadata = {"title": [], "description": []}
        self.headings = []
        self.missing_alt = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "head":
            self.in_head = True
        elif self.in_head and tag == "title":
            self.in_title = True
            self.metadata["title"].append("")
        elif self.in_head and tag == "meta" and (attrs.get("name") or "").lower() == "description":
            self.metadata["description"].append(attrs.get("content") or "")
        elif re.fullmatch("h[1-6]", tag):
            classes = (attrs.get("class") or "").split()
            self.headings.append((int(tag[1]), self.getpos()[0], classes))
        elif tag == "img" and "alt" not in attrs:
            self.missing_alt.append(self.getpos()[0])
        if tag == "ins" and "adsbygoogle" in attrs.get("class", "").split():
            self.ad_slots += 1
        if tag == "html":
            self.environment = attrs.get("data-build")
            self.lang = attrs.get("lang")
        if tag == "meta" and attrs.get("property") == "og:locale":
            self.og_locale = attrs.get("content")
        if tag == "script" and attrs.get("src"):
            src = urlsplit(attrs["src"])
            if src.path.endswith("/adsbygoogle.js"):
                if src._replace(query="", fragment="").geturl() == ADSENSE:
                    self.ad_loaders += 1
                else:
                    self.invalid_loader = True
        if tag == "body":
            self.splash = "layout--splash" in attrs.get("class", "").split()
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        for attr in ("href", "src", "poster", "data-src"):
            value = attrs.get(attr)
            if value:
                self.reference(value)
        if tag == "nav":
            self.in_menu = attrs.get("id") == "site-nav"
        if tag == "meta" and attrs.get("http-equiv", "").lower() == "refresh":
            self.redirect = attrs.get("content", "invalid")
        if tag != "a" or not attrs.get("href"):
            return
        target = urlsplit(urljoin(ORIGIN + self.route, attrs["href"]))
        if target.hostname != "rnext.it":
            return
        if urlsplit(attrs["href"]).netloc and (self.in_menu or "permalink" in attrs.get("rel", "")):
            self.absolute.add(attrs["href"])
        path = target.path.rstrip("/") + "/"
        self.links.add(path)
        if self.in_menu and path != "/":
            self.menu.append(path)
        if "btn" in attrs.get("class", "").split():
            self.buttons.add(path)
        if "permalink" in attrs.get("rel", "").split():
            self.posts.append(path)

    def handle_data(self, data):
        if self.in_title:
            self.metadata["title"][-1] += data

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False
        if tag in ("head", "title"):
            self.in_title = False
        if tag == "nav":
            self.in_menu = False

    def reference(self, value):
        target = urlsplit(urljoin(ORIGIN + self.route, value))
        if target.hostname in {"rnext.it", "www.rnext.it"}:
            self.references.add((unquote(target.path), unquote(target.fragment)))


def audit(pages):
    """Report editorial issues without blocking builds on legacy content."""
    warnings = defaultdict(list)
    owners = defaultdict(list)
    for page in pages.values():
        if page.redirect:
            continue
        for field, values in page.metadata.items():
            if len(values) > 1:
                warnings[f"multiple {field} tags"].append(page.route)
            if not values or not all(value.strip() for value in values):
                warnings[f"missing or blank {field}"].append(page.route)
            for value in {" ".join(v.split()).casefold() for v in values if v.strip()}:
                owners[field, value].append(page.route)

        h1_count = sum(level == 1 for level, _, _ in page.headings)
        if h1_count != 1:
            warnings["missing H1" if not h1_count else "multiple H1"].append(page.route)
        previous = 0
        for level, line, classes in page.headings:
            if level > previous + 1:
                start = f"H{previous}" if previous else "start"
                component = f" (.{classes[0]})" if classes else ""
                warnings[f"{start} -> H{level}{component}"].append(f"{page.route}:{line}")
            previous = level
        for line in page.missing_alt:
            warnings["img without alt"].append(f"{page.route}:{line}")

    for (field, _), routes in owners.items():
        if len(routes) > 1:
            warnings[f"duplicate {field}"].append(", ".join(routes))
    return warnings


def check(root):
    errors = []
    files = {f.relative_to(root).as_posix() for f in root.rglob("*") if f.is_file()}
    pages = {}
    for name in sorted(files):
        if name.endswith(".html"):
            route = "/" + name
            page = Page(route.removesuffix("/index.html") + "/" if route.endswith("/index.html") else route)
            page.feed((root / name).read_text(encoding="utf-8"))
            pages[name] = page

    # Use the actual build, even when the shell no longer has JEKYLL_ENV set.
    environment = pages["index.html"].environment if "index.html" in pages else None
    if not environment or os.environ.get("JEKYLL_ENV", environment) != environment:
        errors.append("Missing or inconsistent Jekyll build environment")

    def validate(source, path, fragment=""):
        name = path.lstrip("/") or "index.html"
        candidates = (name, name + ".html", name.rstrip("/") + "/index.html")
        dest = next((f for f in candidates if f in files), None)
        if not dest:
            errors.append(f"{source}: missing target {path}")
        elif fragment and dest in pages and fragment not in pages[dest].ids:
            errors.append(f"{source}: missing anchor {path}#{fragment}")

    for name, page in pages.items():
        for path, fragment in sorted(page.references):
            validate(name, path, fragment)
        if page.environment and not page.redirect:
            if not page.lang or not page.og_locale or page.og_locale.split("_")[0] != page.lang:
                errors.append(f"{name}: inconsistent lang={page.lang!r}, og:locale={page.og_locale!r}")
        if environment == "preview" and page.absolute:
            errors.append(f"{name}: production navigation in preview: {sorted(page.absolute)}")

    def read(route, redirect_to=None):
        page = pages.get(route.lstrip("/") + "index.html")
        if not page:
            errors.append(f"Missing generated page: {route}")
            return Page(route)
        if redirect_to:
            target = str(page.redirect).split("=", 1)[-1].strip()
            if urljoin(ORIGIN + route, target) != ORIGIN + redirect_to:
                errors.append(f"Expected redirect: {route} -> {redirect_to}, got {target}")
        elif page.redirect:
            errors.append(f"Unexpected redirect: {route}")
        return page

    for name in ("AGENTS.md", "AGENTS.html", "Gemfile", "Gemfile.lock", "docker-compose.yml",
                 "rakefile", "scripts/check_site.py", ".devcontainer/devcontainer.json"):
        if (root / name).exists():
            errors.append(f"Development file published: {name}")

    home = read("/")
    if home.lang != "en":
        errors.append("Expected English as the default homepage language")
    italian = read("/tech/che-nome-dare-robot/")
    if (italian.lang, italian.og_locale) != ("it", "it_IT"):
        errors.append("Expected Italian HTML and Open Graph language on the robot naming article")
    if not home.splash:
        errors.append("Expected splash homepage at /")
    if "/posts/" not in home.menu or len(home.menu) != len(set(home.menu)):
        errors.append(f"Unexpected primary menu: {home.menu}")
    for route in sorted({"/contact/", "/jetson_stats/"} - home.links):
        errors.append(f"Missing homepage link: {route}")
    for route in sorted((set(home.menu) - ARCHIVES) | {"/contact/"}):
        read(route)
    archived = []
    for route in sorted(ARCHIVES):
        archive = read(route)
        if route == "/posts/":
            archived = archive.posts
        for missing in sorted(ARCHIVES - {route} - archive.buttons):
            errors.append(f"Missing archive button: {route} -> {missing}")

    read("/blog/", redirect_to="/posts/")
    if home.posts != archived[:2] or "/posts/" not in home.links:
        errors.append("Expected the two latest posts and the full archive link on the splash")
    if not archived or len(archived) != len(set(archived)):
        errors.append("Empty or duplicate Posts archive")

    # Posts are the only pages eligible for the manual banner.
    posts = set(archived) if environment == "production" else set()
    for name, page in pages.items():
        if page.invalid_loader:
            errors.append(f"{name}: unexpected AdSense loader URL")
        expected = int(page.route in posts)
        if page.ad_slots != expected or page.ad_loaders != expected:
            errors.append(f"{name}: expected {expected} ad slot and loader, "
                          f"found {page.ad_slots} slots and {page.ad_loaders} loaders")

    # The splash replaces page one. Subsequent pages keep their original offsets.
    config = (Path(__file__).resolve().parents[1] / "_config.yml").read_text(encoding="utf-8")
    size = int(re.search(r"^paginate:\s*(\d+)", config, re.MULTILINE)[1])
    routes = ["/"] + [f"/page{n}/" for n in range(2, (len(archived) + size - 1) // size + 1)]
    for i, route in enumerate(routes[1:], start=1):
        page = read(route)
        if page.posts != archived[i * size:(i + 1) * size]:
            errors.append(f"Wrong post order or count on {route}")
        for neighbor in (i - 1, i + 1):
            if neighbor < len(routes) and routes[neighbor] not in page.links:
                errors.append(f"Missing pagination link: {route} -> {routes[neighbor]}")

    store = root / "assets/js/lunr/lunr-store.js"
    if not store.is_file():
        errors.append("Missing Lunr store")
    else:
        urls = re.findall(r'"url"\s*:\s*"([^"]+)"', store.read_text(encoding="utf-8"))
        for url in urls:
            target = urlsplit(url)
            if environment == "preview" and target.netloc:
                errors.append(f"Absolute Lunr URL in preview: {url}")
            validate("Lunr", unquote(target.path))
        if len(urls) != len(set(urls)):
            errors.append("Duplicate URLs in Lunr")
        if not any(urlsplit(url).path.rstrip("/") == "/posts" for url in urls):
            errors.append("Lunr is missing the static Posts archive")
        if any(re.fullmatch(r"/(?:blog(?:/page\d+)?|page\d+)/?", urlsplit(url).path) for url in urls):
            errors.append("Lunr includes redirect or pagination pages")
        if any(urlsplit(url).hostname in {"localhost", "0.0.0.0", "127.0.0.1"} for url in urls):
            errors.append("Lunr points to a local server")
    print(f"Checked {len(pages)} HTML files in {environment}.")
    for issue, findings in sorted(audit(pages).items()):
        print(f"Warning: {issue} ({len(findings)}): " + "; ".join(findings))
    return errors


if __name__ == "__main__":
    errors = check(Path(sys.argv[1] if len(sys.argv) > 1 else "_site"))
    if errors:
        sys.exit("\n".join(errors))
    print("Verified splash, primary menu, development exclusions, routes, archive buttons, pagination and Lunr.")
