# rnext.it - [![CC BY-NC-ND 4.0][cc-by-nc-nd-image]][cc-by-nc-nd]

My personal website

To open the website go to [https://rnext.it/](https://rnext.it/)

## Local preview

With Docker Compose v2, run `docker compose up` and open <http://localhost:4000>.
Alternatively, use Ruby from `.ruby-version` and Bundler:

```sh
bundle install
JEKYLL_ENV=preview bundle exec jekyll serve --config _config.yml,_config.dev.yml
```

Restart Jekyll after configuration changes. The preview environment keeps
search results on the browser's origin instead of the server's bind address.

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

**Posts** opens the yearly archive at `/posts/`, with category and tag views.
The separate paginated listing is at `/blog/`, not in the main menu.
The original relative Install link targets `jetson_stats`; the documentation
is hosted separately and isn't built by this repository.

The PR workflow checks production and preview builds without deploying.
To run the same route checks after a local build: `python3 scripts/check_site.py _site`.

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
