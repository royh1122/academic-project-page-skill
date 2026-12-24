#!/usr/bin/env node
// Renders the link-preview image (Open Graph / Twitter card) for a served project page: the title, the status line
// and the teaser (or the largest figure, or the title alone), in the page's own fonts and theme colours, at
// 1200 x 630. Writes <site>/static/images/social.png and prints the absolute image URL when the page's address can
// be inferred (the site's CNAME file, else the git remote). Needs Node 22+ and Chrome, like audit.mjs.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { launch } from './lib/chrome.mjs';

const usage = `Usage: node social_image.mjs <url> <site>

  <url>   The served page, e.g. http://127.0.0.1:8000/my-repo/ (start it with preview_server.py)
  <site>  The folder that holds the page's index.html; the image goes to <site>/static/images/social.png`;

const [url, siteArg] = process.argv.slice(2).filter(arg => !arg.startsWith('--'));
if (!url || !siteArg || process.argv.includes('--help')) { console.log(usage); process.exit(url ? 0 : 2); }
const site = resolve(siteArg);
const out = join(site, 'static', 'images', 'social.png');
mkdirSync(join(site, 'static', 'images'), { recursive: true });

// The page's public address: a CNAME file names a custom domain; a GitHub remote gives <user>.github.io/<repo>/.
function pageAddress() {
  const cname = join(site, 'CNAME');
  if (existsSync(cname)) {
    const domain = readFileSync(cname, 'utf8').trim().split(/\s+/)[0];
    if (domain) return { address: `https://${domain.replace(/^https?:\/\//, '').replace(/\/$/, '')}/`, source: 'the CNAME file' };
  }
  try {
    const remote = execFileSync('git', ['-C', site, 'remote', 'get-url', 'origin'], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
    const match = remote.match(/github\.com[/:]([^/]+)\/([^/]+?)(?:\.git)?\/?$/i);
    if (match) {
      const [, user, repo] = match;
      const root = `https://${user.toLowerCase()}.github.io/`;
      return { address: repo.toLowerCase() === `${user.toLowerCase()}.github.io` ? root : `${root}${repo}/`, source: `the git remote (${remote})` };
    }
  } catch {}
  return null;
}

const { page, close } = await launch({ profileRoot: resolve('.page-audit') });
let used;
try {
  await page.setViewportSize({ width: 1200, height: 630 });
  await page.goto(url);
  used = await page.evaluate(async () => {
    const text = el => (el?.textContent || '').trim().replace(/\s+/g, ' ');
    const title = text(document.querySelector('h1'));
    const status = [text(document.querySelector('.publication-venue')), text(document.querySelector('.publication-awards'))]
      .filter(Boolean).join(' · ');
    const css = getComputedStyle(document.documentElement);
    const token = (name, fallback) => css.getPropertyValue(name).trim() || fallback;
    const theme = {
      background: token('--background-primary', '#ffffff'), text: token('--text-primary', '#1e293b'),
      muted: token('--text-secondary', '#475569'), accent: token('--gradient-accent', token('--primary-color', '#2563eb')),
      pill: token('--background-accent', '#f1f5f9'), font: getComputedStyle(document.body).fontFamily,
    };

    // Lazy images below the fold have no size yet: load them all before choosing.
    for (const img of document.images) img.loading = 'eager';
    await Promise.race([Promise.all([...document.images].map(img => img.decode().catch(() => {}))), new Promise(r => setTimeout(r, 15000))]);

    // The visual: the teaser's image or video, else the largest figure in the page, else none.
    const shown = el => el.checkVisibility() && !el.closest('[data-cloned], [inert], dialog');
    const area = img => img.naturalWidth * img.naturalHeight;
    const teaser = [...document.querySelectorAll('.teaser img, .teaser video, .hero.teaser img, .hero.teaser video')].find(shown);
    const figure = [...document.querySelectorAll('main img')].filter(img => shown(img) && img.naturalWidth >= 400)
      .sort((a, b) => area(b) - area(a))[0];
    let source = null, label = 'title only', ratio = 0;
    const media = teaser || figure;
    if (media?.tagName === 'IMG') {
      await media.decode().catch(() => {});
      source = media.currentSrc || media.src; ratio = media.naturalWidth / media.naturalHeight;
    } else if (media?.tagName === 'VIDEO') {
      if (media.poster) {
        source = media.poster;
        const probe = new Image(); probe.src = source; await probe.decode().catch(() => {}); ratio = probe.naturalWidth / probe.naturalHeight;
      } else {
        // No poster: draw a frame from a second in (same origin, so the canvas stays readable).
        media.muted = true;
        if (media.readyState < 2) { media.preload = 'auto'; media.load(); await new Promise(r => { media.addEventListener('loadeddata', r, { once: true }); setTimeout(r, 5000); }); }
        media.currentTime = Math.min(1, (media.duration || 2) / 2);
        await new Promise(r => { media.addEventListener('seeked', r, { once: true }); setTimeout(r, 3000); });
        const canvas = Object.assign(document.createElement('canvas'), { width: media.videoWidth, height: media.videoHeight });
        if (canvas.width) { canvas.getContext('2d').drawImage(media, 0, 0); source = canvas.toDataURL('image/png'); ratio = canvas.width / canvas.height; }
      }
    }
    if (source) label = `${teaser ? 'teaser' : 'figure'} ${(media.currentSrc || media.getAttribute('src') || media.querySelector('source')?.getAttribute('src') || '').split('/').pop()}`;

    // Lay out 1200 x 630: wide visuals under the title, others beside it, the title alone when there is none.
    const wide = ratio >= 1.9;
    document.querySelectorAll('link[rel="stylesheet"]:not([href*="font"])').forEach(link => link.remove());
    document.body.innerHTML = '';
    document.body.style.cssText = `margin:0;width:1200px;height:630px;overflow:hidden;background:${theme.background};font-family:${theme.font}`;
    const card = document.createElement('div');
    card.style.cssText = `box-sizing:border-box;width:1200px;height:630px;padding:56px 64px;display:flex;gap:48px;`
      + (source && wide ? 'flex-direction:column;gap:32px;' : 'align-items:center;');
    const words = document.createElement('div');
    words.style.cssText = `flex:${source && !wide ? '0 0 480px' : '0 0 auto'};display:flex;flex-direction:column;gap:20px;`
      + (source ? '' : 'margin:auto;max-width:1000px;text-align:center;align-items:center;');
    const heading = document.createElement('div');
    heading.textContent = title;
    heading.style.cssText = `color:${theme.text};font-weight:700;line-height:1.1;letter-spacing:-0.01em;text-wrap:balance`;
    const bar = document.createElement('div');
    bar.style.cssText = `width:72px;height:5px;border-radius:3px;background:${theme.accent}`;
    words.append(heading, bar);
    if (status) {
      const pill = document.createElement('div');
      pill.textContent = status;
      pill.style.cssText = `align-self:${source ? 'flex-start' : 'center'};padding:8px 16px;border-radius:12px;background:${theme.pill};color:${theme.muted};font-size:22px;font-weight:600`;
      words.append(pill);
    }
    card.append(words);
    if (source) {
      const box = document.createElement('div');
      box.style.cssText = 'flex:1 1 auto;min-width:0;min-height:0;display:flex;align-items:center;justify-content:center';
      const img = document.createElement('img');
      img.src = source;
      img.style.cssText = 'max-width:100%;max-height:100%;object-fit:contain;border-radius:12px';
      box.append(img);
      card.append(box);
      await img.decode().catch(() => {});
    }
    document.body.append(card);
    // Largest title size that fits its lines: 4 beside a visual, 2 above a wide one, 4 when alone.
    const maxLines = source && wide ? 2 : 4;
    for (let size = source ? (wide ? 48 : 52) : 68; size >= 28; size -= 2) {
      heading.style.fontSize = `${size}px`;
      if (heading.getBoundingClientRect().height <= size * 1.1 * maxLines + 2) break;
    }
    await document.fonts.ready;
    return label;
  });
  await page.screenshot({ path: out });
} finally {
  await close();
}

const at = pageAddress();
console.log(`Saved ${out} (1200 x 630; ${used}). Open it and check that the title and visual read.`);
console.log(at
  ? `Page address from ${at.source}: ${at.address}\n  og:image and twitter:image: ${at.address}static/images/social.png (also og:url and canonical: ${at.address}); say in the report where the address came from.`
  : 'No page address found (no CNAME file, no GitHub remote): ask the user for it, or leave og:image, twitter:image, og:url and canonical out and say that link previews need the address.');
