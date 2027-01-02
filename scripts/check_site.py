"""Check the generated rnext.it site without making network requests."""

import json
import os
import re
import sys
import xml.etree.ElementTree as ET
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
        self.project_resources = []
        self.permalink_targets = []
        self.lang = None
        self.og_locale = None
        self.social = defaultdict(list)
        self.splash = False
        self.ids = set()
        self.references = set()
        self.absolute = set()
        self.environment = None
        self.ad_slots = 0
        self.invalid_loader = False
        self.ad_loaders = 0
        self.youtube = set()
        self.video_errors = []
        self.redirect = False
        self.in_head = self.in_title = False
        self.icon_styles = []
        self.metadata = {"title": [], "description": []}
        self.headings = []
        self.missing_alt = []
        self.responsive_images = set()
        self.publication_dates = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and (attrs.get("property") == "article:published_time"
                              or attrs.get("itemprop") == "datePublished"):
            self.publication_dates.add(attrs.get("content"))
        if tag == "time" and "dt-published" in attrs.get("class", "").split():
            self.publication_dates.add(attrs.get("datetime"))
        if tag == "head":
            self.in_head = True
        elif self.in_head and tag == "link":
            href = attrs.get("href") or ""
            if "fontawesome" in href or href == "/assets/icons.css":
                self.icon_styles.append(href)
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
        if self.in_head and tag == "meta":
            key = attrs.get("property") or attrs.get("name") or ""
            if key.startswith(("og:", "twitter:")):
                value = (attrs.get("content") or "").strip()
                self.social[key].append(value)
                if key == "og:image" and value:
                    self.reference(value)
        if tag == "script" and attrs.get("src"):
            src = urlsplit(attrs["src"])
            if src.path.endswith("/adsbygoogle.js"):
                if src._replace(query="", fragment="").geturl() == ADSENSE:
                    self.ad_loaders += 1
                else:
                    self.invalid_loader = True
        if tag == "a" and "data-youtube" in attrs:
            video = attrs["data-youtube"]
            self.youtube.add(video)
            if not attrs.get("aria-label") or attrs.get("href") != f"https://www.youtube.com/watch?v={video}":
                self.video_errors.append(f"Missing YouTube label or direct link for {video}")
        if tag in ("iframe", "img") and attrs.get("src"):
            host = urlsplit(attrs["src"]).hostname or ""
            if re.search(r"(^|\.)(youtube|youtube-nocookie|ytimg)\.com$", host):
                self.video_errors.append(f"Unexpected initial video request to {host}")
        if tag == "body":
            self.splash = "layout--splash" in attrs.get("class", "").split()
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        for attr in ("href", "src", "poster", "data-src"):
            value = attrs.get(attr)
            if value:
                self.reference(value)
        if tag == "img" and (attrs.get("srcset") or "").startswith("/assets/optimized/"):
            self.responsive_images.add(attrs.get("src"))
            for candidate in attrs["srcset"].split(","):
                self.reference(candidate.strip().split()[0])
        if tag == "nav":
            self.in_menu = attrs.get("id") == "site-nav"
        if tag == "meta" and attrs.get("http-equiv", "").lower() == "refresh":
            self.redirect = attrs.get("content", "invalid")
        if tag != "a" or not attrs.get("href"):
            return
        if "project-resource" in attrs.get("class", "").split():
            self.project_resources.append(attrs["href"])
        target = urlsplit(urljoin(ORIGIN + self.route, attrs["href"]))
        if "permalink" in attrs.get("rel", "").split():
            self.permalink_targets.append(target)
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


# Only these observed Minimal Mistakes transitions are informational.
THEME_JUMPS = {
    "author__name": {(0, 3), (1, 3)},
    "archive__subtitle": {(1, 3)},
    "nav__title": {(1, 4)},
    "page__share-title": {(1, 4), (2, 4)},
}


