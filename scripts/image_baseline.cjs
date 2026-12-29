// Run from the repository root after a full build. Requires Chrome and playwright-core.
// Serve _site on 127.0.0.1:4000. Only local image payloads count, not third parties.
const { chromium } = require('playwright-core');
const { existsSync } = require('node:fs');

const origin = 'http://127.0.0.1:4000';
const routes = ['/', '/posts/', '/project/', '/robot/', '/sport/',
  '/review/nvidia-jetson-nano-first-boot/', '/robot/panther', '/robot/arvi',
  '/project/h-bridge/', '/robot/explorer'];

async function measure(browser, route, width, height, scale) {
  const page = await browser.newPage({
    viewport: { width, height }, deviceScaleFactor: scale, isMobile: scale > 1
  });
  try {
    await page.route('**/*', req => {
      const url = new URL(req.request().url());
      if (url.origin === origin) return req.continue();
      if (url.origin === 'https://rnext.it' && url.pathname.startsWith('/assets/')) {
        return req.fulfill({ path: '_site' + url.pathname, headers: { 'Timing-Allow-Origin': '*' } }).catch(() => req.abort());
      }
      return req.abort();
    });
    const path = existsSync('_site' + route + '.html') ? route + '.html' : route;
    const response = await page.goto(origin + path, { waitUntil: 'networkidle' });
    if (!response.ok()) throw new Error(route + ': ' + response.status());
    const snapshot = () => page.evaluate(() => {
      const images = performance.getEntriesByType('resource')
        .filter(r => [location.origin, 'https://rnext.it'].includes(new URL(r.name).origin))
        .filter(r => /\.(avif|gif|jpe?g|png|svg|webp)(\?|$)/i.test(r.name))
        .map(r => [new URL(r.name).pathname, r.encodedBodySize])
        .sort((a, b) => b[1] - a[1]);
      return { count: images.length, bytes: images.reduce((n, i) => n + i[1], 0),
        top: images.slice(0, 4), broken: [...document.images].filter(i => i.complete && !i.naturalWidth && i.src.startsWith(location.origin)).length };
    });
    const initial = await snapshot();
    await page.evaluate(async () => {
      for (let y = 0; y < document.body.scrollHeight; y += innerHeight) {
        scrollTo({ top: y, behavior: 'instant' });
        await new Promise(resolve => requestAnimationFrame(resolve));
      }
    });
    await page.evaluate(() => Promise.allSettled([...document.images]
      .filter(i => i.getClientRects().length && i.src).map(i => i.decode())));
    console.log('IMAGES', JSON.stringify({ route, width, initial, full: await snapshot() }));
  } finally {
    await page.close();
  }
}

(async () => {
  const browser = await chromium.launch({ channel: 'chrome' });
  try {
    console.log('Chrome', browser.version());
    for (const route of routes) {
      for (const viewport of [[390, 844, 3], [1440, 900, 1]]) {
        await measure(browser, route, ...viewport);
      }
    }
  } finally {
    await browser.close();
  }
})();
