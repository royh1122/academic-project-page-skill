// Zero-dependency headless Chrome driver over the DevTools Protocol (Node 22+ built-in WebSocket).
// It exposes the small part of Playwright's Page API that the check files use, so they stay plain
// function expressions that audit.mjs loads and runs.
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

export function findChrome() {
  const env = process.env.CHROME_PATH;
  if (env && existsSync(env)) return env;
  const pf = process.env.PROGRAMFILES || 'C:\\Program Files';
  const pf86 = process.env['PROGRAMFILES(X86)'] || 'C:\\Program Files (x86)';
  const local = process.env.LOCALAPPDATA || '';
  return [
    join(pf, 'Google/Chrome/Application/chrome.exe'),
    join(pf86, 'Google/Chrome/Application/chrome.exe'),
    join(local, 'Google/Chrome/Application/chrome.exe'),
    join(pf86, 'Microsoft/Edge/Application/msedge.exe'),
    join(pf, 'Microsoft/Edge/Application/msedge.exe'),
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium',
    '/usr/bin/chromium-browser', '/snap/bin/chromium', '/usr/bin/microsoft-edge',
  ].find(path => path && existsSync(path)) || null;
}

// A run killed before cleanup leaves its profile behind; remove this tool's profiles older than a day.
function sweepStaleProfiles(root) {
  const day = 24 * 60 * 60 * 1000;
  let names = [];
  try { names = readdirSync(root); } catch { return; }
  for (const name of names) {
    if (!name.startsWith('page-audit-')) continue;
    const path = join(root, name);
    try { if (Date.now() - statSync(path).mtimeMs > day) rmSync(path, { recursive: true, force: true }); } catch {}
  }
}

// profileRoot keeps the throwaway browser profile inside the caller's working folder (default: the OS temp folder).
export async function launch(options = {}) {
  // Chrome sometimes picks a port that fetch refuses to connect to ("bad port"); a new start picks another.
  for (let attempt = 1; ; attempt++) {
    try { return await start(options); }
    catch (error) { if (attempt === 5 || error.cause?.message !== 'bad port') throw error; }
  }
}

async function start({ profileRoot = tmpdir() }) {
  mkdirSync(profileRoot, { recursive: true });
  sweepStaleProfiles(profileRoot);
  const executable = findChrome();
  if (!executable) throw new Error('No Chrome, Edge, or Chromium found. Install one or set CHROME_PATH.');
  const profile = mkdtempSync(join(profileRoot, 'page-audit-'));
  // The user may set PAGE_AUDIT_NO_SANDBOX=1 when their agent's own sandbox stops Chrome's (see the error below).
  const optOut = process.env.PAGE_AUDIT_NO_SANDBOX === '1';
  if (optOut) console.error('note: PAGE_AUDIT_NO_SANDBOX=1 is set, so Chrome runs without its own sandbox.');
  // Chrome is stopped before it can tidy its own temp files, so on Windows they go inside the profile.
  const temp = join(profile, 'tmp');
  mkdirSync(temp);
  // --disable-extensions: a fresh profile would otherwise install every extension registered on the computer.
  const chrome = spawn(executable, [
    '--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`,
    '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio',
    '--disable-extensions',
    ...(optOut ? ['--no-sandbox'] : []), 'about:blank',
  ], { stdio: 'ignore', env: { ...process.env, TEMP: temp, TMP: temp } });
  let socket;
  const close = async () => {
    try { socket?.close(); } catch {}
    // Windows keeps profile files locked until Chrome has exited.
    const exited = chrome.exitCode !== null ? Promise.resolve() : new Promise(resolve => chrome.once('exit', resolve));
    chrome.kill();
    await Promise.race([exited, sleep(5000)]);
    try { rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 }); }
    catch (error) { console.error(`note: could not remove browser profile ${profile} (${error.code}); a later run removes it after a day.`); }
  };
  try {
    socket = await connect(chrome, executable, profile);
    return { page: await openPage(socket), close };
  } catch (error) {
    await close();
    throw error;
  }
}

async function connect(chrome, executable, profile) {
  // Chrome writes the port it picked to DevToolsActivePort in the profile.
  const portFile = join(profile, 'DevToolsActivePort');
  // A cold start on a busy machine (or a CI runner) can take well over 10 s.
  for (let i = 0; i < 300 && !existsSync(portFile) && chrome.exitCode === null; i++) await sleep(100);
  if (!existsSync(portFile)) {
    const exited = chrome.exitCode !== null;
    throw new Error(exited
      ? `${executable} exited (code ${chrome.exitCode}) before it started; check that it runs, or set CHROME_PATH to another browser.`
      : 'Chrome was slow to start (no DevTools endpoint after 30 s). Run the audit again; if it keeps happening, close other browsers or set CHROME_PATH.');
  }
  const port = readFileSync(portFile, 'utf8').split('\n')[0].trim();
  const target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page');

  const socket = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => { socket.onopen = resolve; socket.onerror = reject; });
  return socket;
}

