#!/usr/bin/env bash
# Run after a full production build from the repository root.
set -euo pipefail
test -f _site/index.html
mkdir _optimized
cp -R _site/. _optimized/
tools_dir=$(mktemp -d)
npm install --prefix "$tools_dir" --ignore-scripts --no-audit --no-fund \
  @divriots/jampack@0.35.0 sharp@0.35.5
NODE_PATH="$tools_dir/node_modules" node scripts/optimize-images.cjs
"$tools_dir/node_modules/.bin/jampack" _optimized --exclude '**/*.{js,css,svg}'

# Preserve search data, scripts, styles, animations and the sitemap byte for byte.
while IFS= read -r -d '' file; do
  cmp "$file" "_optimized/${file#_site/}"
done < <(find _site -type f \( -name '*.js' -o -name '*.css' -o -name '*.svg' -o -iname '*.gif' -o -name sitemap.xml \) -print0)
python3 scripts/check_site.py _optimized