def audit(pages, pagination):
    errors = []
    info = defaultdict(list)
    warnings = defaultdict(list)
    owners = defaultdict(list)
    alt_images = defaultdict(set)
    for page in pages.values():
        if page.redirect:
            continue
        for field, values in page.metadata.items():
            if field == "title" and (len(values) != 1 or not values[0].strip()):
                errors.append(f"{page.route}: expected one non-empty title")
            elif len(values) > 1:
                warnings[f"multiple {field} tags"].append(page.route)
            elif not values or not all(value.strip() for value in values):
                warnings[f"missing or blank {field}"].append(page.route)
            for value in {" ".join(v.split()).casefold() for v in values if v.strip()}:
                owners[field, value].append(page.route)

        for field in ("og:title", "og:description", "og:url", "og:image", "og:image:alt", "twitter:card"):
            values = page.social.get(field, [])
            if len(values) != 1 or not values[0]:
                warnings[f"missing, blank or duplicate {field}"].append(page.route)
        for value in page.social.get("og:image", []):
            image = urlsplit(value)
            for alt in page.social.get("og:image:alt", []):
                alt_images[alt].add(value)
            if image.hostname and image.hostname not in {"rnext.it", "www.rnext.it"}:
                info["external sharing image"].append(page.route)
            elif not image.path.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".webp")):
                warnings["unexpected sharing image format"].append(page.route)
            if page.environment == "production" and (image.scheme != "https" or not image.hostname):
                warnings["non-HTTPS sharing image"].append(page.route)

        h1_count = sum(level == 1 for level, _, _ in page.headings)
        if h1_count != 1:
            errors.append(f"{page.route}: expected one H1, found {h1_count}")
        previous = editorial = 0
        for level, line, classes in page.headings:
            component = next((name for name in classes if name in THEME_JUMPS), None)
            location = f"{page.route}:{line}"
            # A sidebar or TOC must not hide a skipped level in the article.
            parent = previous if component else editorial
            if component and (previous, level) in THEME_JUMPS[component]:
                info[f"theme .{component}"].append(location)
            elif level > parent + 1:
                start = f"H{parent}" if parent else "start"
                warnings[f"{start} -> H{level}"].append(location)
            if not component:
                editorial = level
            previous = level
        for line in page.missing_alt:
            warnings["img without alt"].append(f"{page.route}:{line}")

    for alt, images in alt_images.items():
        if len(images) > 1:
            warnings[f"same og:image:alt for different images ({alt})"].extend(sorted(images))

    for (field, _), routes in owners.items():
        if len(routes) < 2:
            continue
        if field == "description" and set(routes) <= pagination:
            info["shared pagination description"].extend(routes)
        else:
            warnings[f"duplicate {field}"].append(", ".join(routes))
    return errors, warnings, info


