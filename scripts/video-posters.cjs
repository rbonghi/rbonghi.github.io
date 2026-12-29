// Populate missing local posters from the output of a full Jekyll build.
const fs = require('node:fs');
const sharp = require('sharp');

async function cachePosters() {
  const ids = new Set();
  for (const path of fs.readdirSync('_site', { recursive: true })) {
    if (!path.endsWith('.html')) continue;
    const html = fs.readFileSync('_site/' + path, 'utf8');
    for (const match of html.matchAll(/data-youtube="([\w-]{11})"/g)) ids.add(match[1]);
  }
  fs.mkdirSync('assets/video', { recursive: true });
  for (const id of ids) {
    const file = 'assets/video/yt-' + id + '.webp';
    if (fs.existsSync(file)) continue;
    const response = await fetch('https://i.ytimg.com/vi/' + id + '/hqdefault.jpg',
      { signal: AbortSignal.timeout(15000) });
    if (response.status === 404) {
      console.warn('Using the text link for', id);
      continue;
    }
    if (!response.ok) throw Error(id + ': HTTP ' + response.status);
    const poster = await sharp(Buffer.from(await response.arrayBuffer())).webp({ quality: 85 }).toBuffer();
    fs.writeFileSync(file, poster);
    console.log('Saved', file);
  }
}
cachePosters().catch(error => { console.error(error); process.exitCode = 1; });
