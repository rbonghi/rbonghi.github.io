# rnext.it - [![CC BY-NC-ND 4.0][cc-by-nc-nd-image]][cc-by-nc-nd]

My personal website

To open the website go to [https://rnext.it/](https://rnext.it/)

## Local preview

Use Ruby 3.3.x to match CI and Codespaces. Install the dependencies with
`bundle install`. To rebuild changed files and refresh the browser automatically:

```sh
bundle exec rake serve
```

This runs the existing `rake serve` task with the project's gems. It is equivalent to:

```sh
bundle exec jekyll serve --config _config.yml,_config.dev.yml --incremental --livereload
```

Open <http://localhost:4000>. Restart Jekyll after configuration changes.
For a full rebuild, stop the server and run:

```sh
JEKYLL_ENV=preview bundle exec jekyll serve --config _config.yml,_config.dev.yml
```

## Related reading

A post can put up to four internal post URLs first in its front matter:

```yaml
related_urls:
  - /review/e-con-systems-e-cam31_tx2/
  - /interview/Interview-TheConstruct/
```

Use the published paths, including case and trailing slashes. The grid skips
missing, hidden, duplicate and self links. Leave out `related_urls` for fully
automatic selection, or set `related: false` to hide the section.

The `page__related.html` override learns terms from visible titles at build
time. Each word counts once per title. Words must have at least four characters
(or three ending in a digit, like TX2). Numbers alone do not count.
A word shared by at most 10% of visible posts scores the number of visible
posts divided by its frequency, capped at 30. A shared tag scores 12 up to
10% and 8 up to 20%. Both cutoffs allow at least two posts. One or more
shared categories add one point only after a topic matches. Newer posts
win ties. The grid disappears if there are no matches. Use a full rebuild
to refresh older posts after changing titles or tags.

## Icons in pull requests

Use the theme's existing icon classes, for example `fab fa-x-twitter`.
The PR check collects icons from rendered HTML and the theme's JavaScript,
including copy buttons. It generates `assets/icons.css` with local SVG masks
and checks that the preview uses the same icons. The layout replaces the
theme's Font Awesome URL in both its preload and its no-script fallback.
Normal builds use the checked-in CSS without installing icon tools.

Wait for the generated assets commit on same-repository PRs. For a fork,
run these commands after a full production build, then rebuild and check:

```sh
tools_dir=$(mktemp -d)
npm install --prefix "$tools_dir" --ignore-scripts --no-audit --no-fund @fortawesome/fontawesome-free@7.3.1
python3 scripts/icons.py _site "$tools_dir/node_modules/@fortawesome/fontawesome-free" --write
git add assets/icons.css
```

[Font Awesome Free](https://fontawesome.com/) icons by Fonticons, Inc.
are adapted as CSS masks under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
When upgrading the theme, check its stylesheet URL and dynamic icons again.

## YouTube videos

Use the usual video include or header. The page shows a local poster when
available. Activating the link loads the YouTube privacy-enhanced player.
The link opens YouTube directly when JavaScript is unavailable. A missing
poster leaves the link usable. Set the include's `title` for a specific label.

To cache new posters after a full build, run these commands from the site
root with Node 22.12+ and npm. The script reads generated pages, downloads
only missing thumbnails and leaves existing files alone.

```sh
tools_dir=$(mktemp -d)
npm install --prefix "$tools_dir" --ignore-scripts --no-audit --no-fund sharp@0.35.6
NODE_PATH="$tools_dir/node_modules" node scripts/video-posters.cjs
git add assets/video
```

Rebuild after adding files. Only fetching posters needs Node and network
access to YouTube. Pages serves the committed WebP files.

## Docker Compose

Run `docker compose up` and open <http://localhost:4000>. The container uses
host networking and runs `rake serve` with incremental builds and LiveReload.
Restart the container after changing `_config.yml` or `_config.dev.yml`.

## Preview a pull request in Codespaces

1. Create a codespace for the PR branch, or open an existing one on that branch.
2. In an existing codespace, stop Jekyll and run `git pull --ff-only`.
3. In the terminal, run:

   ```sh
   bundle install
   JEKYLL_ENV=preview bundle exec jekyll serve --host 0.0.0.0 --config _config.yml,_config.dev.yml
   ```

4. In **Ports**, open private port **4000** in the browser. Do not browse to
   `0.0.0.0`. Stop the codespace at <https://github.com/codespaces> when done.

### Faster edits in Codespaces

- **Browser or iPad:** optionally append `--incremental` to the serve command
  above. Refresh the tab after Jekyll finishes rebuilding. Jekyll 3's LiveReload
  script uses HTTP on the same hostname at port 35729, not the separate HTTPS
  hostname Codespaces assigns to that port.
- **VS Code desktop:** forward private ports 4000 and 35729 to the same local
  port numbers. Run `bundle exec rake serve` in the codespace and open
  <http://localhost:4000> locally instead of the forwarded HTTPS URL.

Incremental builds can miss changes to lists derived from other documents.
After adding, deleting or renaming posts, or before checking archives,
pagination and Lunr, stop the server and restart without `--incremental`.
The PR workflow always uses full builds.

**Posts** opens the yearly archive at `/posts/`, with category and tag views.
The splash shows the three latest posts. `/page2/` onwards keeps the original
five-post pagination. `/blog/` redirects to `/posts/` as before.
The original relative Install link targets `jetson_stats`; the documentation
is hosted separately and isn't built by this repository.

The PR workflow builds both configurations without deploying. It checks generated
files, not a running Codespace. The theme follows upstream as on the original site.
To run the same route checks after a local build: `python3 scripts/check_site.py _site`.

For non-redirect HTML pages, the audit reports three levels:

- **Error** (fails the build): not exactly one non-empty title or not exactly one H1.
- **Warning**: duplicate page titles, missing, blank, multiple or duplicate meta
  descriptions, skipped heading levels and images missing the alt attribute.
  An explicit `alt=""` is allowed for decorative images.
- **Info**: known Minimal Mistakes heading jumps grouped by component, and
  descriptions shared only by generated pagination pages. Unexpected jumps
  remain warnings. Line numbers refer to generated HTML.

## Sharing previews

Set `header.og_image_alt` in the page language when adding an image.
Minimal Mistakes selects the first available header field in this order:
`og_image`, `overlay_image`, `image`, `teaser`. Use `og_image` to override the
social preview without changing the visible page. Pages without a picture
use the site portrait and name. The theme also inherits the site name as
alt text if a custom picture has no description.

The audit checks Open Graph title, description, URL, image and alt text,
plus the X Cards type (`twitter:card`). It warns about missing, blank or repeated tags,
alt text shared by different images and non-HTTPS production images.
Missing local image files fail the build. Check external images manually.

## Images in pull requests

Add originals under `assets/` and use the normal Markdown, figure, gallery
and header fields. Keep links to full-size files. With a branch in this
repository targeting master, wait for the Pages check and the image commit
before merging. Pull the bot commit before making more edits. GitHub Pages
still builds the branch with Jekyll. No Node installation is needed to read
the checked-in copies, serve the site or publish it.

The PR builds use `scripts/optimize-images.cjs` to prepare display copies.
Only the separate save job can write, and only to the same PR branch.
If the base has changed the image inputs, update the branch first.
For a fork, generate and commit the files locally. With Node 22.12+ from
the repository root, stage the originals first, then run:

```sh
tools_dir=$(mktemp -d)
npm install --prefix "$tools_dir" --ignore-scripts --no-audit --no-fund sharp@0.35.6
NODE_PATH="$tools_dir/node_modules" node scripts/optimize-images.cjs
git add _data/images.json assets/optimized
```

The generated index maps each source to its Git blob ID. A leading minus
means the copy saved less than 10% and the original stays in use. Identical
sources share one file. Delete the index before a full re-encode after
changing quality settings. Reserve `assets/optimized/` for generated files.

The default layout selects WebP for local image sources and hero backgrounds.
For JPEG and PNG grid teasers and gallery images, the generator checks
`teaser` and `image_path` fields in Markdown, HTML and the site configuration.
When the display file is at least 100 kB, it tries 400 and 800 pixel previews
and keeps only copies saving at least 10%. The browser selects a size based on
the rendered width and screen density.

The local Minimal Mistakes gallery include uses the same image source helper
as grid teasers. A gallery with two or more images can use previews with or
without links. Single images keep their large display copy. Each original
`url` remains the link target, even when it differs from `image_path`.
Existing named galleries, layout overrides and captions work as before.

JPEG copies are at most 1920 pixels wide. Full-size PNG copies use lossless encoding.
Only grid teasers use still GIF posters. Article animations, external URLs,
social metadata and links to originals keep their existing paths.
Review gallery thumbnails, small text and diagrams in the preview.

# Theme reference

Allowed plugins https://pages.github.com/versions/

* https://mmistakes.github.io/minimal-mistakes/
* https://github.com/mmistakes/mm-github-pages-starter
* https://ptc-it.de/enabling-cookie-consent-with-jekyll-minimal-mistakes/
* https://ptc-it.de/add-favicon-to-mm-jekyll-site/
* https://www.aleksandrhovhannisyan.com/blog/how-to-add-a-copy-to-clipboard-button-to-your-jekyll-blog/
* Make a table from csv file https://jekyllrb.com/tutorials/csv-to-table/
* https://github.com/jekyll/jekyll-redirect-from
* https://github.com/ayastreb/jekyll-maps
  * https://www.maps.ie/coordinates.html
  * https://www.barattalo.it/convert-address-lat-long

# Other
* https://emojipedia.org/
* https://realfavicongenerator.net/
* https://docs.github.com/en/free-pro-team@latest/github/managing-files-in-a-repository/3d-file-viewer

# Website license

This website is under license [Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International][cc-by-nc-nd].

[cc-by-nc-nd]: https://creativecommons.org/licenses/by-nc-nd/4.0/
[cc-by-nc-nd-image]: https://i.creativecommons.org/l/by-nc-nd/4.0/80x15.png