def check_collection_dates(root, pages, errors):
    """Check portfolio dates and gallery order against the sources."""
    rendered = {p.route.removesuffix(".html").rstrip("/"): p
                for p in pages.values() if not p.redirect}
    sitemap = ET.parse(root / "sitemap.xml")
    modified = {urlsplit(entry.findtext("{*}loc")).path.rstrip("/"): entry.findtext("{*}lastmod", "")[:10]
                for entry in sitemap.getroot()}
    count = 0
    for collection in ("_robot", "_project", "_sport"):
        sources = sorted(Path(collection).rglob("*.md"))
        if not sources:
            errors.append(f"No source documents found in {collection}")
        expected = []
        resources = []
        for source in sources:
            header = source.read_text(encoding="utf-8").split("\n---", 1)[0]
            link = re.search(r"^permalink:[ \t]+(\S+)", header, re.M)
            if not link:
                errors.append(f"{source}: missing permalink")
                continue
            route = link[1].strip("'\"").rstrip("/")
            page = rendered.get(route)
            if not page:
                errors.append(f"{source}: missing page at {route}")
                continue
            hidden = re.search(r"^hidden:[ \t]+true[ \t]*(?:#.*)?$", header, re.M | re.I)
            if not hidden:
                expected.append(route + "/")
            if collection == "_project" and not hidden:
                resource = re.search(r"^link:[ \t]+['\"]?([^\s'\"]+)", header, re.M)
                if resource:
                    if not re.match(r"^https?://[^/\s?#]+", resource[1], re.I):
                        errors.append(f"{source}: expected an HTTP or HTTPS project link")
                    else:
                        resources.append(resource[1])
            dates = dict(re.findall(r"^(date|last_modified_at):[ \t]+['\"]?(\d{4}-\d\d-\d\d)\b", header, re.M))
            if "date" not in dates:
                errors.append(f"{source}: missing explicit publication date")
                continue
            count += 1
            if {(value or "")[:10] for value in page.publication_dates} != {dates["date"]}:
                errors.append(f"{route}: publication date mismatch {page.publication_dates}")
            if modified.get(route) != dates.get("last_modified_at", dates["date"]):
                errors.append(f"{route}: sitemap lastmod mismatch")
        if collection != "_sport":
            expected.reverse()
        gallery = rendered.get("/" + collection[1:])
        if not gallery or gallery.posts != expected:
            errors.append(f"{collection}: unexpected gallery order or missing links")
        if collection == "_project" and gallery and gallery.project_resources != resources[::-1]:
            errors.append("Unexpected or missing project resource links")
    print(f"Checked {count} collection dates and gallery order.")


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
        errors.extend(f"{name}: {error}" for error in page.video_errors)
        # The theme has one preload and a fallback for browsers without JS.
        if not page.redirect and page.icon_styles != ["/assets/icons.css"] * 2:
            errors.append(f"{name}: unexpected icon stylesheets {page.icon_styles}")
        if page.youtube and ("/assets/js/youtube.js", "") not in page.references:
            errors.append(f"{name}: missing YouTube activation script")
        for video in page.youtube:
            poster = f"assets/video/yt-{video}.webp"
            if poster in files and ("/" + poster, "") not in page.references:
                errors.append(f"{name}: missing local poster for {video}")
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

    if (root / "assets/optimized").is_dir():
        images = json.loads(Path("_data/images.json").read_text())
        for route, original, prefix in [
            ("sport/index.html", "/assets/sport/intro.jpg", "url('"),
            ("project/index.html", "/assets/project/AGXxavierAdapters/XavierComplete.gif", '<img src="'),
        ]:
            display = f"/assets/optimized/{images[original]}.webp"
            if prefix + display not in (root / route).read_text() or not (root / display[1:]).is_file():
                errors.append(f"{route}: missing optimized image for {original}")
        for route in ("sport/index.html", "robot/arvi.html"):
            if 'srcset="/assets/optimized/' not in (root / route).read_text():
                errors.append(f"{route}: expected responsive thumbnails")
        # Exercise gallery cases where the link cannot identify the display image.
        bottom = images["/assets/review/NVIDIA-jetson-AGX-xavier/Bottom.png"]
        if not any(f"/assets/optimized/{bottom}-400.webp" in page.responsive_images
                   for page in pages.values()):
            errors.append("Expected responsive previews in the unlinked Xavier gallery")
        poster = images["/assets/posts/GTCEU2016/Panther-poster-preview.jpg"]
        preview = f"/assets/optimized/{poster}.webp"
        link = "/assets/posts/GTCEU2016/Panther-poster.jpg"
        if not any((preview, "") in page.references and (link, "") in page.references
                   for page in pages.values()):
            errors.append("Expected the large Panther preview and original poster link")
        article = root / "review/nvidia-jetson-xavier-nx/index.html"
        if '<img src="/assets/review/NVIDIA-jetson-xavier-nx/XavierNX_cloud_native.gif"' not in article.read_text():
            errors.append("Expected original GIF in Xavier NX article")

    home = read("/")
    if home.lang != "en":
        errors.append("Expected English as the default homepage language")
    for route in ("/tech/che-nome-dare-robot/", "/interview/Interview-ItalianEmbedded/"):
        italian = read(route)
        if (italian.lang, italian.og_locale) != ("it", "it_IT"):
            errors.append(f"{route}: expected Italian HTML and Open Graph language")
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
    for slug in ("NVIDIA-Office-Hours-apriltag", "NVIDIA-Office-Hours-prebuild-package"):
        destination = f"/interview/{slug}/"
        read(destination)
        read(f"/interview/{slug}-copy/", redirect_to=destination)
    if home.posts != archived[:3] or "/posts/" not in home.links:
        errors.append("Expected the three latest posts and the full archive link on the splash")
    if not archived or len(archived) != len(set(archived)):
        errors.append("Empty or duplicate Posts archive")

    # The related grid uses the theme's permalink for each suggested post.
    article_urls = set(archived)
    groups = set()
    without_matches = 0
    for route in archived:
        targets = read(route).permalink_targets
        if any(t.scheme != "https" or t.netloc != "rnext.it" for t in targets):
            errors.append(f"{route}: external related permalink")
        suggestions = [t.path for t in targets]
        if not suggestions:
            without_matches += 1
            continue
        if len(suggestions) > 4 or len(set(suggestions)) != len(suggestions):
            errors.append(f"{route}: too many or duplicate related posts")
        if route in suggestions or not set(suggestions) <= article_urls:
            errors.append(f"{route}: invalid related posts {suggestions}")
        groups.add(tuple(suggestions))
    print(f"Related reading: {len(groups)} distinct groups, {without_matches} without suggestions "
          f"across {len(archived)} posts")
    if not groups:
        errors.append("No related posts found in the archive")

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
    print(f"Sharing previews: {sum(not p.redirect for p in pages.values())} non-redirect pages.")
    check_collection_dates(root, pages, errors)
    failures, warnings, info = audit(pages, set(routes[1:]))
    errors.extend(failures)
    for issue, findings in sorted(info.items()):
        print(f"Info: {issue} ({len(findings)}), e.g. {findings[0]}")
    for issue, findings in sorted(warnings.items()):
        print(f"Warning: {issue} ({len(findings)}): " + "; ".join(findings))
    return errors


if __name__ == "__main__":
    errors = check(Path(sys.argv[1] if len(sys.argv) > 1 else "_site"))
    if errors:
        sys.exit("\n".join(errors))
    print("Verified splash, primary menu, development exclusions, routes, archive buttons, pagination and Lunr.")
