// Build display copies from the Git index. Never write into source directories.
const fs = require('node:fs');
const { execFileSync } = require('node:child_process');
const sharp = require('sharp');

const dir = 'assets/optimized';
const manifest = '_data/images.json';
const previous = fs.existsSync(manifest) ? JSON.parse(fs.readFileSync(manifest)) : {};
const images = {};
const keep = new Set();

// Only make extra sizes for images declared in grids and galleries.
async function thumbnails() {
  const paths = new Set();
  const sources = execFileSync('git', ['ls-files', '-z', '*.md', '*.html', '_config.yml'], { encoding: 'utf8' });
  for (const file of sources.split('\0').filter(Boolean)) {
    const text = fs.readFileSync(file, 'utf8');
    for (const match of text.matchAll(/^\s*(?:-\s+)?(?:teaser|image_path):\s*["']?\/?(assets\/[^"'\r\n]+?\.(?:png|jpe?g))["']?\s*(?:#.*)?$/gim)) {
      paths.add('/' + match[1]);
    }
  }
  const sizes = {};
  for (const path of paths) {
    if (!images[path]) continue;
    const id = images[path].replace(/^-/, '');
    if (id in sizes) continue;
    const fallback = images[path].startsWith('-') ? '.' + path : dir + '/' + id + '.webp';
    const bytes = fs.statSync(fallback).size;
    if (bytes < 100000) continue;
    const small = dir + '/' + id + '-400.webp';
    const large = dir + '/' + id + '-800.webp';
    const cached = previous.thumbnails?.[id];
    if (cached === false) {
      sizes[id] = false;
      continue;
    }
    if (cached && fs.existsSync(small) && (!cached.large || fs.existsSync(large))) {
      sizes[id] = cached;
    } else {
      const source = sharp('.' + path).autoOrient();
      const meta = await source.metadata();
      const width = meta.autoOrient.width;
      const limit = bytes * 0.9;
      sizes[id] = false;
      if (width <= 400) continue;
      const resize = w => source.clone().resize({ width: w }).webp({ quality: 85 }).toBuffer({ resolveWithObject: true });
      const thumb = await resize(400);
      if (thumb.data.length >= limit) continue;
      fs.writeFileSync(small, thumb.data);
      sizes[id] = { height: thumb.info.height, large: false };
      if (width > 800) {
        const retina = await resize(800);
        if (retina.data.length < limit) {
          fs.writeFileSync(large, retina.data);
          sizes[id].large = true;
        }
      }
      if (!sizes[id].large) sizes[id].fallbackWidth = (await sharp(fallback).metadata()).autoOrient.width;
    }
    keep.add(small);
    if (sizes[id].large) keep.add(large);
  }
  return sizes;
}

async function build() {
  fs.mkdirSync(dir, { recursive: true });
  execFileSync('git', ['diff', '--quiet', '--', 'assets', ':(exclude)assets/optimized']);
  const entries = execFileSync('git', ['ls-files', '-sz', 'assets'], { encoding: 'utf8' });
  let encoded = 0;
  for (const entry of entries.split('\0')) {
    const match = entry.match(/^100(?:644|755) ([a-f0-9]+) 0\t(assets\/(?!optimized\/|images\/favicon\/).+\.(jpe?g|png|gif))$/i);
    if (!match) continue;
    const [, id, path, ext] = match;
    const key = '/' + path;
    const file = dir + '/' + id + '.webp';
    if (previous[key] === '-' + id) {
      images[key] = previous[key];
      continue;
    }
    if (!keep.has(file) && !(previous[key] === id && fs.existsSync(file))) {
      const input = fs.readFileSync(path);
      const gif = ext.toLowerCase() === 'gif';
      const png = ext.toLowerCase() === 'png';
      const source = sharp(input);
      const meta = await source.metadata();
      if (!gif && meta.pages > 1) continue;
      source.autoOrient();
      if (!png) source.resize({ width: gif ? 800 : 1920, withoutEnlargement: true });
      const output = await source.webp(png ? { lossless: true } : { quality: 85 }).toBuffer();
      encoded++;
      if (output.length >= input.length * 0.9) {
        images[key] = '-' + id;
        continue;
      }
      fs.writeFileSync(file, output);
    }
    keep.add(file);
    images[key] = id;
  }
  images.thumbnails = await thumbnails();
  for (const name of fs.readdirSync(dir)) {
    const file = dir + '/' + name;
    if (/^[a-f0-9]{40}(?:-400|-800)?\.webp$/.test(name) && !keep.has(file)) fs.unlinkSync(file);
  }
  fs.writeFileSync(manifest, JSON.stringify(images, null, 2) + '\n');
  console.log(encoded, 'main images encoded,', keep.size, 'unique smaller copies');
}

build().catch(error => { console.error(error); process.exitCode = 1; });
