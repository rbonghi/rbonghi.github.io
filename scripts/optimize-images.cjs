// Build display copies from the Git index. Never write into source directories.
const fs = require('node:fs');
const { execFileSync } = require('node:child_process');
const sharp = require('sharp');

const dir = 'assets/optimized';
const manifest = '_data/images.json';
const previous = fs.existsSync(manifest) ? JSON.parse(fs.readFileSync(manifest)) : {};
const images = {};
const keep = new Set();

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
  for (const name of fs.readdirSync(dir)) {
    const file = dir + '/' + name;
    if (/^[a-f0-9]{40}\.webp$/.test(name) && !keep.has(file)) fs.unlinkSync(file);
  }
  fs.writeFileSync(manifest, JSON.stringify(images, null, 2) + '\n');
  console.log(encoded, 'encoded,', keep.size, 'unique smaller copies');
}

build().catch(error => { console.error(error); process.exitCode = 1; });
