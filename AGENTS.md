# Working on rnext.it

These instructions apply throughout the repository.

## Resuming work

- Check [open technical issues](https://github.com/rbonghi/rbonghi.github.io/issues), active pull requests and recent merges. Follow the user's current scope. Record verification and remaining work in the relevant issue.
- Keep public changes limited to technical decisions and approved content. Do not include private plans, analytics exports or unpublished drafts in branches, issues or PRs.

## General engineering rules

- Start from the user's latest goal. For a question or review, explain findings without changing files. For an implementation, make the smallest complete change.
- Before removing or replacing anything, trace its purpose and consumers. Preserve user edits, existing commands, public URLs, SEO metadata and integrations unless the requested change requires otherwise.
- Solve the underlying problem with the least ongoing cost. First check whether keeping the existing design or reverting part of the PR meets the goal. Compare correctness, runtime and build cost, complexity and maintenance before adding code.
- If a change requires further changes to preserve existing behavior, stop before implementing them. Compare against the PR base and verify that the original change is necessary for the user’s goal. If it is not, drop it rather than adding compensating fixes.
- Avoid repetitive files, exceptions and compatibility workarounds. Prefer a single source of truth. Before committing, justify any remaining repetition against the simpler alternative; passing tests alone are not a justification.
- Prefer native platform features. Add a dependency, workflow, abstraction or version pin only for a demonstrated need. Explain the trade-off.
- Resolve routine technical issues independently. Ask before changing product behavior or architecture when the user has not made that decision. Do not merge or deploy without explicit approval.
- When requirements change, revisit the whole PR. Remove obsolete work introduced by the PR, not unrelated existing features. Update affected configuration, documentation, tests and PR description together.
- Review the final diff against the PR base, not just the previous commit. For each changed file, explain why it is still needed. Check for broken links, duplicate outputs and unintended behavior changes.
- Report what changed, what was actually tested and what remains unverified. Distinguish syntax checks, simulated tests, real builds and browser checks.

## Site conventions

- Prefer existing theme includes and Liquid macros over raw HTML. Never bypass an existing template abstraction for a local optimization without evaluating a reusable, theme-compatible solution first.
- Keep GitHub Pages' native Jekyll publishing model and Minimal Mistakes. PR checks must not deploy. Keep development files, including AGENTS.md, out of the generated site.
- Preserve the splash as the only homepage at `/`. Keep **Posts** pointing to `/posts/` with the existing year, category and tag navigation. Do not add a competing menu item or duplicate archive buttons.
- Treat pagination as a separate decision from menu visibility. Before changing it, check the template, generated routes, inbound links, redirects, Lunr results and tests. Keep published pagination URLs in place by default. Do not move them and add per-page redirects to compensate.
- Keep Lunr search local. Check static pages and avoid duplicate search results. The external jetson_stats documentation is not built here; preserve the original Install link unless asked to change it.
- Support local Ruby, Docker Compose and Codespaces. Preserve `bundle exec rake serve` and document any environment-specific differences in README.md. Keep forwarded ports private.

## Editorial style

- Keep Raffaello's voice personal and professional. Write in the first person about what he built, tried or learned. Use concrete details from the source instead of marketing phrases or invented anecdotes.
- Use plain punctuation in new copy. Avoid long dashes and curly quotes. Keep natural emoji, language accents, technical names, code, URLs and direct quotations intact.

## Review accuracy

- Check internal links against Jekyll's generated routes. A dated file in `_posts/` can serve a URL with no matching source directory. With this site's `/:categories/:title/` pattern, posts in `Events` and `Publications` can generate URLs such as `/events/localization-with-vslam/` and `/publications/robot-minisumo/`. The archive URLs `/events/` and `/publications/` come from explicit permalinks in `_pages/events.md` and `_pages/pubblications.md`, respectively. Check explicit permalinks, slugs, collection settings and redirects before suggesting a URL change.
- Do not report a 404 based only on source filenames or category capitalization. Cite the exact failing href and evidence from the PR build or the relevant routing rules. The Pages check runs `scripts/check_site.py` on both builds to validate local targets and fragments. The live sitemap can corroborate existing routes but cannot verify unpublished changes.

- Trace Liquid includes through local overrides and the upstream Minimal Mistakes theme. A missing local copy does not mean the include is missing.
- For SEO or accessibility findings, check the generated HTML and relevant test assertions for the current commit. Cite the affected route and expected versus observed behavior.
- If the output or upstream implementation cannot be verified, label the concern as unverified. A passing build alone does not disprove an issue outside test coverage.

## Verification

Run the checks relevant to the change from the repository root. For site or build changes, use full builds, not incremental output:

```sh
bundle install
JEKYLL_ENV=production bundle exec jekyll build --safe
python3 scripts/check_site.py _site
JEKYLL_ENV=preview bundle exec jekyll build --safe --config _config.yml,_config.dev.yml
python3 scripts/check_site.py _site
```

If local dependencies are unavailable, check the PR workflow for the exact commit. Do not claim success from a previous run. For UI changes, also test the affected pages at desktop and mobile widths when possible. A passing build does not verify video playback, external destinations or LiveReload.
