"""Check the generated rnext.it site without making network requests."""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ORIGIN = "https://rnext.it"
ARCHIVES = {"/posts/", "/categories/", "/tags/"}
MENU = {"/raffaello-bonghi/", "/robot/", "/sport/", "/project/", "/review/", "/posts/"}


class Page(HTMLParser):
    def __init__(self, route):
        super().__init__()
        self.route = route
        self.links = set()
        self.in_menu = False
        self.menu = []
        self.buttons = set()
        self.posts = []
        self.text = []
        self.redirect = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "nav":
            self.in_menu = attrs.get("id") == "site-nav"
        if tag == "meta" and attrs.get("http-equiv", "").lower() == "refresh":
            self.redirect = attrs.get("content", "invalid")
        if tag != "a" or not attrs.get("href"):
            return
        target = urlsplit(urljoin(ORIGIN + self.route, attrs["href"]))
        if target.hostname != "rnext.it":
            return
        path = target.path.rstrip("/") + "/"
        self.links.add(path)
        if self.in_menu and path != "/":
            self.menu.append(path)
        if "btn" in attrs.get("class", "").split():
            self.buttons.add(path)
        if "permalink" in attrs.get("rel", "").split():
            self.posts.append(path)

    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_menu = False

    def handle_data(self, data):
        self.text.append(data)


def check(root):
    errors = []

    def read(route, redirect_to=None):
        page = Page(route)
        file = root / route.strip("/") / "index.html"
        if not file.is_file():
            errors.append(f"Missing generated page: {route}")
            return page
        page.feed(file.read_text(encoding="utf-8"))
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
    if "Robotics & Automation" not in "".join(home.text):
        errors.append("Expected splash homepage at /")
    if set(home.menu) != MENU or len(home.menu) != len(MENU):
        errors.append(f"Unexpected primary menu: {home.menu}")
    for route in sorted({"/contact/", "/jetson_stats/"} - home.links):
        errors.append(f"Missing homepage link: {route}")
    for route in sorted((MENU - ARCHIVES) | {"/contact/"}):
        read(route)
    archived = set()
    for route in sorted(ARCHIVES):
        archive = read(route)
        if route == "/posts/":
            archived.update(archive.posts)
        for missing in sorted(ARCHIVES - {route} - archive.buttons):
            errors.append(f"Missing archive button: {route} -> {missing}")

    # The blog is separate from the main menu. Check every generated page.
    numbers = sorted(int(p.name[4:]) for p in (root / "blog").glob("page*")
                     if p.is_dir() and p.name[4:].isdigit())
    if not numbers or numbers != list(range(2, len(numbers) + 2)):
        errors.append("Missing or nonconsecutive blog pagination")
    routes = ["/blog/"] + [f"/blog/page{n}/" for n in numbers]
    # The published homepage paginator linked through page 20 before the move.
    for n in range(2, 21):
        target = f"/blog/page{n}/"
        if target not in routes:
            errors.append(f"Missing legacy redirect destination: {target}")
        read(f"/page{n}/", redirect_to=target)
    seen = set()
    for i, route in enumerate(routes):
        page = read(route)
        for neighbor in (i - 1, i + 1):
            if 0 <= neighbor < len(routes) and routes[neighbor] not in page.links:
                errors.append(f"Missing pagination link: {route} -> {routes[neighbor]}")
        if not 1 <= len(page.posts) <= 5 or (i < len(routes) - 1 and len(page.posts) != 5):
            errors.append(f"Unexpected post count on {route}: {len(page.posts)}")
        for post in page.posts:
            if post in seen:
                errors.append(f"Duplicate paginated post: {post}")
            seen.add(post)

    if archived != seen:
        errors.append(f"Archive and blog disagree: {sorted(archived ^ seen)}")

    store = root / "assets/js/lunr/lunr-store.js"
    if not store.is_file():
        errors.append("Missing Lunr store")
    else:
        urls = re.findall(r'"url"\s*:\s*"([^"]+)"', store.read_text(encoding="utf-8"))
        if not any(urlsplit(url).path.rstrip("/") == "/posts" for url in urls):
            errors.append("Lunr is missing the static Posts archive")
        if any(re.fullmatch(r"/(?:blog(?:/page\d+)?|page\d+)/?", urlsplit(url).path) for url in urls):
            errors.append("Lunr includes duplicate blog listing pages")
        if any(urlsplit(url).hostname in {"localhost", "0.0.0.0", "127.0.0.1"} for url in urls):
            errors.append("Lunr points to a local server")
    return errors


if __name__ == "__main__":
    errors = check(Path(sys.argv[1] if len(sys.argv) > 1 else "_site"))
    if errors:
        sys.exit("\n".join(errors))
    print("Verified splash, primary menu, development exclusions, routes, archive buttons, pagination and Lunr.")
