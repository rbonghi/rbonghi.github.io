# rnext.it - [![CC BY-NC-ND 4.0][cc-by-nc-nd-image]][cc-by-nc-nd]

My personal website

To open the website go to [https://rnext.it/](https://rnext.it/)

# Run locally

If you have **docker** and **docker-compose** you can use only this command

```
docker compose up
```

Open <http://localhost:4000>. Restart the container after changing
`_config.yml` or `_config.dev.yml`.

# Install ruby and run on your host

If you want install all environment on your desktop you need to install **ruby**:

https://gorails.com/setup/ubuntu/20.04#ruby-rbenv
* Using rbenv
* Install the Ruby version in `.ruby-version`, matching the [GitHub Pages dependency list](https://pages.github.com/versions/) used for this setup.

When is done, please run:

```
bundle
```

to run on your local machine, please execute:

```
bundle exec jekyll serve --config _config.yml,_config.dev.yml
```

## Preview a pull request on iPad

1. In Safari, open the pull request on GitHub and select **Code → Codespaces → +**.
2. Wait for the container setup and `bundle install` to finish. In the Codespace terminal, run:

   ```sh
   bundle exec jekyll serve --host 0.0.0.0 --config _config.yml,_config.dev.yml
   ```

3. In **Ports**, find port **4000** and select **Open in Browser**. Keep the port private.
4. Stop the Codespace at <https://github.com/codespaces> when finished.

The preview does not publish to rnext.it. The PR workflow builds and checks
the site without deploying it. The standalone `/jetson_stats/` documentation
is a separate public site and is not served by this preview.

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