async function openPage(socket) {
  let nextId = 0;
  const pending = new Map();
  const listeners = new Map();
  socket.onmessage = ({ data }) => {
    const message = JSON.parse(data);
    if (message.id && pending.has(message.id)) {
      const { resolve, reject } = pending.get(message.id);
      pending.delete(message.id);
      message.error ? reject(new Error(`${message.error.message} (${message.error.code})`)) : resolve(message.result);
    } else if (message.method) (listeners.get(message.method) || []).forEach(callback => callback(message.params));
  };
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++nextId;
    pending.set(id, { resolve, reject });
    socket.send(JSON.stringify({ id, method, params }));
  });
  const once = method => new Promise(resolve => {
    const callback = params => { listeners.set(method, listeners.get(method).filter(c => c !== callback)); resolve(params); };
    listeners.set(method, [...(listeners.get(method) || []), callback]);
  });

  // Inside an agent's own sandbox (Codex's, for one) Chrome may not be able to set up its sandbox, so its tab
  // never answers; without this timeout Node exits with only "unsettled top-level await".
  let timer;
  const answered = await Promise.race([
    send('Page.enable').then(() => true),
    new Promise(resolve => { timer = setTimeout(() => resolve(false), 10000); }),
  ]);
  clearTimeout(timer);
  if (!answered) {
    throw new Error('The browser started but its tab never answered. This happens when the agent itself runs in a '
      + 'sandbox that stops Chrome from starting its own (Codex, for one). Run the audit outside the '
      + "agent's sandbox: approve the command when the agent asks, or run it yourself. For unattended runs the user "
      + 'can instead set PAGE_AUDIT_NO_SANDBOX=1, which runs Chrome without its own sandbox.');
  }
  await send('Runtime.enable');
  return createPage(send, once);
}

function createPage(send, once) {
  let currentUrl = 'about:blank';
  let viewport = { width: 1280, height: 900 };

  const evaluateExpression = async expression => {
    const { result, exceptionDetails } = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true, userGesture: true });
    if (exceptionDetails) throw new Error(exceptionDetails.exception?.description || exceptionDetails.text);
    return result.value;
  };

  // Right after a resize Chrome can still lay out with the old vw, and CSS transitions are still running. Wait (2 s at
  // most) until the layout holds still. Overflow gets the whole wait, once per width: a real one is still there at the end.
  const overflowing = new Set();
  const settle = async width => {
    const stuck = await evaluateExpression(`(async (width, patient) => {
      const root = document.documentElement;
      const overflows = () => root.scrollWidth > root.clientWidth;
      let last = '', same = 0;
      for (const end = performance.now() + 2000; performance.now() < end;) {
        const now = [innerWidth, root.scrollWidth, root.scrollHeight].join();
        const moving = document.getAnimations().some(a => a instanceof CSSTransition && a.playState === 'running');
        same = now === last && !moving && innerWidth === width ? same + 1 : 0;
        last = now;
        if (same >= 2 && !(patient && overflows())) break;
        await new Promise(resolve => setTimeout(resolve, 50));
      }
      return overflows();
    })(${width}, ${!overflowing.has(width)})`);
    if (stuck) overflowing.add(width);
  };

  const page = {
    url: () => currentUrl,
    viewportSize: () => ({ ...viewport }),
    async setViewportSize(size) {
      viewport = { ...size };
      await send('Emulation.setDeviceMetricsOverride', { width: size.width, height: size.height, deviceScaleFactor: 1, mobile: false });
      await settle(size.width);
    },
    async goto(url) {
      await page.setViewportSize(viewport);
      const loaded = once('Page.loadEventFired');
      const { errorText } = await send('Page.navigate', { url });
      if (errorText) throw new Error(`Could not open ${url}: ${errorText}`);
      await loaded;
      overflowing.clear();
      currentUrl = await evaluateExpression('location.href');
      await evaluateExpression('document.fonts.ready.then(() => true)');
      await sleep(500);
    },
    evaluate: (fn, arg) => evaluateExpression(`(${fn})(${arg === undefined ? '' : JSON.stringify(arg)})`),
    locator: selector => ({
      first: () => ({
        count: () => evaluateExpression(`document.querySelector(${JSON.stringify(selector)}) ? 1 : 0`),
        evaluate: (fn, arg) => evaluateExpression(`(${fn})(document.querySelector(${JSON.stringify(selector)}), ${arg === undefined ? 'undefined' : JSON.stringify(arg)})`),
      }),
    }),
    request: {
      async get(url, options = {}) {
        const response = await fetch(url, { headers: options.headers || {} });
        return { ok: () => response.ok, status: () => response.status, headers: () => Object.fromEntries(response.headers),
          dispose: async () => { await response.body?.cancel(); } };
      },
    },
    context: () => ({ newCDPSession: async () => ({ send, detach: async () => {} }) }),
    async screenshot({ path, fullPage = false, clip: region }) {
      let clip;
      if (region) clip = { ...region, scale: 1 };
      else if (fullPage) {
        const { cssContentSize } = await send('Page.getLayoutMetrics');
        clip = { x: 0, y: 0, width: viewport.width, height: Math.ceil(cssContentSize.height), scale: 1 };
      }
      const { data } = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: fullPage || !!region, ...(clip ? { clip } : {}) });
      writeFileSync(path, Buffer.from(data, 'base64'));
    },
  };
  return page;
}
