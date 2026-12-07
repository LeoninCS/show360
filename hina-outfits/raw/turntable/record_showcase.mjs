#!/usr/bin/env node
// 用无头 Chrome + CDP 虚拟时间逐帧录制网页，输出 JPEG 序列。
// 用法: node record_showcase.mjs <输出目录> [每套帧数=60] [每帧虚拟毫秒=50] [宽=1920] [高=1080] [只录前N套=15]
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { setTimeout as sleep } from 'node:timers/promises';

const OUT = process.argv[2];
const PER = Number(process.argv[3] || 60);
const STEP = Number(process.argv[4] || 50);
const W = Number(process.argv[5] || 1920);
const H = Number(process.argv[6] || 1080);
const LIMIT = Number(process.argv[7] || 15);
const BASE = 'http://127.0.0.1:8765/';
const PORT = 9333;
const PROFILE = '/Users/minimax/project/show360/.tmp/chrome-record-profile';
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const IDS = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15'].slice(0, LIMIT);
const HOLD = 30;

mkdirSync(OUT, { recursive: true });

class CDP {
  constructor(ws) {
    this.ws = ws;
    this.seq = 0;
    this.pending = new Map();
    this.waiters = new Map();
    ws.addEventListener('message', (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id) {
        const p = this.pending.get(msg.id);
        if (!p) return;
        this.pending.delete(msg.id);
        if (msg.error) p.reject(new Error(msg.error.message));
        else p.resolve(msg.result);
      } else if (msg.method) {
        const w = this.waiters.get(msg.method);
        if (w) {
          this.waiters.delete(msg.method);
          w(msg.params);
        }
      }
    });
  }
  send(method, params = {}) {
    const id = ++this.seq;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  once(method) {
    return new Promise((resolve) => this.waiters.set(method, resolve));
  }
}

const chrome = spawn(
  CHROME,
  [
    '--headless=new',
    `--remote-debugging-port=${PORT}`,
    `--user-data-dir=${PROFILE}`,
    '--no-first-run',
    '--no-default-browser-check',
    '--hide-scrollbars',
    '--force-device-scale-factor=1',
    `--window-size=${W},${H}`,
    'about:blank',
  ],
  { stdio: 'ignore' },
);

let target = null;
for (let i = 0; i < 80 && !target; i++) {
  try {
    const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
    target = list.find((t) => t.type === 'page');
  } catch {}
  if (!target) await sleep(250);
}
if (!target) {
  chrome.kill();
  throw new Error('Chrome 没有起来');
}

const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((res, rej) => {
  ws.addEventListener('open', res);
  ws.addEventListener('error', rej);
});
const cdp = new CDP(ws);

await cdp.send('Page.enable');
await cdp.send('Runtime.enable');
await cdp.send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
await cdp.send('Page.navigate', { url: `${BASE}#01` });

async function evaluate(expression) {
  const r = await cdp.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
  return r.result.value;
}
async function waitReady(timeout = 20000) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeout) {
    const text = await evaluate("document.querySelector('#loadText').textContent");
    if (text.includes('已就绪')) return;
    await sleep(150);
  }
  throw new Error('帧没有加载完');
}
async function advance(ms) {
  const done = cdp.once('Emulation.virtualTimeBudgetExpired');
  await cdp.send('Emulation.setVirtualTimePolicy', { policy: 'advance', budget: ms });
  await done;
  await cdp.send('Emulation.setVirtualTimePolicy', { policy: 'pause' });
}

let frame = 0;
const badges = [];
const segments = [];
async function badgeIndex() {
  const text = await evaluate("document.querySelector('#viewerA .badge').textContent");
  return parseInt(text, 10) || 0;
}
async function captureOne() {
  await advance(STEP);
  const r = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 95 });
  writeFileSync(`${OUT}/f${String(frame).padStart(5, '0')}.jpg`, Buffer.from(r.data, 'base64'));
  badges.push(await badgeIndex());
  frame += 1;
}
async function capture(n = 1) {
  for (let i = 0; i < n; i++) await captureOne();
}
// 录满一整圈：从当前帧号开始，累计推进 36 帧为止
async function captureRevolution() {
  let prev = await badgeIndex();
  let advanced = 0;
  let count = 0;
  while (advanced < 36) {
    await captureOne();
    const cur = await badgeIndex();
    let d = cur - prev;
    if (d < 0) d += 36;
    advanced += d;
    prev = cur;
    count += 1;
  }
  return count;
}

await waitReady();
await cdp.send('Emulation.setVirtualTimePolicy', { policy: 'pause' });
await advance(200);
await capture(HOLD);
console.log('开场完成', frame);

for (const id of IDS) {
  await evaluate(`location.hash = '${id}'`);
  await waitReady();
  await evaluate("document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Home' }))");
  await advance(600);
  const on = await evaluate("document.querySelector('#btnAuto').getAttribute('aria-pressed') === 'true'");
  if (!on) await evaluate("document.querySelector('#btnAuto').click()");
  const start = frame;
  const n = await captureRevolution();
  segments.push({ id, start, end: frame });
  await evaluate("document.querySelector('#btnAuto').click()");
  console.log(id, '一圈', n, '帧，累计', frame);
}
await evaluate("document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Home' }))");
await advance(600);
await capture(HOLD);

writeFileSync(
  `${OUT}/../badges.json`,
  JSON.stringify({ badges, segments, holdStart: [0, HOLD], holdEnd: [frame - HOLD, frame] }),
);
ws.close();
chrome.kill();
console.log('总帧数', frame);
console.log('帧号序列（前 60）:', badges.slice(0, 60).join(' '));
process.exit(0);
