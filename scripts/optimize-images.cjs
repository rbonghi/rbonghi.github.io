// Only replace GIFs in Minimal Mistakes archive thumbnails, never in the article.
const fs = require('node:fs/promises');
const sharp = require('sharp');

async function posters() {
  const generated = new Set();
  for (const file of await fs.readdir('.', { recursive: true })) {
    if (!file.endsWith('.html')) continue;
    const html = await fs.readFile(file, 'utf8');
    const teaser = /<div class="archive__item-teaser">\s*<img src="(\/assets\/[^"]+\.gif)"/gi;
    const updated = html.replace(teaser, (tag, src) => {
      if (src.includes('..') || src.includes('\\')) throw Error('Invalid teaser path');
      generated.add(src);
      return tag.replace(src, src + '.poster.webp');
    });
    if (html !== updated) await fs.writeFile(file, updated);
  }
  for (const src of generated) {
    await sharp('.' + src, { pages: 1 })
      .resize({ width: 800, withoutEnlargement: true })
      .webp().toFile('.' + src + '.poster.webp');
    console.log('Generated poster:', src);
  }
}

process.chdir('_optimized');
posters().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
