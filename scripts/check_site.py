"""Check key generated routes without network requests."""

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit


ORIGIN = "https://rnext.it"
ROUTES = (
    "/", "/raffaello-bonghi/", "/contact/", "/robot/", "/sport/",
    "/project/", "/review/", "/posts/", "/blog/",
)
HOME_LINKS = (set(ROUTES) - {"/", "/blog/"}) | {"/jetson_stats/"}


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
    for route in (*ROUTES, "/blog/page2/"):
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

    for route, target in (("/blog/", "/blog/page2/"), ("/blog/page2/", "/blog/")):
        if route not in pages:
            continue
        page = pages[route]
        if page.refresh:
            errors.append(f"Unexpected blog redirect: {route}")
        if not any(urljoin(ORIGIN + route, href) == ORIGIN + target for href in page.links):
            errors.append(f"Missing pagination link: {route} -> {target}")

    return errors


if __name__ == "__main__":
    errors = check(Path(sys.argv[1] if len(sys.argv) > 1 else "_site"))
    if errors:
        sys.exit("\n".join(errors))
    print("Verified homepage, main routes, and blog pagination.")
