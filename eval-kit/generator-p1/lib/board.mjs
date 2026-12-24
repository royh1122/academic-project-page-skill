// Ray tracer for the pin table: every picture and clip of the kit is drawn here, in plain JavaScript with no packages.
//   node board.mjs jobs.json out.rgb
// jobs.json: { width, height, spp, frames: [{ cols, rows, h: [rows x cols heights, in pin spacings], eye, look, fov, light }] }
// Writes raw RGB frames in order. Output does not depend on the number of threads.
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { availableParallelism } from 'node:os';
import { readFileSync, openSync, writeSync, closeSync } from 'node:fs';

const R = 0.4, DOME = 0.16, RS = (R * R + DOME * DOME) / (2 * DOME); // pin radius, cap height, cap sphere radius
const RIM = 1.5, RIM_Z = 0.55, TABLE = -1.5;                        // wooden rim width and top, table surface

function render(f, W, H, spp) {
  const { cols, rows, h } = f, X0 = cols / 2, Y0 = rows / 2;
  const at = (i, j) => (i < 0 || j < 0 || i >= cols || j >= rows ? 0 : h[j * cols + i]);
  const maxH = Math.max(RIM_Z, ...h) + DOME + 0.001;
  const near = new Float32Array(cols * rows); // mean height around each pin, for the soft darkening between pins
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
    let s = 0;
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) if (a || b) s += at(i + a, j + b);
    near[j * cols + i] = s / 8;
  }
  const norm = v => { const l = Math.hypot(...v); return v.map(x => x / l); };
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const E = f.eye, fw = norm(f.look.map((v, k) => v - E[k])), rt = norm(cross(fw, [0, 0, 1])), up = cross(rt, fw);
  const tan = Math.tan(f.fov * Math.PI / 360), L0 = norm(f.light ?? [-0.62, -0.30, 0.72]);
  const La = norm(cross(L0, [0, 0, 1])), Lb = cross(La, L0);
  const hit = { t: 0, m: 0, nx: 0, ny: 0, nz: 0, i: 0, j: 0 };

  // Pins: walk the grid cells under the ray; in each, a cylinder with a spherical cap.
  function pins(ox, oy, oz, dx, dy, dz, tmax, shadow) {
    let t0 = 0, t1 = tmax;
    const clip = (o, d, lo, hi) => {
      if (Math.abs(d) < 1e-9) return o > lo && o < hi;
      let a = (lo - o) / d, b = (hi - o) / d; if (a > b) [a, b] = [b, a];
      if (a > t0) t0 = a; if (b < t1) t1 = b; return t0 < t1;
    };
    if (!clip(ox, dx, -X0, X0) || !clip(oy, dy, -Y0, Y0) || !clip(oz, dz, 0, maxH)) return false;
    let px = ox + dx * (t0 + 1e-6) + X0, py = oy + dy * (t0 + 1e-6) + Y0;
    let i = Math.min(cols - 1, Math.max(0, Math.floor(px))), j = Math.min(rows - 1, Math.max(0, Math.floor(py)));
    const si = dx > 0 ? 1 : -1, sj = dy > 0 ? 1 : -1, ax = Math.abs(1 / dx), ay = Math.abs(1 / dy);
    let tx = t0 + (dx > 0 ? i + 1 - px : px - i) * ax, ty = t0 + (dy > 0 ? j + 1 - py : py - j) * ay;
    for (let n = 0; n < 80; n++) {
      const z = h[(rows - 1 - j) * cols + i], cx = i + 0.5 - X0, cy = j + 0.5 - Y0, x = ox - cx, y = oy - cy;
      const a = dx * dx + dy * dy, b = x * dx + y * dy, c = x * x + y * y - R * R, D = b * b - a * c;
      if (D > 0) {
        const q = Math.sqrt(D);
        let best = Infinity, cap = false;
        const tc = (-b - q) / a, zc = oz + dz * tc;
        if (tc > 1e-4 && zc <= z && zc >= 0) best = tc;
        const sz = oz - (z + DOME - RS), B = b + sz * dz, C = x * x + y * y + sz * sz - RS * RS, D2 = B * B - C;
        if (D2 > 0) {
          const ts = -B - Math.sqrt(D2);
          if (ts > 1e-4 && ts < best && oz + dz * ts >= z) { best = ts; cap = true; }
        }
        if (best < t1 + 1e-4) {
          if (shadow) return true;
          hit.t = best; hit.m = 1; hit.i = i; hit.j = rows - 1 - j;
          const wx = x + dx * best, wy = y + dy * best;
          if (cap) { hit.nx = wx / RS; hit.ny = wy / RS; hit.nz = (sz + dz * best) / RS; }
          else { hit.nx = wx / R; hit.ny = wy / R; hit.nz = 0; }
          return true;
        }
      }
      if (tx < ty) { if (tx > t1) break; i += si; tx += ax; if (i < 0 || i >= cols) break; }
      else { if (ty > t1) break; j += sj; ty += ay; if (j < 0 || j >= rows) break; }
    }
    return false;
  }
  const A = X0 + RIM, B0 = Y0 + RIM;
  const boxes = [[-A, -B0, A, -Y0], [-A, Y0, A, B0], [-A, -Y0, -X0, Y0], [X0, -Y0, A, Y0]];
  function box(b, ox, oy, oz, dx, dy, dz, best) {
    let t0 = -1e9, t1 = 1e9, ax = 0, s = 0;
    const o = [ox, oy, oz], d = [dx, dy, dz], lo = [b[0], b[1], TABLE], hi = [b[2], b[3], RIM_Z];
    for (let k = 0; k < 3; k++) {
      let a = (lo[k] - o[k]) / d[k], c = (hi[k] - o[k]) / d[k], g = -1;
      if (a > c) { [a, c] = [c, a]; g = 1; }
      if (a > t0) { t0 = a; ax = k; s = g; } if (c < t1) t1 = c;
    }
    if (t0 >= t1 || t0 < 1e-4 || t0 >= best) return best;
    hit.t = t0; hit.m = 2; hit.nx = hit.ny = hit.nz = 0; hit[['nx', 'ny', 'nz'][ax]] = s;
    return t0;
  }
  const shade = [0, 0, 0];
  const rand = (x, y, k) => { let v = Math.imul(x * 73856093 ^ y * 19349663 ^ k * 83492791, 1274126177); v ^= v >>> 15; v = Math.imul(v, 2246822519); return ((v ^ (v >>> 13)) >>> 0) / 4294967296; };
  function trace(dx, dy, dz, u, v) {
    const [ox, oy, oz] = E;
    let best = 1e9; hit.m = 0; hit.nx = hit.ny = 0; hit.nz = 1;
    if (pins(ox, oy, oz, dx, dy, dz, 1e9, false)) best = hit.t;
    for (const b of boxes) best = box(b, ox, oy, oz, dx, dy, dz, best);
    if (dz < 0) {
      const tb = -oz / dz, x = ox + dx * tb, y = oy + dy * tb;
      if (tb < best && Math.abs(x) < X0 && Math.abs(y) < Y0) { best = tb; hit.m = 0; hit.nx = hit.ny = 0; hit.nz = 1; }
      const tt = (TABLE - oz) / dz;
      if (tt < best) { best = tt; hit.m = 3; hit.nx = hit.ny = 0; hit.nz = 1; }
    }
    if (best > 1e8) { shade[0] = 0.90; shade[1] = 0.91; shade[2] = 0.93; return; }
    const { m, nx, ny, nz } = hit, x = ox + dx * best, y = oy + dy * best, z = oz + dz * best;
    let col, ao = 1;
    if (m === 1) { col = nz > 0.02 ? [0.95, 0.93, 0.89] : [0.10, 0.44, 0.56]; // white caps on blue shafts: a raised pin shows its colour
      ao = Math.min(1, Math.max(0.28, 0.62 + 0.42 * (z - near[hit.j * cols + hit.i]))); }
    else if (m === 0) { col = [0.13, 0.15, 0.19]; ao = 0.55; }
    else if (m === 2) {
      const [p, q] = Math.abs(y) > Y0 ? [x, y] : [y, x];
      const g = 1 + 0.07 * Math.sin(q * 9 + 1.4 * Math.sin(p * 0.6)) + 0.04 * Math.sin(q * 31 + p * 0.9) + 0.03 * Math.sin(p * 0.35);
      col = [0.74 * g, 0.53 * g, 0.34 * g];
    } else { col = [0.80, 0.82, 0.84]; const e = Math.max(Math.abs(x) - A, Math.abs(y) - B0, 0); ao = 1 - 0.45 * Math.exp(-e * 0.9); }
    const r = 0.13 * Math.sqrt(u), th = 6.283185307 * v, p = r * Math.cos(th), q = r * Math.sin(th);
    let lx = L0[0] + La[0] * p + Lb[0] * q, ly = L0[1] + La[1] * p + Lb[1] * q, lz = L0[2] + La[2] * p + Lb[2] * q;
    const ll = Math.hypot(lx, ly, lz); lx /= ll; ly /= ll; lz /= ll;
    let df = Math.max(0, nx * lx + ny * ly + nz * lz), spec = 0;
    if (df > 0) {
      const sx = x + nx * 0.004, sy = y + ny * 0.004, sz = z + nz * 0.004;
      let dark = pins(sx, sy, sz, lx, ly, lz, 1e9, true);
      if (!dark) { const keep = hit.t; for (const b of boxes) if (box(b, sx, sy, sz, lx, ly, lz, 1e9) < 1e8) { dark = true; break; } hit.t = keep; }
      if (dark) df = 0;
      else if (m === 1) { const hx = lx - dx, hy = ly - dy, hz = lz - dz; spec = 0.22 * (Math.max(0, nx * hx + ny * hy + nz * hz) / Math.hypot(hx, hy, hz)) ** 60; }
    }
    const amb = (0.36 + 0.16 * nz - 0.08 * nx) * ao;
    shade[0] = col[0] * (df * 0.74 + amb * 0.92) + spec; shade[1] = col[1] * (df * 0.69 + amb) + spec; shade[2] = col[2] * (df * 0.61 + amb * 1.12) + spec;
  }
  const out = new Uint8Array(W * H * 3), g = Math.round(Math.sqrt(spp));
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    let r = 0, gg = 0, b = 0;
    for (let k = 0; k < g * g; k++) {
      const sx = ((x + ((k % g) + 0.5) / g) / W * 2 - 1) * tan, sy = (1 - (y + (Math.floor(k / g) + 0.5) / g) / H * 2) * tan * H / W;
      let dx = fw[0] + rt[0] * sx + up[0] * sy, dy = fw[1] + rt[1] * sx + up[1] * sy, dz = fw[2] + rt[2] * sx + up[2] * sy;
      const l = Math.hypot(dx, dy, dz);
      trace(dx / l, dy / l, dz / l, ((k * 7) % (g * g) + rand(x, y, 1)) / (g * g), (k * 0.618034 + rand(x, y, 2)) % 1);
      r += Math.min(1, shade[0]); gg += Math.min(1, shade[1]); b += Math.min(1, shade[2]);
    }
    const o = (y * W + x) * 3, s = 1 / (g * g);
    out[o] = 255 * (r * s) ** 0.8 + 0.5; out[o + 1] = 255 * (gg * s) ** 0.8 + 0.5; out[o + 2] = 255 * (b * s) ** 0.8 + 0.5;
  }
  return out;
}

if (isMainThread) {
  const [, , jobsPath, outPath] = process.argv;
  const job = JSON.parse(readFileSync(jobsPath, 'utf8')), fd = openSync(outPath, 'w'), size = job.width * job.height * 3;
  let next = 0, left = job.frames.length;
  for (let k = 0; k < Math.min(job.frames.length, Math.max(1, availableParallelism() - 4)); k++) {
    const w = new Worker(new URL(import.meta.url), { workerData: { width: job.width, height: job.height, spp: job.spp } });
    const feed = () => (next < job.frames.length ? w.postMessage({ n: next, f: job.frames[next++] }) : w.postMessage(null));
    w.on('message', ({ n, px }) => { writeSync(fd, px, 0, size, n * size); if (!--left) closeSync(fd); feed(); });
    w.on('error', e => { console.error(e); process.exit(1); });
    feed();
  }
} else {
  parentPort.on('message', m => {
    if (!m) return parentPort.close();
    const px = render(m.f, workerData.width, workerData.height, workerData.spp);
    parentPort.postMessage({ n: m.n, px }, [px.buffer]);
  });
}
