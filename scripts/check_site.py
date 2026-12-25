"""Check key generated routes without network requests."""

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit


ORIGIN = "https://rnext.it"
ROUTES = (
    "/", "/raffaello-bonghi/", "/contact/", "/robot/", "/sport/",
    "/project/", "/review/", "/posts/", "/jetson_stats/",
)
HOME_LINKS = set(ROUTES) - {"/"}
LEGACY_ROUTES = ("/blog/", *(f"/page{n}/" for n in range(2, 21)))


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = set()
        self.text = []
        self.refresh = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("href"):
            self.links.add(attrs["href"])
        if tag == "meta" and attrs.get("http-equiv", "").lower() == "refresh":
            self.refresh.append(attrs.get("content", ""))

    def handle_data(self, data):
        self.text.append(data)


def parse_page(root, route):
    page = Page()
    page.feed((root / route.strip("/") / "index.html").read_text(encoding="utf-8"))
    return page


def check(root):
    errors = []
    pages = {}
    for route in (*ROUTES, *LEGACY_ROUTES):
        try:
            pages[route] = parse_page(root, route)
        except FileNotFoundError:
            errors.append(f"Missing generated page: {route}")

    if "/" in pages:
        home = pages["/"]
        if "Robotics & Automation" not in "".join(home.text):
            errors.append("The root route is not the expected splash homepage")
        targets = {urlsplit(urljoin(ORIGIN + "/", href)) for href in home.links}
        paths = {url.path.rstrip("/") + "/" for url in targets if url.hostname == "rnext.it"}
        for route in sorted(HOME_LINKS - paths):
            errors.append(f"Homepage link missing: {route}")

    for route in LEGACY_ROUTES:
        if route in pages:
            targets = [
                urlsplit(urljoin(ORIGIN + route, value.split("=", 1)[1].strip(" \"'")))
                for value in pages[route].refresh
                if "=" in value
            ]
            if not any(url.hostname == "rnext.it" and url.path == "/posts/" for url in targets):
                errors.append(f"Legacy route must redirect to /posts/: {route}")

    return errors


if __name__ == "__main__":
    errors = check(Path(sys.argv[1] if len(sys.argv) > 1 else "_site"))
    if errors:
        sys.exit("\n".join(errors))
    print("Verified homepage, main routes, and legacy post redirects.")
